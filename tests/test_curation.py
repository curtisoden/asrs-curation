import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from asrs_curation import CurationError, curate, load_records, verify
from asrs_curation.core import COLUMNS, encoded, file_hash


def prepare(tmp_path, rows, *, omitted=()):
    keys = [key for key in COLUMNS if key not in omitted]
    source = tmp_path / "source.csv"
    with source.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow([COLUMNS[key][0] or "" for key in keys])
        writer.writerow([COLUMNS[key][1] for key in keys])
        for values in rows:
            writer.writerow([values.get(key, "") for key in keys])
    profile = {"schema": "asrs-curation-profile-v1", "profile_id": "fixture",
               "status": "development-candidate", "lower_month": "202404",
               "upper_month": "202612", "transform": "asrs-redaction-v1",
               "duplicate_policy": "first-in-declared-order",
               "inputs": [{"path": "source.csv", "sha256": file_hash(source)}]}
    config = tmp_path / "profile.json"
    config.write_bytes(encoded(profile))
    return config


def row(acn="a", **changes):
    return {"record_id": acn, "incident_month": "202404",
            "narrative_1": "  Aircraft at ZZZ.\nCrew returned.  ",
            "synopsis": "Analyst summary", "anomaly": "Deviation",
            "primary_problem": "Procedure", **changes}


def read(root, name):
    return [json.loads(line) for line in (root / name).read_text().splitlines()]


def test_narrative_sidecar_and_roundtrip(tmp_path):
    config = prepare(tmp_path, [row(narrative_2="Second narrative")])
    root = tmp_path / "corpus"
    manifest = curate(config, root)
    assert manifest["counts"] == {"source_rows": 1, "included": 1, "excluded": 0}
    result = list(load_records(root, expected_manifest_sha256=file_hash(root / "manifest.json")))
    assert set(result[0]) == {"record_id", "evidence_units", "non_content_markers"}
    assert result[0]["evidence_units"][0]["text"] == "Aircraft at [REDACTED].\nCrew returned."
    assert [u["evidence_id"] for u in result[0]["evidence_units"]] == ["E001", "E002"]
    cell = read(root, "provenance.jsonl")[0]["narrative_transform"]["cells"]["E001"]
    assert (cell["leading_trim_count"], cell["trailing_trim_count"], cell["redaction_count"]) == (2, 2, 1)
    assert read(root, "analyst-sidecar.jsonl")[0]["synopsis"] == "Analyst summary"


def test_full_row_accounting_date_duplicates_and_first_excluded(tmp_path):
    config = prepare(tmp_path, [row("a", incident_month="202403"), row("a"),
                                {}, row("b"), row("c", incident_month="202701")])
    root = tmp_path / "corpus"
    result = curate(config, root)
    assert result["counts"] == {"source_rows": 5, "included": 1, "excluded": 4}
    audit = read(root, "curation-audit.jsonl")
    assert [a["reason_codes"] for a in audit] == [
        ["INCIDENT_MONTH_BEFORE_LOWER_BOUND"], ["DUPLICATE_ACN"],
        ["MISSING_ACN"], [], ["INCIDENT_MONTH_AFTER_UPPER_BOUND"]]
    assert audit[1]["first_occurrence"] == {"input_position": 1, "csv_record_number": 3}


def test_structural_reasons_and_optional_columns(tmp_path):
    config = prepare(tmp_path, [row("a", narrative_1="", narrative_2="Only second",
                                    synopsis="", anomaly="ZZZ"), row("b")],
                     omitted=("result", "contributing_factors"))
    root = tmp_path / "corpus"
    curate(config, root)
    assert read(root, "curation-audit.jsonl")[0]["reason_codes"] == [
        "MISSING_NARRATIVE", "MISSING_SYNOPSIS", "MISSING_CODING_FIELDS"]
    sidecar = read(root, "analyst-sidecar.jsonl")[0]
    assert sidecar["coding_status"]["result"] == "missing_column"
    assert sidecar["coding_status"]["person_1_function"] == "blank"


