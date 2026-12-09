# Curating Aviation Safety Narratives: A Reproducible ASRS Dataset and Source-Preparation Instrument

Curtis M. Oden

Marymount University

December 9, 2026

## Abstract

Research with aviation-safety narratives requires a stable relationship between the records retrieved, the text analyzed, and the source-selection rules. This article describes a curated corpus of NASA Aviation Safety Reporting System (ASRS) narratives and a reusable Python instrument for preparing official exports. The fixed release contains 14,226 records and 17,227 narrative units derived from four official exports collected on December 8, 2026. Its source frame uses exported incident months from April 2024 onward and a declared availability restriction requiring Report 1 narrative, analyst synopsis, anomaly, and primary-problem content. Of 14,243 source records, five preceded the temporal boundary and twelve lacked usable primary-problem content; four blank spacer rows are separately audited. Canonical text retains source wording while applying edge trimming and a versioned replacement of specified de-identification tokens. Analyst products remain in a separate sidecar. The distributed artifact includes original exports and query criteria, the frozen profile, complete row dispositions, narrative provenance, checksums, descriptive statistics, and the selected software source. Technical checks establish file and record integrity, prescribed transformation behavior, and reproducible loading. An accompanying notebook verifies the fixed artifact before reporting its composition. The corpus supports narrative-based research with explicit source boundaries, while the preparation instrument provides browser-free acquisition and reusable curation for separately versioned collections.

*Keywords:* aviation safety, ASRS, data curation, narrative research, research provenance, reproducibility

## Background and Purpose

An aviation-safety narrative corpus is also a record of selection and processing decisions. Researchers need to identify which source accounts entered the corpus, how their text changed, and which metadata belong to the original reporting system. Documentation frameworks for language data and machine-learning datasets emphasize these relationships between population, collection, preparation, and intended use (Bender & Friedman, 2018; Gebru et al., 2021). The dataset described here makes those decisions inspectable through a fixed artifact and a reusable preparation instrument.

NASA's Aviation Safety Reporting System (ASRS) provides voluntarily submitted accounts of aviation-safety situations. Its Database Online (DBOL) distributes de-identified reporter narratives together with analyst-coded fields and synopses (National Aeronautics and Space Administration [NASA], n.d.-b). These different information products support distinct research questions. A narrative can serve as the supplied account for text analysis, while an analyst synopsis can become a separately defined comparison object. Preserving their separation gives researchers an explicit basis for deciding which source can support a later measurement.

The contribution comprises a fixed narrative dataset, its accompanying source documentation, and ASRS Curation 0.1.0, a Python package with library, command-line, and notebook interfaces (Oden, 2026a, 2026b). Source admission is automated under declared rules. The distributed corpus supplies the source frame for subsequent investigations; researchers retain responsibility for their research questions, sampling, labels, model settings, and inferential procedures. This separation allows the same curated artifact to support multiple studies without repeating source preparation for each application.

## Methods

### Official Source and Snapshot Construction

The source collection consists of four official DBOL CSV exports obtained on December 8, 2026, between 21:17 and 21:37 UTC. Their requested incident-month windows were April–December 2024, January–June 2025, July–December 2025, and January–December 2026. They contained 4,135, 3,093, 3,044, and 3,971 source records, respectively. The combined 14,243 distinct accession numbers reconciled to the full-query count. This reconciliation establishes the recorded collection's size; its approximately 20-minute collection interval remains part of its identity.

The requested upper window extended through December 2026, while actual exported incident months extended through September 2026. Both properties are retained. The snapshot is defined by its original source-file bytes, query criteria, collection interval, and SHA-256 identities. It represents the preserved official exports at that collection, with their observed date coverage. A later query of the live service constitutes a new collection.

DBOL supplies official CSV exports with one incident record per data row (NASA, n.d.-b). The source files have two header rows: a section band and a field-name row. ASRS Curation addresses columns through paired names, such as Time.Date and Report 1.Narrative, so column position alone does not determine meaning. UTF-8 decoding is strict, and the CSV reader preserves the official export's inherited parsing behavior. Source files remain unchanged throughout curation.

The original collection predates the browser-free acquisition function released with software 0.1.0. Its preserved acquisition records therefore remain the history of this dataset. For subsequent collections, `download_asrs(start_month, end_month, output_dir)` submits the public query forms over HTTP, maintains session state in memory, confirms date bounds and reported counts, and preserves original CSV and query-criteria responses. The observed service ceiling is 5,000 records per export. Oversized requested ranges are automatically divided into consecutive month windows, whose outputs retain chronological order. An over-limit single month produces a reason-coded service limitation. Acquisition creates a separate source collection; loading the fixed dataset requires no live DBOL query.

