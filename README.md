# ASRS Curation

Prepare reproducible narrative corpora from official NASA Aviation Safety
Reporting System (ASRS) Database Online CSV exports. The Python library, command
line and notebook use the same curation function. Python 3.10 or later is
required; the runtime uses the standard library.

Version 0.1.0 provides browser-free acquisition and source curation. Curation
profiles and output manifests identify development candidates until a dataset
profile is frozen. Dataset, article and distribution versions are recorded
separately from the software release.

## Start with your export

Preserve your original CSV and the official query criteria. The export has two
header rows. ASRS Curation uses paired section/field names to locate columns;
it reads UTF-8 and retains source-file identities and logical CSV row numbers.

```zsh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

## Download official source data

Use an explicit inclusive incident-month window and a new output directory:

```python
from asrs_curation import download_asrs

acquisition = download_asrs("2024-04", "2024-04", "data/april-2024")
print(acquisition["source"]["source_records"])
```

The equivalent CLI is:

```zsh
asrs-curation download --start 2024-04 --end 2024-04 --output data/april-2024
```

The function downloads the requested range automatically. If a query exceeds
NASA's 5,000-record limit, it divides the range into smaller consecutive month
windows and repeats until each export fits. Windows are preserved in chronological
order with original CSV, criteria and provenance manifests. The root manifest's
`sources` list supplies ordered paths and hashes for subsequent curation.

No browser, driver, JavaScript runtime, API key or GUI interaction is required.
This is the published acquisition function; the earlier Selenium workflow is
deprecated. Existing output directories are refused. A single month that exceeds
the service ceiling returns `SINGLE_MONTH_EXPORT_LIMIT_EXCEEDED`; the client
does not introduce a different topic/record filter. Access and source-format
failures remain reason-coded. Timeout defaults to 30 seconds per request.

Acquisition preserves what NASA exports. The curation profile subsequently
checks exported months and source availability. Study execution loads the fixed
curated corpus; it does not requery NASA on every run. See
[acquisition details](docs/acquisition.md) for provenance and migration.

## Curate your preserved exports

Copy [the profile example](examples/profile.json) and replace its source path,
SHA-256, inclusive incident-month bounds and profile ID. Obtain the hash with
Python's `hashlib.sha256(Path("your-export.csv").read_bytes()).hexdigest()`.
Input paths resolve against the profile's directory, or `--source-root`.
List multiple exports in the intended precedence order.

```zsh
asrs-curation curate --profile profile.json --output output/corpus-candidate
asrs-curation verify output/corpus-candidate
```

For a notebook, install Jupyter in your research environment and open
[Prepare_ASRS_Corpus.ipynb](notebooks/Prepare_ASRS_Corpus.ipynb).
Its acquisition and curation execution switches start off. The notebook displays counts and hashes;
narratives and analyst fields remain in the output files.

## Use narrative records in Python

```python
from asrs_curation import load_records

# Pin this hash from the independently preserved manifest for a fixed corpus.
records = load_records("output/corpus-candidate", expected_manifest_sha256=known_hash)
for record in records:
    record_id = record["record_id"]
    evidence = record["evidence_units"]
```

Each record has a source ID and one or two narrative evidence units. Analyst
synopses and discrete codes are stored separately. Review the
[data contract](docs/data-contract.md) for admission, text offsets, missing values,
duplicates and audit reasons. The core loader returns narrative records only.

Repeated curation to a new directory with identical source bytes, profile bytes
and implementation produces identical output bytes, including the manifest.
Original exports and existing output directories remain unchanged. A failed
parse, invalid date, source hash mismatch or reserved narrative marker prevents
promotion of a completed output. Correct the declared input or record the source
issue before retrying; software does not repair dates or narrative content.

## Research applications and access

The corpus can support qualitative exploration, text analysis and other
declared research protocols. An availability restriction selects records with
Report 1 narrative, synopsis, anomaly and primary-problem content. It represents
source-processing consistency; investigators should assess its implications
for their own population and research question.

See [Synthetic Truth applications](docs/synthetic-truth.md) for adapting the
narrative records to an evidence-based generation/measurement workflow. ASRS
source rules are explained in the data contract. Model tasks, sampling and
outcome analysis belong to the consuming research protocol.

See [rights and citation](RIGHTS.md). Official exports and curated data are kept
outside Git source history. The repository, article and versioned releases are
publicly accessible.
Source attribution and existing rights are documented separately in RIGHTS.md.
Authored software is available under MIT; NASA ASRS source exports are
public-domain U.S. federal publications. Dataset/release materials are available
under CC BY 4.0 as described in RIGHTS.md and LICENSE-DATA.

## Development checks

Install pytest in a development environment, then run `python -m pytest -q`.
The tests use authored synthetic fixtures. Test dependencies and Jupyter are
separate from the installed library's runtime requirements.

## Locked dataset and descriptive example

The fixed dataset release is described in [the release descriptor](datasets/asrs-narratives-2026-12-08-v1.json).
Use [the descriptive notebook](notebooks/Describe_Locked_ASRS_Artifact.ipynb) to verify the release checksum
and report its record flow, source coverage, narrative lengths and redactions.
The notebook reads the published artifact and makes no NASA or model requests.
Software and dataset releases have separate identities.

## Curation article

See [the ASRS curation and data article](papers/asrs-curation-data.md) for the
source-frame rationale, processing decisions, corpus statistics, validation and
reuse guidance, with APA references to the software, dataset and NASA sources.
The aviation-human-factors and computational context used to position the
resource is integrated into the curation article.

## Public access

The [curation article](papers/asrs-curation-data.md), software and fixed dataset
are publicly accessible through this repository and its releases. The fixed
release bytes and checksums are unchanged. Private-access wording preserved in
initial release assets describes their original distribution context; see
[the current access and rights notice](RIGHTS.md).
