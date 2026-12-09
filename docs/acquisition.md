# Official ASRS acquisition

`download_asrs(start_month, end_month, output_dir, *, timeout=30)` is the public
acquisition API. The `asrs-curation download` command and preparation notebook
call this same function. Input months use `YYYY-MM` and are inclusive. Supply a
new directory for each export, with its declared position among any other
source windows.

The standard-library client follows the public DBOL form workflow at
https://dbol1-prod.arc.nasa.gov/ASRSPublicQueryWizard/. It starts a fresh session,
selects Date of Incident, saves the bounds, confirms them on the refreshed form,
runs the search, checks the reported count, then retrieves the CSV and official
criteria text. It discovers the date, save, run and export controls in responses.
The dated dropdown field names are part of this version's explicit site adapter.
Changed or ambiguous controls produce a reason-coded failure.

## Output and failure contract

| Output | Purpose |
|---|---|
| `source.csv` | Original official response bytes, with both header rows. |
| `criteria.txt` | Original official criteria response bytes. |
| `manifest.json` | Schema `asrs-acquisition-v1`, software/module identities, requested months, reported and actual counts, source/criteria hashes, and non-secret response metadata. |

The response metadata contains method, public URL/final URL, status, content
type, attachment filename, UTC request/response times, bytes and SHA-256. It
does not persist cookies, hidden-field values or authenticated headers. The
operation list describes explicit client operations; redirects can add HTTP
exchanges. The per-response size cap is 20 MB and each request has the declared
timeout. Responses must complete and reconcile before the directory is promoted.

The CSV must decode as UTF-8, expose the paired ACN and Time.Date columns and
match the query's reported record count. Unique ACNs and blank spacer rows are
reported separately. Acquisition preserves duplicate rows and original dates;
the curation profile defines membership and duplicate precedence. Query criteria
must confirm the requested months. More than 5,000 results stops before export,
with `EXPORT_LIMIT_EXCEEDED`. Use smaller explicit windows; the function does
not split a declared window silently.

HTTP denials are reported as `HTTP_403`, `HTTP_429`, etc.; transport failures as
`HTTP_TRANSPORT_FAILURE`. Other important reasons include
`QUERY_BOUNDS_NOT_CONFIRMED`, `SERVICE_FORM_CHANGED`, `EXPORT_COUNT_MISMATCH`,
`INVALID_OFFICIAL_CSV` and `OUTPUT_ALREADY_EXISTS`. Inspect the declared request
or service state before retrying. Failed acquisition leaves no completed output,
and successful acquisition never replaces existing bytes.

## Migration from Selenium

Replace browser-script invocations with the function or CLI above. Chrome,
webdriver and Selenium are absent from the runtime dependencies. Historical
Selenium acquisition entry points are deprecated and disabled in the source
project; legacy file-lock/concatenation helpers retain their historical role.
Keep existing original exports and provenance unchanged. A new acquisition
creates a separate snapshot, even when its query returns the same ACNs.

Pass each `source.csv` path and its source SHA-256 from the acquisition manifest
into the separately reviewed curation profile. Preserve incident-month coverage, download order and the
collection interval. The curation component checks the exported Time.Date range;
query membership alone can include an earlier-month record. Analyst-sidecar
isolation and downstream research methods remain the consuming components'
responsibilities.