### Temporal Frame and Exported-Date Admission

A historical archive requires an explicit temporal scope for researchers to reuse the same source population. The temporal boundary here is the exported incident month from April 2024 onward. The dated ASRS coding form supplies an explicit April 2024 anchor for this restriction (NASA, 2024b). This is a local source-frame choice. Incident month identifies the temporal field available in the export; submission, receipt, coding date, and record-level assignment to a taxonomy revision remain distinct properties. The restriction therefore defines a reproducible population without assigning each record a coding version.

Applying the boundary to distributed source values makes temporal admission independently inspectable. The official queries returned five records whose exported Time.Date values preceded April 2024. The curator excluded those records with `INCIDENT_MONTH_BEFORE_LOWER_BOUND`, preserving their source rows and identifiers in the audit. It used the full-frame boundary, rather than treating each download window as an additional exclusion rule. The frozen profile also records the declared upper month, December 2026. Original dates were retained as supplied; the procedure introduced no date reconstruction.

### Analyst-Product Availability as a Source Restriction

Variation in available source-processing products can complicate comparisons across records. NASA describes expert analysts reading and classifying reports before incorporating the de-identified account and their observations into the database (NASA, n.d.-c). The curation profile uses a conservative, observable restriction: an admitted record must contain Report 1 narrative, an analyst synopsis, an anomaly value, and a primary-problem value after the specified cleanup. This choice creates a frame with a common pattern of available source products.

Availability is the operational restriction; review depth and reasons for an omitted field remain unobserved where the source supplies no explanation. The curator introduces no semantic quality score, manual adjudication, or inferred explanation for absence. It records the values' availability and the applicable exclusion reason. In this snapshot, all twelve structural exclusions lacked a usable primary-problem value after cleanup. The Report 1, synopsis, and anomaly requirements generated no additional structural exclusions among date-admitted records.

Contributing factors, result, Aircraft 1 flight phase, and Person 1 function remain optional. Their availability can inform a later analysis, but their absence does not narrow the curated frame. Analyst text and codes are stored in a sidecar keyed by record identifier. The narrative-only loader supplies neither synopsis nor coding values to a consuming text instrument. This arrangement allows source selection to use product availability while preserving an explicit narrative evidence boundary.

### Record Identity and Inherited Narrative Structure

Stable identifiers and input order distinguish a repeated source entry from a new observation. The trimmed ASRS accession number (ACN) is the record identity. The profile preserves the declared input-file order and each file's logical CSV record order. Its implementation reserves an ACN at its first occurrence, before temporal and structural admission, and audits later occurrences with a pointer to the first. The present collection contains no duplicate ACNs. The distributed profile freezes this behavior for the exact source identities included in the release.

NASA combines reports concerning the same incident into a source record and may edit repetitive material from supplemental accounts (NASA, n.d.-a). The curator inherits that arrangement. Report 1 becomes evidence unit E001; a nonempty Report 2 becomes E002. Narratives remain separate units, and a missing Report 1 is not replaced by Report 2. The procedure performs no additional event clustering or semantic cross-record merge, preserving the source's record boundary and the distinction between its accounts.

Blank spacer rows also receive dispositions. Each data row after the two headers has an input-file position, logical CSV record number, and fingerprint of its decoded cells. A row without an ACN receives `MISSING_ACN`. Logical record numbers locate CSV records even when a narrative cell spans several physical text lines. The audit therefore accounts for both incident records and non-record rows.

### Canonical Narrative Text and Provenance

Comparisons of extracted text and evidence spans require a defined representation. Text preparation uses a deliberately bounded transform. NASA's abbreviation document identifies ZZZ, ZZZZ, and ZZZZZ among its de-identification conventions, including distinct conventions for numbered placeholders (NASA, 2024a). The `asrs-redaction-v1` transform trims narrative-cell edges and replaces standalone, case-insensitive instances of those three token forms with `[REDACTED]`. Exact token boundaries constrain the edit: embedded strings, longer runs, numbered placeholders, internal wording, punctuation, and case retain their exported form. Abbreviation expansion and semantic rewriting are outside canonicalization.

