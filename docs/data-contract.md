# ASRS source and corpus contract

## Input and admission

A profile names ordered official CSVs and their SHA-256 identities, the inclusive
exported `Time.Date` incident-month range (`YYYYMM`), and the transform version.
Record identity is the trimmed ACN cell. Section and field headers are matched
case-insensitively after trimming; the first matching column is used. UTF-8
decoding is strict. CSV uses the inherited Python reader's default dialect,
including its handling of irregular quotes in official cells. Decoding or
unrecoverable parsing failures abort construction. ACN and Time.Date columns
are required. Absent narrative/synopsis/coding columns retain the existing
source loader's missing-field behavior.

The development duplicate policy reserves each nonblank ACN at its first
occurrence in the declared input/CSV order, before date or structural admission.
Later occurrences receive `DUPLICATE_ACN` and a pointer to that first row, even
if the first row was excluded. No semantic merging or outcome-based precedence
occurs. Review and version this policy before freezing a dataset profile.

Rows without an ACN receive `MISSING_ACN`, including blank spacer rows. Other
first-occurrence rows require a valid exported month; invalid/missing months
abort the candidate. A month outside the full declared frame receives
`INCIDENT_MONTH_BEFORE_LOWER_BOUND` or `INCIDENT_MONTH_AFTER_UPPER_BOUND`.
Download-window boundaries do not add exclusions inside the full frame.

Within the month frame, source-only structural admission requires a nonempty
Report 1 narrative, analyst synopsis, anomaly and primary problem after the
declared cleanup. Failures retain all applicable ordered reasons:
`MISSING_NARRATIVE`, `MISSING_SYNOPSIS`, `MISSING_CODING_FIELDS`.
Report 2 is optional and kept independently when present. Contributing factors,
result, Aircraft 1 phase and Person 1 function are optional codes. Presence of
analyst fields is an explicit availability restriction and consistency proxy.

## Canonical text and offsets

`E001` is Report 1 and `E002` is Report 2. Each narrative is trimmed at its edges;
standalone case-insensitive ZZZ, ZZZZ and ZZZZZ tokens become `[REDACTED]` under
`asrs-redaction-v1`. Longer runs and tokens embedded in words remain as supplied.
Internal text, punctuation and case are preserved. A preexisting exact reserved
marker aborts normalization. Abbreviation expansion and semantic rewriting are
outside this transform.

Provenance records source-cell and canonical UTF-8 SHA-256 values, leading and
trailing trim counts, redaction counts and the transform identity. Downstream
text offsets use Python character indices in canonical evidence-unit text,
with half-open intervals `[start, end)`. CSV byte offsets are a different basis.
The marker denotes non-content and should remain excluded from substantive
evidence spans.

Discrete codes use the inherited, separate cleanup: after edge trimming, a
value consisting entirely of repeated ZZZ/ZZZZ/ZZZZZ groups with trailing
nonword characters is empty. Mixed content is preserved. Status is `present`,
`blank`, `redacted` or `missing_column`. Synopsis receives edge trimming only.

## Output files

| File | Fields and role |
|---|---|
| `records.jsonl` | `record_id`, ordered `evidence_units` (`evidence_id`, `text`, `source`), `non_content_markers`. Narrative-only consumer view. |
| `analyst-sidecar.jsonl` | Included IDs, synopsis, cleaned coding values, coding availability statuses. Separate source/provenance view. |
| `provenance.jsonl` | Included IDs, input position/checksum, logical CSV record number, exported month and narrative-transform cell metadata. |
| `curation-audit.jsonl` | Every data row after both headers, ID if supplied, decoded-row fingerprint, input position/logical record number, disposition/reasons; duplicate first-occurrence pointer. |
| `manifest.json` | Embedded profile, original profile-file hash, ordered inputs/resolved columns, software version/core hash, output hashes, actual counts and reason counts. |

Files use UTF-8, LF newlines, one compact sorted-key JSON object per line; the
manifest uses the same serialization. `source_row_sha256` hashes the JSON array
of decoded CSV cells under that convention. It fingerprints a logical row;
the complete original CSV hash authenticates its byte representation.

Included records retain source order, and sidecar/provenance rows have matching
IDs/order. Source rows equal included plus excluded. Reason counts can overlap
when one row fails several structural checks. A manifest with zero included
records describes that processing result; suitability for a particular study
is a separate assessment.

`verify` checks output hashes, row counts/reasons, ID linkage, narrative schema
and canonical-text hashes. An externally pinned manifest hash authenticates the
chosen corpus identity. Replay additionally requires the original inputs and
profile and comparison with all recorded output hashes. These deterministic
checks establish processing consistency; the source reports retain their
original observational limitations.
