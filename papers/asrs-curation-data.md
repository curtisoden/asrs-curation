# A Fixed Curated Corpus of Aviation Safety Reporting System Narratives for Reproducible Human-Factors Research

Curtis M. Oden

Marymount University

## Abstract

The NASA Aviation Safety Reporting System (ASRS) provides voluntary, de-identified aviation-safety narratives together with analyst synopses and coded fields. Direct Database Online exports require researchers to document decisions about source boundaries, record identity, field availability, text representation, and provenance. This article presents a fixed, checksum-identified ASRS narrative corpus designed to support reproducible, source-bounded narrative and human-factors research. The release contains 14,226 source-admitted records and 17,227 narrative units from four official exports collected on December 8, 2026. Its source frame uses exported incident months from April 2024 onward and requires available Report 1 narrative, analyst synopsis, anomaly, and primary-problem content. The release preserves source exports and query criteria, complete row dispositions, canonical-text provenance, analyst products in a separate sidecar, frozen curation settings, checksums, and descriptive documentation. Technical checks address source identity, record linkage, text transformation, archive integrity, and reproducible loading. The primary use case is comparative and methodological research that requires stable records, traceable evidence units, and explicit separation of reporter and analyst products. Findings remain bounded by ASRS reporting processes and the declared temporal and availability frame.

*Keywords:* aviation safety; Aviation Safety Reporting System; human factors; narrative data; data curation; provenance; reproducibility

## Background & Summary

Narrative-based ASRS research requires decisions about record admission, source dates, field availability, narrative units, text normalization, and linkage to analyst products. These decisions affect which records and representations can support a study, and ASRS itself does not prescribe all of them. Direct DBOL exports preserve source material but do not by themselves provide a fixed research corpus with documented provenance and dispositions.

ASRS human-factors, incident-analysis, search, text-analysis, and generative-language research includes the following targeted literature context. Sources were identified through Crossref and OpenAlex searches conducted on December 24, 2026, together with authoritative NASA ASRS pages and sources identified from those results.

**Table L1. Targeted literature-search scope**

| Element | Scope |
|---|---|
| Databases | Crossref and OpenAlex |
| Search date | December 24, 2026 |
| Search terms | “Aviation Safety Reporting System,” “ASRS narratives,” “ASRS aviation human factors,” “ASRS topic modeling,” “ASRS natural language processing,” “ASRS HFACS” |
| Inclusion focus | Work that substantially uses or analyzes NASA ASRS records, narratives, or the ASRS reporting/program context |
| Exclusion during screening | Records concerning unrelated uses of ASRS as an acronym and results not substantively about NASA ASRS |
| Additional sources | Authoritative NASA ASRS pages and references identified through database results |
| Review status | Targeted context review; not a systematic search or exhaustive census of ASRS literature |

NASA’s Aviation Safety Reporting System (ASRS) operates as a voluntary, confidential, and non-punitive aviation incident-reporting program. DBOL distributes de-identified records that may include reporter narratives, analyst synopses, and coded fields (National Aeronautics and Space Administration [NASA], n.d.-b). ASRS combines reports concerning one incident and may edit repetitive or extraneous material from supplemental narratives (NASA, n.d.-a). ASRS accepts voluntary, self-reported accounts and does not independently verify or validate report details; therefore, ASRS data support many research purposes but cannot establish event prevalence or represent all aviation activity (NASA, n.d.-a).

ASRS narratives have supported both aviation human-factors research and computational methods. Sarter and Alexander (2000) analyzed error types and error-detection mechanisms, while Bliss, Freeland, and Millard (1999) examined alarm-related incidents and Tiller and Bliss (2017) categorized near-collision close calls. Mosier et al. (2012) used ASRS and National Transportation Safety Board reports to examine decision-making issues and outcomes, and Fercho, Beringer, and Donovan (2024) combined a literature review with ASRS reports to examine factors associated with pilot response times to alerts. Vempati, Woods, and Solano (2023) used the Human Factors Analysis and Classification System to analyze general-aviation pilot narratives. Together, these studies show ASRS’s continuing role in descriptive, taxonomic, and human-factors analyses.