The marker is declared non-content. Each evidence unit retains the decoded source-cell hash, canonical-text hash, leading and trailing trim counts, replacement count, and transform identity. Subsequent text spans use half-open character intervals in canonical evidence-unit text. Source-cell bytes, decoded-cell characters, and canonical-text characters are separate coordinate bases; recording them explicitly prevents an offset from silently referring to a different representation. A source containing the reserved marker causes a normalization failure rather than an ambiguous transformation.

Discrete codes use their own cleanup rule. After trimming, a value made entirely of the prescribed placeholder groups and their nonword separators becomes empty; mixed substantive content is preserved. The resulting statuses distinguish `present`, `blank`, `redacted`, and `missing_column`. This code-field rule is separate from the narrative boundary transform. Synopsis receives edge trimming, and its content remains in the sidecar. These limited operations retain the source language and make each derivative traceable to its original cell.

## Data Records and Corpus Composition

The fixed dataset is `asrs-narratives-2026-12-08-v1`, distributed under the release tag `data-2026-12-08-v1` (Oden, 2026b). Its 14,226 records represent 99.88% of the 14,243 original source records. Table 1 distinguishes source records from the four blank spacer rows, preserving the denominator used for each stage.

**Table 1**

*Source-Admission Flow for the Fixed Release*

| Stage or disposition | Count |
|---|---:|
| CSV data rows after both headers, including spacers | 14,247 |
| Blank spacer rows without ACNs | 4 |
| Original source records with distinct ACNs | 14,243 |
| Duplicate-ACN exclusions | 0 |
| Earlier exported incident-month exclusions | 5 |
| Date-admitted source records | 14,238 |
| Required-coding exclusions: unusable primary problem | 12 |
| Included curated records | 14,226 |

*Note.* The complete ledger contains 14,226 included and 21 excluded rows: four spacers, five temporal exclusions, and twelve structural exclusions. The source-record denominator is 14,243. Temporal admission precedes the structural checks; records outside the month frame retain their temporal disposition.

The included frame covers 30 incident months, April 2024 through September 2026. Its year counts are 4,131 for April–December 2024, 6,128 for January–December 2025, and 3,967 for January–September 2026. These counts are calculated from exported incident months in the included records, independently of the source files' requested windows. NASA reports that DBOL is updated monthly (NASA, n.d.-a). The unequal observation periods and that update process require care when interpreting a distribution across years or recent months.

**Table 2**

*Narrative Composition and Canonical-Text Characteristics*

| Characteristic | Value |
|---|---:|
| Records with one narrative unit | 11,225 |
| Records with two narrative units | 3,001 |
| Percentage with two narrative units | 21.10% |
| Total narrative units | 17,227 |
| Mean canonical characters per record | 1,646.12 |
| Median canonical characters per record | 1,204 |
| Minimum canonical characters per record | 29 |
| Maximum canonical characters per record | 21,362 |
| Records containing token replacements | 7,336 |
| Percentage containing token replacements | 51.57% |
| Total replaced tokens | 19,405 |

*Note.* Character counts sum the canonical narratives within each included record and include the explicit marker's characters. They describe text length, not model-token counts. Replacement counts refer only to the declared transform's token forms.

Table 3 reports analyst-field availability within the admitted frame. Required fields are complete by construction. Optional contributing-factor values are also present throughout this release, while the other optional fields retain their observed missingness. A nonempty field can include a source category indicating uncertainty or an unknown value; `present` describes exported content after cleanup, rather than the completeness of knowledge about an event.

**Table 3**

*Analyst-Field Availability Among 14,226 Included Records*

| Field | Admission role | Present or nonempty | Blank after cleanup |
|---|---|---:|---:|
| Analyst synopsis | Required | 14,226 | 0 |
| Anomaly | Required | 14,226 | 0 |
| Primary problem | Required | 14,226 | 0 |
| Contributing factors | Optional | 14,226 | 0 |
| Aircraft 1 flight phase | Optional | 13,904 | 322 |
| Person 1 function | Optional | 14,106 | 120 |
| Result | Optional | 13,662 | 564 |

*Note.* The six coding columns had only `present` or `blank` statuses among included records in this release; no included coding value was classified as `redacted` or `missing_column`. Synopsis uses a separate nonempty-text check. Optional-field absence produced no exclusions.

The ZIP archive contains 29 files and occupies 22,040,149 bytes. Original source exports and query criteria are included alongside the curated derivative. Table 4 identifies its principal data records. UTF-8 JSON Lines files contain one compact, sorted-key object per line with LF line endings. The representation uses a portable text format, consistent with research-data management guidance on interpretable formats and accompanying metadata (Michener, 2015). A researcher can read its records with Python's standard library or import them into another environment while retaining the same frozen curation.

