"""Descriptive statistics for a verified ASRS corpus; no model or network calls."""
from collections import Counter
from pathlib import Path
from statistics import mean, median

from .core import _read_jsonl, verify


def describe_corpus(corpus_dir, *, expected_manifest_sha256=None):
    """Summarize source flow, months, narrative lengths and redaction counts."""
    root = Path(corpus_dir)
    checked = verify(root, expected_manifest_sha256=expected_manifest_sha256)
    records = _read_jsonl(root / "records.jsonl")
    provenance = _read_jsonl(root / "provenance.jsonl")
    audit = _read_jsonl(root / "curation-audit.jsonl")
    lengths = [sum(len(u["text"]) for u in r["evidence_units"]) for r in records]
    redactions = [sum(c["redaction_count"] for c in p["narrative_transform"]["cells"].values()) for p in provenance]
    spacer_rows = sum(a["reason_codes"] == ["MISSING_ACN"] for a in audit)
    return {"manifest_sha256": checked["manifest_sha256"],
            "flow": {**checked["counts"], "rows_without_acn": spacer_rows,
                     "source_records_with_acn": len(audit) - spacer_rows},
            "exclusion_reason_counts": dict(sorted(Counter(code for a in audit for code in a["reason_codes"]).items())),
            "included_incident_month_counts": dict(sorted(Counter(p["incident_month"] for p in provenance).items())),
            "narratives_per_record": dict(sorted(Counter(str(len(r["evidence_units"])) for r in records).items())),
            "canonical_characters_per_record": {"count": len(lengths), "minimum": min(lengths) if lengths else None,
                "maximum": max(lengths) if lengths else None, "mean": mean(lengths) if lengths else None,
                "median": median(lengths) if lengths else None},
            "redaction": {"replacement_tokens": sum(redactions), "records_with_replacements": sum(n > 0 for n in redactions)}}
