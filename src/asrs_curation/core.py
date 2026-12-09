"""Standard-library curation; all output identities derive from preserved inputs."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import tempfile
from collections import Counter
from pathlib import Path

MARKER = "[REDACTED]"
TRANSFORM = "asrs-redaction-v1"
TOKEN = re.compile(r"(?<!\w)(?:ZZZZZ|ZZZZ|ZZZ)(?!\w)", re.IGNORECASE)
COLUMNS = {
    "record_id": (None, "ACN"), "incident_month": ("Time", "Date"),
    "anomaly": ("Events", "Anomaly"), "result": ("Events", "Result"),
    "contributing_factors": ("Assessments", "Contributing Factors / Situations"),
    "primary_problem": ("Assessments", "Primary Problem"),
    "aircraft_1_flight_phase": ("Aircraft 1", "Flight Phase"),
    "person_1_function": ("Person 1", "Function"),
    "narrative_1": ("Report 1", "Narrative"),
    "narrative_2": ("Report 2", "Narrative"), "synopsis": ("Report 1", "Synopsis"),
}
CODING = ("anomaly", "contributing_factors", "primary_problem", "result",
          "aircraft_1_flight_phase", "person_1_function")
OUTPUTS = ("records.jsonl", "analyst-sidecar.jsonl", "provenance.jsonl",
           "curation-audit.jsonl")


class CurationError(ValueError):
    """A source or corpus contract failed; no completed output is published."""


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    with Path(path).open("rb") as stream:
        value = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def resolve_columns(section, field):
    index = {}
    for key, (wanted_section, wanted_field) in COLUMNS.items():
        for i in range(max(len(section), len(field))):
            sec = section[i].strip() if i < len(section) else ""
            fld = field[i].strip() if i < len(field) else ""
            if fld.lower() == wanted_field.lower() and (
                wanted_section is None or sec.lower() == wanted_section.lower()
            ):
                index[key] = i
                break
    if not {"record_id", "incident_month"} <= index.keys():
        raise CurationError("REQUIRED_ID_OR_DATE_COLUMN_MISSING")
    return index


def normalize(row, columns):
    """Preserve the extracted loader's text, coding and availability rules."""
    def raw(key):
        i = columns.get(key)
        return row[i] if i is not None and i < len(row) else ""

    units, cells = [], {}
    for key, eid, source in (("narrative_1", "E001", "report_1"),
                             ("narrative_2", "E002", "report_2")):
        cell = raw(key)
        if not cell.strip():
            continue
        if MARKER in cell:
            raise CurationError("RESERVED_REDACTION_MARKER")
        text, count = TOKEN.subn(MARKER, cell.strip())
        units.append({"evidence_id": eid, "text": text, "source": source})
        cells[eid] = {
            "source_cell_sha256": digest(cell.encode("utf-8")),
            "canonical_text_sha256": digest(text.encode("utf-8")),
            "redaction_count": count,
            "leading_trim_count": len(cell) - len(cell.lstrip()),
            "trailing_trim_count": len(cell) - len(cell.rstrip()),
        }
    coding, status = {}, {}
    for key in CODING:
        value = raw(key).strip()
        coding[key] = "" if re.fullmatch(
            r"(?:(?:ZZZZZ|ZZZZ|ZZZ)\W*)+", value, re.IGNORECASE
        ) else value
        status[key] = ("missing_column" if key not in columns else
                       "blank" if not value else
                       "redacted" if not coding[key] else "present")
    synopsis = raw("synopsis").strip()
    reasons = []
    if not any(u["source"] == "report_1" for u in units):
        reasons.append("MISSING_NARRATIVE")
    if not synopsis:
        reasons.append("MISSING_SYNOPSIS")
    if not all(coding[k] for k in ("anomaly", "primary_problem")):
        reasons.append("MISSING_CODING_FIELDS")
    record = {"record_id": raw("record_id").strip(), "evidence_units": units,
              "non_content_markers": [MARKER]}
    sidecar = {"record_id": record["record_id"], "synopsis": synopsis or None,
               "coding": coding, "coding_status": status}
    return record, sidecar, cells, reasons