**Table 4**

*Principal Files in the Dataset Artifact*

| File or directory | Contents and role |
|---|---|
| `corpus/records.jsonl` | Record ID, ordered narrative evidence units, and declared non-content markers. |
| `corpus/analyst-sidecar.jsonl` | Included-record synopses, cleaned codes, and coding availability statuses. |
| `corpus/provenance.jsonl` | Included-record source pointers, source checksums, incident months, and narrative transformation metadata. |
| `corpus/curation-audit.jsonl` | Every source-row disposition, reasons, row fingerprint, and identity/order pointers. |
| `corpus/manifest.json` | Processing profile, ordered input identities, software identity, output hashes, and counts. |
| `profile.json` | Frozen admission, transform, ordering, and source-hash configuration. |
| `release-manifest.json` | Fixed-release identity and hashes for the bundled files. |
| `statistics.json` | Descriptive statistics computed from the verified corpus. |
| `sources/` | Original official CSVs, query criteria, and historical collection metadata. |
| `software/` | Selected software source and build metadata for processing reproducibility. |

*Note.* The archive also contains a data dictionary, source/rights notice, citation metadata, and an explanatory README. Narrative, sidecar, and provenance records share the same included-record IDs and order. The historical acquisition receipt remains preserved; the frozen profile defines the released curation.

## Technical Validation

Validation links the published artifact to both its source files and its specified processing rules. The original four source hashes were checked before construction, and all source rows reconciled to the included and excluded totals. Included IDs are unique, and record, sidecar, provenance, and audit identities agree. Each narrative's canonical-text hash is checked against its provenance. Packaging checks compared bundled content with the file manifest, and the descriptive notebook verified the release manifest against the external descriptor. GitHub's uploaded-asset digest matched the locally computed ZIP digest. These checks address distinct boundaries: source identity, record linkage, text representation, packaging, and distribution.

The four curated data-file hashes exactly match the previously verified generation from the same source snapshot. The fixed release records its selected software and frozen-profile identities in a new processing manifest. Its archive SHA-256 is `167477ce063542e9cd0bde3d23cd2f158a67adf58caacaffa764d6df71d36b76`. The repository's versioned dataset descriptor records that external checksum and the processing-manifest identity. Verifying an externally preserved archive identity before reading its internal manifests binds subsequent checks to the selected release.

Software validation covered 22 package checks on Linux with Python 3.10 and Windows with Python 3.12. Separate delivery checks exercised isolated wheel installation and source-archive content, replayed the eight recorded operations of a successful official HTTP export, and executed the descriptive notebook against the fixed dataset. The HTTP replay used the preserved responses of a 496-record April 2024 query; it was a transport check, separate from the four-export corpus construction. The full dataset was prepared and packaged on the development Mac. Platform checks establish the tested software behavior, while the source reports retain their observational character.

The descriptive notebook verifies the ZIP, the bundled release manifest, and its listed file identities before computing record flow, exclusions, incident-month coverage, narrative multiplicity, character lengths, and replacement counts. A bounded sidecar audit supplied the availability counts in Table 3. For the twelve structural exclusions, source-row pointers and the released cleanup rule confirmed that primary problem was the missing required field. These summaries require no model inference, relabeling, or new live data retrieval.

## Usage and Interpretation

### Loading the Fixed Artifact

Researchers should obtain the ZIP named in the versioned dataset descriptor and verify its SHA-256 before extraction. After that verification, the processing manifest provides the identity required by the narrative loader. The following example assumes the extracted dataset directory is available locally:

```python
import json
from pathlib import Path
from asrs_curation import describe_corpus, load_records

artifact = Path("asrs-narratives-2026-12-08-v1")
release = json.loads((artifact / "release-manifest.json").read_text(encoding="utf-8"))
corpus = artifact / "corpus"
expected = release["corpus_manifest_sha256"]

summary = describe_corpus(corpus, expected_manifest_sha256=expected)
print(summary["flow"]["included"])
records = load_records(corpus, expected_manifest_sha256=expected)
```

The example returns 14,226 included records in the summary and a narrative-record iterator. The supplied notebook expands this verification and reporting sequence. For a new source collection, researchers can call the acquisition function, declare an ordered profile from the collection manifest's source paths and hashes, and invoke `curate(profile_path, new_output_dir, source_root=collection_dir)`. This creates a separately identified corpus. Existing outputs remain unchanged.

### Reuse Boundaries