ASRS text has also supported search and automated analysis. Switzer, Khan, and Muhaya (2011) investigated subjectivity classification, Kierszbaum and Lapasset (2020) applied distilled BERT to question answering, and Paradis, Kazman, Davies, and Hooey (2021a) evaluated topic modeling. Paradis, Kazman, Davies, and Hooey (2021b) proposed a survey protocol for assessing the meaningfulness and usefulness of automated topic finding. Subsequent work has assessed UAS terminology through seed topic modeling (Paradis, Davies, & Hooey, 2023), safety-event detection in large text reports (Dou, Keller, & Gao, 2024), and generative-language-model applications (Tikayat Ray et al., 2023). Paradis et al. (2025) further described a system for deep searching and curation of ASRS information.

Established ASRS work demonstrates both the source’s value for human-factors investigation and the need to distinguish narrative evidence, analyst interpretation, and derived categories. Computational studies extend that need to reproducible retrieval and representation: technical performance may improve without establishing operational usefulness, and different source frames can make results difficult to compare. The resulting gap is not a lack of ASRS reports, but a lack of consistently identified, fixed research corpora whose record membership, text representation, analyst-product relationships, and provenance are available for reuse.

Technical text quality therefore does not by itself establish operational usefulness or construct validity. ASRS reporting, analyst processing, and source selection can also affect which records are available and how their narratives should be interpreted. A fixed corpus cannot substitute for a study-specific sampling, coding, or inferential design, but it can provide a stable basis for source-bounded comparative research and methods work in which records, text representations, and source provenance remain fixed.

The principal community need addressed by this corpus is a fixed, provenance-preserving ASRS evidence source for research that requires stable records and explicit relationships among reporter text, derived evidence units, and analyst context. This need appears in human-factors coding, narrative text analysis, safety-event detection, and source-bounded computational evaluation. It also applies when a study compares narratives with analyst summaries or diagnoses how derived representations preserve or alter source meaning. The corpus provides that infrastructure without prescribing a downstream task, label, model, or inferential design.

This article describes the fixed ASRS narrative corpus and reproducible curation instrument. The release preserves the source exports and their selection history, freezes admission and text rules, provides complete row dispositions and provenance, and separates reporter narratives from analyst products. The primary use case is source-bounded comparative or methodological research requiring a stable, documented source frame. The resource should not be used to estimate prevalence or rates, establish representativeness, determine causality or responsibility, or make operational safety judgments.

## Methods

### Source Collection and Snapshot

Fixing the source snapshot before analysis permits later work to distinguish source identity from curation and software behavior. The source collection comprises four official DBOL CSV exports obtained on December 8, 2026, at approximately 21:17 to 21:37 UTC. The requested incident-month windows covered April–December 2024, January–June 2025, July–December 2025, and January–December 2026. The exports contained 4,135, 3,093, 3,044, and 3,971 source records, respectively.

The release preserves the four exports unchanged with their query criteria and collection metadata. Source-file bytes, source checksums, collection interval, frozen profile, and archive checksum identify the fixed release. A later live DBOL query creates a new collection even if it appears to cover the same requested months.