def month(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{6}", value):
        raise CurationError("INVALID_INCIDENT_MONTH")
    if not 1 <= int(value[4:]) <= 12:
        raise CurationError("INVALID_INCIDENT_MONTH")
    return value


def validate_profile(profile):
    if (profile.get("schema") != "asrs-curation-profile-v1" or
            profile.get("status") not in ("development-candidate", "frozen") or
            profile.get("duplicate_policy") != "first-in-declared-order" or
            profile.get("transform") != TRANSFORM):
        raise CurationError("UNSUPPORTED_PROFILE")
    if not isinstance(profile.get("profile_id"), str) or not profile["profile_id"]:
        raise CurationError("PROFILE_ID_REQUIRED")
    lower, upper = month(profile["lower_month"]), month(profile["upper_month"])
    if lower > upper:
        raise CurationError("REVERSED_MONTH_BOUNDS")
    if not isinstance(profile.get("inputs"), list) or not profile["inputs"]:
        raise CurationError("ORDERED_INPUTS_REQUIRED")
    for source in profile["inputs"]:
        if (not isinstance(source.get("path"), str) or not source["path"] or
                not re.fullmatch(r"[a-f0-9]{64}", source.get("sha256", ""))):
            raise CurationError("INPUT_IDENTITY_REQUIRED")


def curate(profile_path, output_dir, *, source_root=None):
    """Construct a local candidate in a new directory. Existing outputs are refused.

    Relative input paths resolve against source_root (default: profile parent).
    The profile is explicit and hash-identified; output contains no timestamps.
    """
    profile_path, output = Path(profile_path), Path(output_dir)
    profile_bytes = profile_path.read_bytes()
    profile = json.loads(profile_bytes)
    validate_profile(profile)
    if output.exists():
        raise CurationError("OUTPUT_ALREADY_EXISTS")
    root = Path(source_root) if source_root is not None else profile_path.parent
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".asrs-curation-", dir=output.parent))
    try:
        summary = _construct(profile, root, stage)
        manifest = {
            "schema": "asrs-curation-corpus-v1", "status": profile["status"],
            "profile": profile, "profile_file_sha256": digest(profile_bytes),
            "implementation": {"version": "0.1.0",
                               "core_sha256": file_hash(Path(__file__))},
            "outputs": {name: file_hash(stage / name) for name in OUTPUTS},
            **summary,
        }
        (stage / "manifest.json").write_bytes(encoded(manifest))
        verify(stage)
        # Recheck all source identities after processing, before promotion.
        for source in profile["inputs"]:
            if file_hash(root / source["path"]) != source["sha256"]:
                raise CurationError("SOURCE_HASH_CHANGED")
        if output.exists():
            raise CurationError("OUTPUT_ALREADY_EXISTS")
        stage.rename(output)
        return manifest
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def _construct(profile, root, stage):
    counts, reasons, seen, inputs = Counter(), Counter(), {}, []
    streams = {name: (stage / name).open("wb") for name in OUTPUTS}
    def emit(name, value):
        streams[name].write(encoded(value))
    try:
        for position, source in enumerate(profile["inputs"], start=1):
            path = root / source["path"]
            if file_hash(path) != source["sha256"]:
                raise CurationError("SOURCE_HASH_MISMATCH")
            with path.open(encoding="utf-8", newline="") as stream:
                # Preserve the existing loader's default CSV dialect, including
                # its handling of irregular quotes in official narrative cells.
                reader = csv.reader(stream)
                try:
                    section, field = next(reader), next(reader)
                except StopIteration:
                    raise CurationError("TWO_HEADER_ROWS_REQUIRED") from None
                columns = resolve_columns(section, field)
                inputs.append({"input_position": position, "path": source["path"],
                               "sha256": source["sha256"], "columns": columns})
                for number, row in enumerate(reader, start=3):
                    counts["source_rows"] += 1
                    i = columns["record_id"]
                    acn = row[i].strip() if i < len(row) else ""
                    pointer = {"input_position": position, "csv_record_number": number}
                    audit = {**pointer, "record_id": acn or None,
                             "source_row_sha256": digest(encoded(row))}
                    codes = []
                    if not acn:
                        codes = ["MISSING_ACN"]
                    elif acn in seen:
                        codes = ["DUPLICATE_ACN"]
                        audit["first_occurrence"] = seen[acn]
                    else:
                        seen[acn] = pointer
                        i = columns["incident_month"]
                        date = month(row[i].strip() if i < len(row) else "")
                        audit["incident_month"] = date
                        if date < profile["lower_month"]:
                            codes = ["INCIDENT_MONTH_BEFORE_LOWER_BOUND"]
                        elif date > profile["upper_month"]:
                            codes = ["INCIDENT_MONTH_AFTER_UPPER_BOUND"]
                        else:
                            record, sidecar, cells, codes = normalize(row, columns)
                            if not codes:
                                emit("records.jsonl", record)
                                emit("analyst-sidecar.jsonl", sidecar)
                                emit("provenance.jsonl", {
                                    **pointer, "record_id": acn,
                                    "source_checksum": source["sha256"],
                                    "incident_month": date,
                                    "narrative_transform": {"version": TRANSFORM,
                                        "marker": MARKER,
                                        "source_span_basis": "canonical_evidence_unit_text",
                                        "cells": cells}})
                    audit.update(disposition="excluded" if codes else "included",
                                 reason_codes=codes)
                    counts[audit["disposition"]] += 1
                    reasons.update(codes)
                    emit("curation-audit.jsonl", audit)
    finally:
        for stream in streams.values():
            stream.close()
    return {"counts": {key: counts[key] for key in ("source_rows", "included", "excluded")},
            "reason_counts": dict(sorted(reasons.items())), "inputs": inputs}