The fixed corpus supports analysis of the supplied safety accounts, their language, and separately defined relationships to analyst products. It contains no inherited train/test division, generated responses, support labels, or model-context filter. A later study can define these components while preserving the source identities. Researchers comparing generated summaries with analyst synopses can use the common record IDs to declare that comparison explicitly; access to the sidecar does not make its text part of the narrative-only evidence interface.

Population and collection context shape how language datasets support generalization (Bender & Friedman, 2018). The availability restriction conditions the population represented by this release. The high retained fraction describes the observed source flow; it supplies no assumption that missing primary-problem content is random or unrelated to event characteristics. The omission causes remain unknown where the export provides no reason. A study focused on such missingness can inspect the preserved excluded source rows and audit without changing the fixed admitted frame.

ASRS source characteristics also govern interpretation. NASA identifies voluntary reporting and self-reporting bias and cautions against interpreting report frequency as event prevalence (NASA, n.d.-a). Temporal counts therefore describe this snapshot's records. The incident-month restriction identifies a defined time frame, while receipt, processing, and coding histories remain separate. Analyses across event groups or time periods should state their denominators and source-selection conditions.

Canonical text preserves the declared representation, including source abbreviations and de-identification conventions outside the three replaced standalone token forms. Researchers using sentence extraction, evidence spans, or language models should retain the canonical text version and its non-content marker, and document any additional derived representation. Creating such derivatives with explicit provenance preserves the relationship between a researcher's analysis and the distributed source corpus.

### Availability, Versioning, and Citation

The software and fixed dataset are separately versioned GitHub releases, with APA software and dataset references provided below. Repository access is controlled by its permissions. Source attribution and applicable use context accompany the original NASA materials in `RIGHTS_AND_SOURCE.md`; authored software and documentation retain their separate rights records. The software release, dataset release, and original NASA source should remain distinguishable in research citations and methods descriptions.

A change to source membership, canonicalization, or profile settings calls for a new dataset identity. Documentation or application software can evolve while an existing artifact retains its bytes and checksums. This version separation gives researchers an inspectable basis for reuse, consistent with documentation approaches that connect dataset composition, preparation, and intended application (Gebru et al., 2021). The released artifact and its preparation instrument provide that basis for subsequent narrative research.

## AI Assistance and Authorship Disclosure

I, Curtis M. Oden, assert authorship of this report and retain responsibility for its research decisions, accuracy, source attribution, and conclusions. I used OpenAI Codex to assist with drafting, organization, editing, source discovery, and preparation of supporting code and deterministic validation scripts. The reported dataset statistics were produced through documented computations against the locked ASRS artifact. I directed the work and retain final editorial authority over the content and its interpretation.

## References

Bender, E. M., & Friedman, B. (2018). Data statements for natural language processing: Toward mitigating system bias and enabling better science. *Transactions of the Association for Computational Linguistics, 6*, 587–604. https://doi.org/10.1162/tacl_a_00041

Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé, H., III, & Crawford, K. (2021). Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92. https://doi.org/10.1145/3458723

Michener, W. K. (2015). Ten simple rules for creating a good data management plan. *PLOS Computational Biology, 11*(10), Article e1004525. https://doi.org/10.1371/journal.pcbi.1004525

National Aeronautics and Space Administration. (n.d.-a). *About ASRS data*. https://asrs.arc.nasa.gov/search/dbol/aboutdata.html

National Aeronautics and Space Administration. (n.d.-b). *ASRS database online*. https://asrs.arc.nasa.gov/search/database.html

National Aeronautics and Space Administration. (n.d.-c). *Report processing*. https://asrs.arc.nasa.gov/overview/report.html

National Aeronautics and Space Administration. (2024a). *ASRS abbreviations: Encode/decode* (May 2024). https://asrs.arc.nasa.gov/docs/dbol/ASRS_Abbreviations.pdf

National Aeronautics and Space Administration. (2024b). *ASRS coding form* (April 2024 revision). https://asrs.arc.nasa.gov/docs/dbol/ASRS_CodingTaxonomy.pdf

Oden, C. M. (2026a). *ASRS Curation* (Version 0.1.0) [Computer software]. GitHub. https://github.com/curtisoden/asrs-curation/releases/tag/v0.1.0

Oden, C. M. (2026b). *ASRS narratives curated from the December 8, 2026 official export snapshot* (Version asrs-narratives-2026-12-08-v1) [Data set]. GitHub. https://github.com/curtisoden/asrs-curation/releases/tag/data-2026-12-08-v1