The source files contain a section-header band and a field-name row. Curation addresses fields by their source names rather than relying solely on physical column position. Appendix A summarizes the source and release identifiers; the repository [data contract](https://github.com/curtisoden/asrs-curation/blob/6f1e8916228d93985d3295f5c53f8df31504bd6b/docs/data-contract.md) documents header handling, UTF-8 decoding, and CSV parsing behavior.

The fixed release name is `asrs-narratives-2026-12-08-v1`, and GitHub distributes it under `data-2026-12-08-v1`. The selected release archive has SHA-256 `167477ce063542e9cd0bde3d23cd2f158a67adf58caacaffa764d6df71d36b76` (Oden, 2026b).

ASRS Curation 0.1.0 provides a separately versioned Python instrument for acquiring and curating official exports (Oden, 2026a). The repository [acquisition documentation](https://github.com/curtisoden/asrs-curation/blob/6f1e8916228d93985d3295f5c53f8df31504bd6b/docs/acquisition.md) describes the browser-free acquisition interface, source preservation, export-range splitting, and reason-coded failures. The original snapshot predates this interface; its preserved exports and query records document that history. Loading the fixed dataset does not require a live DBOL query.

### Temporal Frame

An explicit temporal boundary was needed to make reuse and source-flow reconciliation possible. The temporal frame uses exported incident months beginning in April 2024, the start of the period associated with the published April 2024 ASRS Coding Taxonomy revision (NASA, 2024b). The profile implements that local research boundary as a source-frame rule based on exported `Time.Date` values. NASA does not publish record-level taxonomy assignments, so the boundary is a documented proxy for coding-regime consistency rather than an ASRS-stated effective date or an assignment of each record to a taxonomy version. Residual coding evolution within the period remains possible. The rule does not reconstruct submission, receipt, coding, or analysis dates.

The profile declares an upper month of December 2026, although observed incident months in the exports extend through September 2026. The requested upper window and observed source coverage remain distinct properties.

Applying the boundary to distributed source values identified five records whose exported incident month preceded April 2024. The curation excluded these records with `INCIDENT_MONTH_BEFORE_LOWER_BOUND` and retained them in the audit. The temporal rule applies to the full frame rather than independently to each download window.

### Analyst-Product Availability

ASRS describes expert analysts as reading and analyzing reports and incorporating their observations and the original de-identified report into the database (NASA, n.d.-c). Variation in available analyst products can complicate comparisons that require a common set of source information. The curation therefore admits a record only when its Report 1 narrative, analyst synopsis, anomaly, and primary-problem content remain usable after the profile applies its cleanup rules. This choice creates a frame with these observable products available. It does not imply that the associated reports received equivalent review depth or that researchers can determine why source fields were absent.

In this snapshot, all 12 structural exclusions lacked usable primary-problem content. Report 1, synopsis, and anomaly requirements did not produce additional structural exclusions among date-admitted records. Contributing factors, result, Aircraft 1 flight phase, and Person 1 function are optional; their absence does not narrow the corpus.

The profile contains no semantic quality score, manual adjudication, or inferred explanation for missingness. “Present” means that usable exported content remains after trimming and the profile’s discrete-code cleanup. The source export may use category values that indicate uncertainty or unknown status.

### Record Identity and Narrative Units

Stable record identity distinguishes a repeated source entry from a new observation and preserves source order. The trimmed ASRS accession number (ACN) serves as the record identity. The profile reserves an ACN at its first occurrence before temporal and structural admission and records later occurrences against the first pointer. The snapshot contains no duplicate ACNs. Appendix A summarizes the identity and disposition rules; the data contract provides the complete implementation.

The curation inherits ASRS’s source record boundary (NASA, n.d.-a). Report 1 becomes evidence unit E001, and a nonempty Report 2 becomes E002. Narrative units remain separate; Report 2 does not replace missing Report 1 content. The curation does not cluster records semantically or merge related source records beyond ASRS’s inherited record structure.

The audit assigns dispositions to blank spacer rows and source records. Rows without an ACN receive `MISSING_ACN`; Appendix A summarizes the retained disposition categories and source-row accounting.

### Canonical Narrative Text

Comparisons of extracted text and evidence spans require a declared representation. Canonical text therefore uses the `asrs-redaction-v1` transform. NASA identifies ZZZ, ZZZZ, and ZZZZZ among ASRS de-identification conventions, including distinct conventions for numbered placeholders (NASA, 2024a). The transform trims narrative-cell edges and replaces standalone, case-insensitive ZZZ, ZZZZ, and ZZZZZ token forms with `[REDACTED]`. Exact boundaries control the edit: embedded strings, longer runs, numbered placeholders, punctuation, internal wording, and case retain their exported form under the declared transform. Abbreviation expansion and semantic rewriting are outside canonicalization.

The profile declares `[REDACTED]` non-content. Claims or spans touching the marker require appropriate handling in downstream studies. A source occurrence of the reserved marker causes a normalization failure rather than an ambiguous replacement.

Each narrative unit retains provenance for source and canonical text, hashes, trim counts, replacement count, and transform identity. Subsequent spans use the documented character-offset convention in canonical text. Appendix A identifies the coordinate and cleanup rules and points to the data contract for the exact implementation.

Canonicalization is a derived representation, not an independent claim that the narrative is free of identifying or sensitive information. The transform neither replaces nor validates ASRS de-identification (NASA, n.d.-a).

## Data Records

The fixed release contains 14,226 source-admitted records and 17,227 narrative units derived from 14,243 distinct source records.

### Source-Admission Flow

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

The complete ledger contains 14,226 included rows and 21 excluded rows: four spacers, five temporal exclusions, and twelve structural exclusions. The included records represent 99.88% of the 14,243 source records. This high retained fraction describes the observed source flow and does not establish that missing primary-problem content is random or unrelated to event characteristics.

The included frame covers 30 exported incident months, April 2024 through September 2026. Exported-month counts in the included records are 4,131 for April–December 2024, 6,128 for January–December 2025, and 3,967 for January–September 2026. Unequal observation periods and DBOL’s monthly update process warrant care in temporal comparisons.

**Figure 1.** Included records by exported incident month. The bars describe this fixed snapshot and should not be interpreted as incident-frequency estimates or aviation activity prevalence.

![Included ASRS records by exported incident month](../figures/asrs-included-by-exported-month.svg)

### Narrative and Text Characteristics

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

Character counts sum canonical narratives within each record and include marker characters. They describe characters rather than model tokens. Replacement counts refer only to the declared transform and token forms.

### Analyst-Product Availability

| Field | Admission role | Present or nonempty | Blank after cleanup |
|---|---|---:|---:|
| Analyst synopsis | Required | 14,226 | 0 |
| Anomaly | Required | 14,226 | 0 |
| Primary problem | Required | 14,226 | 0 |
| Contributing factors | Optional | 14,226 | 0 |
| Aircraft 1 flight phase | Optional | 13,904 | 322 |
| Person 1 function | Optional | 14,106 | 120 |
| Result | Optional | 13,662 | 564 |

Required fields are complete by construction. Optional field absence did not produce source admission exclusions. “Present” describes exported content after cleanup rather than the completeness of knowledge about an event.

### Principal Release Files

Users need to distinguish data records from audit, provenance, source, and packaging metadata. The ZIP archive contains 29 files and occupies 22,040,149 bytes. The principal data records are:

| File or directory | Contents and role |
|---|---|
| `corpus/records.jsonl` | Record IDs, narrative evidence units, and declared non-content markers |
| `corpus/analyst-sidecar.jsonl` | Included-record synopses, cleaned codes, and availability statuses |
| `corpus/provenance.jsonl` | Source pointers, source checksums, incident months, and transformation metadata |
| `corpus/curation-audit.jsonl` | Every source-row disposition, reasons, fingerprints, and identity/order pointers |
| `corpus/manifest.json` | Processing profile, source identities, software identity, output hashes, and counts |
| `profile.json` | Frozen admission, transform, ordering, and source-hash configuration |
| `release-manifest.json` | Fixed-release identity and hashes for bundled files |
| `statistics.json` | Descriptive statistics from the verified corpus |
| `sources/` | Original official CSV exports, query criteria, and collection metadata |
| `software/` | Selected software source and build metadata |

The narrative, sidecar, and provenance records share included-record IDs and order. The archive also includes a data dictionary, source and rights notice, citation metadata, and README.

UTF-8 JSON Lines files contain one compact, sorted-key object per line with LF endings. These formats are readable by Python’s standard library and can be imported into other environments while retaining the frozen curation.

The repository [data contract](https://github.com/curtisoden/asrs-curation/blob/6f1e8916228d93985d3295f5c53f8df31504bd6b/docs/data-contract.md) provides the complete release-file fields, exact JSON Lines conventions, disposition reasons, and verification behavior.

### Illustrative Record Structure

A record in `corpus/records.jsonl` separates the record identifier, ordered narrative evidence units, and declared non-content markers. The following simplified example illustrates the narrative-only consumer view; it is not a real ASRS report:

```json
{
  "record_id": "EXAMPLE-001",
  "evidence_units": [
    {
      "evidence_id": "E001",
      "source": "report_1",
      "text": "Aircraft at [REDACTED]. Crew returned."
    }
  ],
  "non_content_markers": ["[REDACTED]"]
}
```

The canonical evidence unit retains the narrative text and source role. `non_content_markers` identifies the reserved marker as non-content; offsets and other transform details are not embedded in this file and remain available through the provenance records and downstream coordinate conventions. A separate analyst sidecar contains the included record’s synopsis and coding values, while provenance records link the record and narrative units to the source export and canonical-text transform. A consuming study should join these products only according to its declared research question and should not treat an analyst synopsis or code as an objective account of the event.

## Technical Validation

Validation addresses source identity, record linkage, text representation, packaging, and distribution; these checks differ from source accuracy or fitness for a particular research question. The project checked the original source hashes before construction, reconciled source rows to included and excluded totals, and confirmed unique included IDs. Record, sidecar, provenance, and audit identities agree. The project compared canonical narrative hashes with provenance, bundled content with the file manifest, and used the descriptive notebook to verify the release manifest before computing composition summaries.

Software checks covered Linux/Python 3.10 and Windows/Python 3.12 package environments. The project also tested isolated delivery, replayed preserved acquisition responses for a transport check, and executed the descriptive notebook against the fixed dataset. The repository and release audit document the exact package, replay, and notebook checks.

The integrity and reproducibility checks establish that the tested archive, file identities, record linkage, canonical-text outputs, and package behavior match the declared release. They do not independently establish ASRS source accuracy, the effectiveness of ASRS de-identification, construct validity for a downstream measure, representativeness, or operational utility.

## Usage Notes

To preserve the relationship between an analysis and the exact released artifact, researchers should obtain the fixed release through the GitHub release identified in the dataset citation, verify the archive checksum before extraction, and load through the processing manifest. The narrative loader can verify the corpus against the release manifest and the processing identity.

For a new source collection, ASRS Curation can acquire and curate a separately identified corpus according to a declared profile. Loading or viewing the fixed dataset does not require a live DBOL query. A change to source membership, canonicalization, or profile settings should create a new dataset identity rather than silently modify an existing release.

### Reuse Boundaries

The fixed corpus supports analyses of supplied safety accounts and separately defined relationships among narratives and analyst products. It contains no inherited train/test division, generated responses, support labels, or model-context filter. Downstream studies must define such components and report sampling and inferential procedures.

When generated summaries or classifications are compared with ASRS analyst synopses, record IDs can support explicit linking. Analyst text should not be presented as the reporter narrative or as an objective ground truth unless the downstream study defines that role. The narrative-only loader supplies neither synopsis nor coding values.

Population and collection context shape generalization. The temporal source frame and product-availability restriction bound the corpus. It represents neither all ASRS reports nor all aviation activity. Temporal counts describe this snapshot; receipt, processing, coding, and record-level taxonomy histories remain distinct properties.

Downstream text procedures should retain canonical text and its provenance whenever possible. Researchers should version and document additional derived representations and use offsets from the coordinate basis of the representation to which they refer.

### Limitations and Fitness for Use

ASRS accepts voluntary, self-reported accounts, so reporting may reflect selection and self-reporting biases (NASA, n.d.-a). NASA ASRS does not independently verify or validate report details (NASA, n.d.-a). Researchers therefore should not interpret the existence of records concerning a topic as evidence of prevalence in the National Airspace System.

The fixed corpus uses four official exports collected at one point and the declared April 2024–December 2026 source profile. Observed incident coverage ends in September 2026. Researchers should consider unequal export windows, monthly database updates, and the temporal frame in cross-period analyses.

The product-availability restriction conditions the represented population. Source exports provide no explanation for some missing fields. The curator introduces no inference that missingness is random or unrelated to report characteristics.

This release’s audit records source disposition, but the article does not claim to have established whether excluded records differ systematically from included records. A downstream missingness or representativeness analysis may compare observable characteristics when an appropriate denominator and purpose are defined; such a comparison requires a different research question and should not be inferred from source availability alone.

Canonicalization remains deliberately narrow and may not remove all potentially identifying or sensitive details. ASRS procedures de-identify narratives, but this repository does not independently verify that de-identification or guarantee re-identification risk.

The resource should not be used for prevalence estimation, aviation event-rate calculations, causal conclusions, fault or responsibility determinations, or evidence of operational safety. It can support bounded descriptive, qualitative, textual, and methodological studies when scope and limitations are explicit.

## Appendix A. Curation and Release Technical Summary

This appendix summarizes the implementation details necessary to interpret the release. The repository data contract and acquisition documentation provide the authoritative, version-sensitive specifications.

| Topic | Release behavior |
|---|---|
| Source identity | Ordered official exports; preserved source bytes and source SHA-256 identities. |
| Record identity | Trimmed ASRS accession number (ACN); the profile reserves the first occurrence in declared input/CSV order. |
| Duplicate policy | Later nonblank occurrences receive `DUPLICATE_ACN` and point to the first occurrence. |
| Row disposition | Source records and spacer rows receive reason-coded dispositions; blank rows without ACN receive `MISSING_ACN`. |
| Temporal admission | Exported incident month in the declared full-frame bounds; download-window boundaries do not add exclusions. |
| Structural admission | Report 1 narrative, synopsis, anomaly, and primary problem must remain usable after cleanup. |
| Optional fields | Contributing factors, result, Aircraft 1 flight phase, and Person 1 function do not narrow the fixed frame. |
| Narrative units | Report 1 is E001; a nonempty Report 2 is E002; units remain separate. |
| Canonical text | Edge trimming and `asrs-redaction-v1` replacement of standalone ZZZ, ZZZZ, and ZZZZZ forms with `[REDACTED]`. |
| Offset convention | Downstream text offsets use documented canonical evidence-unit character coordinates; source bytes and canonical coordinates are distinct bases. |
| Code cleanup | Discrete-code fields use separate edge/placeholder cleanup and `present`, `blank`, `redacted`, or `missing_column` statuses. |
| Release structure | Narrative records, analyst sidecar, provenance, curation audit, manifest, profile, release manifest, statistics, sources, and software metadata. |

The repository also provides a [data contract](https://github.com/curtisoden/asrs-curation/blob/6f1e8916228d93985d3295f5c53f8df31504bd6b/docs/data-contract.md), [acquisition documentation](https://github.com/curtisoden/asrs-curation/blob/6f1e8916228d93985d3295f5c53f8df31504bd6b/docs/acquisition.md), release descriptor, preparation and description notebooks, implementation source, and tests.

## Rights, Attribution, and Citation

The article and dataset attribute source records to NASA ASRS and use NASA ASRS/DBOL as the authoritative source. ASRS source exports are U.S. federal government publications and are public-domain source material under U.S. copyright law. The curated release, including authored curation selections, transformations, metadata, and documentation, is made available under Creative Commons Attribution 4.0 International (CC BY 4.0). Attribution should identify NASA ASRS for the source and Curtis M. Oden for the authored curation/release. Attribution and source provenance do not imply NASA endorsement or a separate grant of rights.

The software and authored documentation are maintained in an open-source GitHub repository and remain separate from the public-domain source exports. Authored software is made available under the MIT License.

The maintainer proposes the following update policy:

- Curtis M. Oden maintains the repository.
- Community members may open issues and submit proposed contributions for software, documentation, metadata, and reproducibility improvements.
- Contributions undergo maintainer review and repository validation.
- Changes to source membership, temporal or availability admission rules, canonicalization, or profile settings produce a new dataset identity and immutable release.
- Existing releases remain available. The maintainer should label a release superseded or deprecated only where an accurate successor exists.
- A changelog records source, schema, membership, canonicalization, packaging, and checksum changes.
- Documentation-only updates do not silently alter dataset artifacts or checksums.
- A dataset citation should identify the exact dataset version and, when relevant, the software version used.

Until a separate archive DOI is assigned, the following APA-style GitHub release citations are appropriate:

Oden, C. M. (2026a). *ASRS Curation* (Version 0.1.0) [Computer software]. GitHub. https://github.com/curtisoden/asrs-curation/releases/tag/v0.1.0

Oden, C. M. (2026b). *ASRS narratives curated from the December 8, 2026 official export snapshot* (Version asrs-narratives-2026-12-08-v1) [Data set]. GitHub. https://github.com/curtisoden/asrs-curation/releases/tag/data-2026-12-08-v1

## Data Availability and Versioning

The fixed release is available through GitHub release `data-2026-12-08-v1`. The repository descriptor records the archive URL and SHA-256 identity, source-file identities, corpus manifest, release manifest, profile identity, software version, and descriptive statistics. Users should verify the archive checksum before extraction and cite the exact dataset and software versions used.

Source membership, temporal or availability admission rules, canonicalization, or profile changes require a new dataset identity and immutable release. Documentation or application-software updates should remain distinguishable from changes to the dataset artifact. The maintainer and repository changelog provide the update and deprecation record.

## Code Availability

ASRS Curation 0.1.0 provides the acquisition and curation software associated with the resource (Oden, 2026a). Repository source, implementation documentation, notebooks, and tests support acquisition, curation, loading, and verification workflows.

## AI Assistance and Authorship Disclosure

Curtis M. Oden retains authorship and responsibility for source selection, curation decisions, accuracy, source attribution, and conclusions. OpenAI Codex assisted with drafting, organization, editing, source discovery, and preparation of supporting code and deterministic validation scripts. Documented computations against the locked artifact produced the reported dataset statistics. These tools did not replace author responsibility for scientific or editorial decisions.

## References

Bliss, J. P., Freeland, J. M., & Millard, J. C. (1999). Alarm related incidents in aviation: A survey of the Aviation Safety Reporting System database. *Proceedings of the Human Factors and Ergonomics Society Annual Meeting, 43*(1), 6–10. https://doi.org/10.1177/154193129904300102

Dou, Z., Keller, J., & Gao, Y. (2024). Navigating massive text reports: An automated approach to aviation safety reporting system safety event detection. *Transportation Research Record: Journal of the Transportation Research Board, 2678*(12), 1706–1719. https://doi.org/10.1177/03611981241252796

Fercho, K. A., Beringer, D. B., & Donovan, C. (2024). Factors that affect pilot response times to alerts: Findings from a literature review and Aviation Safety Reporting System (ASRS) reports. *Proceedings of the Human Factors and Ergonomics Society Annual Meeting, 68*(1), 50–55. https://doi.org/10.1177/10711813241260286

Kierszbaum, S., & Lapasset, L. (2020). Applying distilled BERT for question answering on ASRS reports. In *2020 New Trends in Civil Aviation (NTCA)*. https://doi.org/10.23919/ntca50409.2020.9291241

Mosier, K. L., Fischer, U., Cunningham, K., Munc, A., Reich, K., Tomko, L., & Orasanu, J. (2012). Aviation decision making issues and outcomes: Evidence from ASRS and NTSB reports. *Proceedings of the Human Factors and Ergonomics Society Annual Meeting, 56*(1), 1794–1798. https://doi.org/10.1177/1071181312561361

National Aeronautics and Space Administration. (n.d.-a). *About ASRS data*. https://asrs.arc.nasa.gov/search/dbol/aboutdata.html

National Aeronautics and Space Administration. (n.d.-b). *ASRS database online*. https://asrs.arc.nasa.gov/search/database.html

National Aeronautics and Space Administration. (n.d.-c). *Report processing*. https://asrs.arc.nasa.gov/overview/report.html

National Aeronautics and Space Administration. (2024a). *ASRS abbreviations: Encode/decode* (May 2024). https://asrs.arc.nasa.gov/docs/dbol/ASRS_Abbreviations.pdf

National Aeronautics and Space Administration. (2024b). *ASRS coding form* (April 2024 revision). https://asrs.arc.nasa.gov/docs/dbol/ASRS_CodingTaxonomy.pdf

Paradis, C. V., Hong, C., Matthews, B., Davies, M. D., & Hooey, B. L. (2025). *Kaona: Deep searching and curating aviation safety reporting systems*. AIAA SCITECH 2025 Forum. https://doi.org/10.2514/6.2025-2152

Paradis, C. V., Kazman, R., Davies, M., & Hooey, B. (2021a). *Augmenting topic finding in the NASA Aviation Safety Reporting System using topic modeling*. AIAA SciTech 2021 Forum. https://doi.org/10.2514/6.2021-1981

Paradis, C. V., Kazman, R., Davies, M., & Hooey, B. (2021b). *A survey protocol to assess meaningfulness and usefulness of automated topic finding in the NASA Aviation Safety Reporting System*. AIAA AVIATION 2021 Forum. https://doi.org/10.2514/6.2021-2404

Paradis, C. V., Davies, M., & Hooey, B. (2023). *Assessing the use of UAS-related terms in ASRS using seed topic modeling*. AIAA SciTech 2023 Forum. https://doi.org/10.2514/6.2023-1127

Sarter, N. B., & Alexander, H. M. (2000). Error types and related error detection mechanisms in the aviation domain: An analysis of Aviation Safety Reporting System incident reports. *The International Journal of Aviation Psychology, 10*(2), 189–206. https://doi.org/10.1207/s15327108ijap1002_5

Switzer, J., Khan, L., & Muhaya, F. B. (2011). Subjectivity classification and analysis of the ASRS corpus. In *2011 IEEE International Conference on Information Reuse & Integration*. https://doi.org/10.1109/iri.2011.6009539

Tikayat Ray, A., Bhat, A. P., White, R. T., Nguyen, V. M., Pinon Fischer, O. J., & Mavris, D. N. (2023). Examining the potential of generative language models for aviation safety analysis: Case study and insights using the Aviation Safety Reporting System (ASRS). *Aerospace, 10*(9), 770. https://doi.org/10.3390/aerospace10090770

Tiller, L. N., & Bliss, J. P. (2017). Categorization of near-collision close calls reported to the Aviation Safety Reporting System. *Proceedings of the Human Factors and Ergonomics Society Annual Meeting, 61*(1), 1866–1870. https://doi.org/10.1177/1541931213601947

Vempati, L., Woods, S., & Solano, R. C. (2023). Qualitative analysis of general aviation pilots’ Aviation Safety Reporting System incident narratives using the Human Factors Analysis and Classification System. *The International Journal of Aerospace Psychology, 33*(3), 182–196. https://doi.org/10.1080/24721840.2023.2232387

Oden, C. M. (2026a). *ASRS Curation* (Version 0.1.0) [Computer software]. GitHub. https://github.com/curtisoden/asrs-curation/releases/tag/v0.1.0

Oden, C. M. (2026b). *ASRS narratives curated from the December 8, 2026 official export snapshot* (Version asrs-narratives-2026-12-08-v1) [Data set]. GitHub. https://github.com/curtisoden/asrs-curation/releases/tag/data-2026-12-08-v1
