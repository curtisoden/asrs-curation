# Official ASRS acquisition

`download_asrs(start_month, end_month, output_dir, *, timeout=30)` downloads an
inclusive YYYY-MM range through the public DBOL form/export service. The CLI
`asrs-curation download --start YYYY-MM --end YYYY-MM --output NEW_DIRECTORY`
and preparation notebook call the same function.

The function starts a fresh public session, confirms the requested date bounds,
and checks the result count. A range exceeding NASA's 5,000-record export limit
is automatically bisected at whole-month boundaries. The left range is processed
before the right, preserving chronological source order. Over-limit parent
queries are recorded without requesting their CSVs. A single month exceeding
the ceiling reports SINGLE_MONTH_EXPORT_LIMIT_EXCEEDED; the function introduces
no extra selection filter or browser fallback.

The output is a collection: `manifest.json`, plus `windows/0001/`,
`windows/0002/`, etc. Each window directory contains unchanged official
`source.csv`, `criteria.txt` and an acquisition manifest. The root manifest has
schema `asrs-acquisition-collection-v1`, requested bounds, ordered `sources`
(path, SHA-256, bytes, record count), leaf-window identities and split-query
provenance. `source.source_records` sums exported rows across leaf windows;
curation separately applies record identity/deduplication rules.

Each leaf manifest records method, public/final URL, status, content type,
attachment filename, UTC request/response times, bytes and SHA-256. Session
cookies and hidden-field values stay in memory. Redirects can add HTTP exchanges
to an explicit operation. The per-response cap is 20 MB. Each request uses the
declared timeout. CSV counts must match the reported query count; official
criteria must confirm the selected months. Failed acquisition leaves no complete
collection, and an existing output directory is never replaced.

The versioned site adapter uses
https://dbol1-prod.arc.nasa.gov/ASRSPublicQueryWizard/. Form changes, access
denials and transport failures return clear reason codes rather than guessed
results. Examples include HTTP_403, HTTP_429, SERVICE_FORM_CHANGED,
QUERY_BOUNDS_NOT_CONFIRMED, EXPORT_COUNT_MISMATCH and OUTPUT_ALREADY_EXISTS.

## Migration and curation

Replace Selenium invocations with the function or CLI. Chrome, webdriver and
Selenium are absent from runtime dependencies. The historical browser entry
points are deprecated and disabled; existing exports/provenance remain intact.

Pass the collection manifest's ordered `sources` paths and SHA-256 identities
to the separately declared curation profile, resolving paths against the
collection directory. Preserve all source/criteria bytes. The curator checks
exported incident months and required-field availability, preserves duplicate
row dispositions and isolates analyst values. Study execution uses the fixed
curated corpus rather than downloading again.