def _read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def verify(corpus_dir, *, expected_manifest_sha256=None):
    """Check hashes, row accounting, core schema and sidecar/provenance linkage.

    Supply an externally pinned manifest hash to authenticate the corpus identity.
    """
    root = Path(corpus_dir)
    if expected_manifest_sha256 is not None and file_hash(root / "manifest.json") != expected_manifest_sha256:
        raise CurationError("MANIFEST_HASH_MISMATCH")
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema") != "asrs-curation-corpus-v1" or set(manifest["outputs"]) != set(OUTPUTS):
        raise CurationError("UNSUPPORTED_CORPUS")
    for name in OUTPUTS:
        if file_hash(root / name) != manifest["outputs"][name]:
            raise CurationError("OUTPUT_HASH_MISMATCH")
    rows = {name: _read_jsonl(root / name) for name in OUTPUTS}
    records, sidecars, provenance, audit = (rows[name] for name in OUTPUTS)
    ids = [r["record_id"] for r in records]
    included = [a for a in audit if a["disposition"] == "included"]
    if (len(ids) != len(set(ids)) or ids != [a["record_id"] for a in included] or
            ids != [s["record_id"] for s in sidecars] or
            ids != [p["record_id"] for p in provenance]):
        raise CurationError("RECORD_LINKAGE_MISMATCH")
    observed = {"source_rows": len(audit), "included": len(ids),
                "excluded": len(audit) - len(included)}
    reason_counts = Counter(code for a in audit for code in a["reason_codes"])
    if observed != manifest["counts"] or dict(reason_counts) != manifest["reason_counts"]:
        raise CurationError("ROW_ACCOUNTING_MISMATCH")
    for record, prov in zip(records, provenance):
        if set(record) != {"record_id", "evidence_units", "non_content_markers"} or record["non_content_markers"] != [MARKER]:
            raise CurationError("CORE_RECORD_SCHEMA_MISMATCH")
        units = record["evidence_units"]
        if [u["evidence_id"] for u in units] not in (["E001"], ["E001", "E002"]):
            raise CurationError("EVIDENCE_ORDER_MISMATCH")
        for unit in units:
            if (set(unit) != {"evidence_id", "text", "source"} or
                    unit["source"] != {"E001": "report_1", "E002": "report_2"}[unit["evidence_id"]] or
                    not unit["text"].strip() or
                    digest(unit["text"].encode("utf-8")) != prov["narrative_transform"]["cells"][unit["evidence_id"]]["canonical_text_sha256"]):
                raise CurationError("EVIDENCE_TEXT_MISMATCH")
    return {"counts": observed, "manifest_sha256": file_hash(root / "manifest.json")}


def load_records(corpus_dir, *, expected_manifest_sha256=None):
    """Load only narrative records after verification; analyst values stay separate."""
    verify(corpus_dir, expected_manifest_sha256=expected_manifest_sha256)
    return iter(_read_jsonl(Path(corpus_dir) / "records.jsonl"))