def test_redaction_token_boundaries_and_coding_cleanup(tmp_path):
    text = "ZZZ zzzz ZZZZZ XZZZ ZZZZZZ ZZZ_1"
    config = prepare(tmp_path, [row(narrative_1=text, result="ZZZ; ZZZZ.",
                                    contributing_factors="ZZZ; Weather")])
    root = tmp_path / "corpus"
    curate(config, root)
    assert list(load_records(root))[0]["evidence_units"][0]["text"] == (
        "[REDACTED] [REDACTED] [REDACTED] XZZZ ZZZZZZ ZZZ_1")
    sidecar = read(root, "analyst-sidecar.jsonl")[0]
    assert sidecar["coding_status"]["result"] == "redacted"
    assert sidecar["coding"]["contributing_factors"] == "ZZZ; Weather"


@pytest.mark.parametrize("change,reason", [
    ({"incident_month": "202413"}, "INVALID_INCIDENT_MONTH"),
    ({"narrative_1": "Contains [REDACTED] already"}, "RESERVED_REDACTION_MARKER"),
])
def test_failed_candidate_leaves_no_completed_output(tmp_path, change, reason):
    config = prepare(tmp_path, [row(**change)])
    with pytest.raises(CurationError, match=reason):
        curate(config, tmp_path / "corpus")
    assert not (tmp_path / "corpus").exists()
    assert not list(tmp_path.glob(".asrs-curation-*"))


def test_input_and_output_identity_protection(tmp_path):
    config = prepare(tmp_path, [row()])
    root = tmp_path / "corpus"
    curate(config, root)
    with pytest.raises(CurationError, match="OUTPUT_ALREADY_EXISTS"):
        curate(config, root)
    with pytest.raises(CurationError, match="MANIFEST_HASH_MISMATCH"):
        verify(root, expected_manifest_sha256="0" * 64)
    (root / "records.jsonl").write_text("{}\n")
    with pytest.raises(CurationError, match="OUTPUT_HASH_MISMATCH"):
        list(load_records(root))
    with (tmp_path / "source.csv").open("a") as stream:
        stream.write("\n")
    with pytest.raises(CurationError, match="SOURCE_HASH_MISMATCH"):
        curate(config, tmp_path / "other")


def test_replay_and_cli_equivalence(tmp_path):
    config = prepare(tmp_path, [row()])
    first, second = tmp_path / "api", tmp_path / "cli"
    curate(config, first)
    result = subprocess.run([sys.executable, "-m", "asrs_curation", "curate",
                             "--profile", str(config), "--output", str(second)],
                            capture_output=True, text=True,
                            env={**os.environ, "PYTHONPATH": str(Path(__file__).parents[1] / "src")})
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["counts"]["included"] == 1
    assert {p.name: p.read_bytes() for p in first.iterdir()} == {
        p.name: p.read_bytes() for p in second.iterdir()}


def test_cross_file_duplicate_precedence(tmp_path):
    config = prepare(tmp_path, [row()])
    other = tmp_path / "second.csv"
    other.write_bytes((tmp_path / "source.csv").read_bytes())
    data = json.loads(config.read_text())
    data["inputs"].append({"path": "second.csv", "sha256": file_hash(other)})
    config.write_bytes(encoded(data))
    root = tmp_path / "corpus"
    result = curate(config, root)
    assert result["counts"] == {"source_rows": 2, "included": 1, "excluded": 1}
    assert read(root, "curation-audit.jsonl")[1]["input_position"] == 2


def test_notebook_defaults_and_syntax():
    notebook = json.loads((Path(__file__).parents[1] / "notebooks" / "Prepare_ASRS_Corpus.ipynb").read_text())
    cells = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
    assert cells and all(cell["outputs"] == [] and cell["execution_count"] is None for cell in cells)
    source = "\n".join("".join(cell["source"]) for cell in cells)
    assert "RUN_CURATION = False" in source
    assert "RUN_DOWNLOAD = False" in source and "download_asrs(" in source
    compile(source, "notebook", "exec")
