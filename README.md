# ASRS Curation

Prepare reproducible narrative corpora from official NASA Aviation Safety
Reporting System (ASRS) Database Online CSV exports. The Python library, command
line and notebook use the same curation function. Python 3.10 or later is
required; the runtime uses the standard library.

This development edition defines a reviewable source-processing workflow. Its
profile and output manifests identify development candidates. A fixed dataset
release, article and distribution terms will receive their own version records.

## Start with your export

Preserve your original CSV and the official query criteria. The export has two
header rows. ASRS Curation uses paired section/field names to locate columns;
it reads UTF-8 and retains source-file identities and logical CSV row numbers.

```zsh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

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
Its execution switch starts off. The notebook displays counts and hashes;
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
outside Git source history. A reader's access to this private development
repository does not establish a public dataset distribution license.

## Development checks

Install pytest in a development environment, then run `python -m pytest -q`.
The tests use authored synthetic fixtures. Test dependencies and Jupyter are
separate from the installed library's runtime requirements.
