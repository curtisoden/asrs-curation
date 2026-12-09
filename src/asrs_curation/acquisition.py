"""Browser-free acquisition of unchanged official DBOL exports."""

from __future__ import annotations

import csv
import http.cookiejar
import io
import json
import math
import re
import shutil
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

from .core import CurationError, encoded, digest, resolve_columns

BASE_URL = "https://dbol1-prod.arc.nasa.gov/ASRSPublicQueryWizard/"
EXPORT_LIMIT = 5000
MAX_RESPONSE_BYTES = 20_000_000
MONTHS = ("", "January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")


class AcquisitionError(CurationError):
    """A reason-coded retrieval failure; no completed acquisition is promoted."""


class _Form(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.fields, self.inputs, self.links, self.selects, self.rows = {}, [], [], {}, []
        self.action, self._select, self._option, self._anchor, self._row = "", None, None, None, None
        try:
            self.feed(raw.decode("utf-8"))
        except UnicodeError:
            raise AcquisitionError("HTML_ENCODING_CHANGED") from None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.action = a.get("action", "")
        elif tag == "tr":
            self._row = {"text": "", "inputs": []}
        elif tag == "input" and a.get("name"):
            self.inputs.append(a)
            if self._row is not None:
                self._row["inputs"].append(a)
            kind = a.get("type", "text").lower()
            if kind not in ("submit", "button", "image", "reset") and (
                    kind not in ("radio", "checkbox") or "checked" in a):
                self.fields[a["name"]] = a.get("value", "")
        elif tag == "select":
            self._select = a.get("name")
            self.selects[self._select] = []
        elif tag == "option" and self._select is not None:
            self._option = {"value": a.get("value", ""), "selected": "selected" in a}
        elif tag == "a":
            self._anchor = {"href": a.get("href", ""), "onclick": a.get("onclick", ""), "text": ""}

    def handle_data(self, data):
        if self._anchor is not None:
            self._anchor["text"] += data
        if self._row is not None:
            self._row["text"] += data + " "

    def handle_endtag(self, tag):
        if tag == "option" and self._option is not None:
            self.selects[self._select].append(self._option)
            self._option = None
        elif tag == "select" and self._select is not None:
            options = self.selects[self._select]
            chosen = next((o for o in options if o["selected"]), options[0] if options else {"value": ""})
            self.fields[self._select] = chosen["value"]
            self._select = None
        elif tag == "a" and self._anchor is not None:
            self._anchor["text"] = self._anchor["text"].strip()
            self.links.append(self._anchor)
            self._anchor = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None


def _url(value):
    url = urllib.parse.urljoin(BASE_URL, value)
    parsed = urllib.parse.urlsplit(url)
    if (parsed.scheme != "https" or parsed.netloc != urllib.parse.urlsplit(BASE_URL).netloc
            or not parsed.path.startswith("/ASRSPublicQueryWizard/")):
        raise AcquisitionError("UNEXPECTED_SERVICE_URL")
    return url


class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, _url(newurl))


class _Session:
    def __init__(self, timeout):
        self.timeout, self.receipts = timeout, []
        self.opener = urllib.request.build_opener(
            _Redirect(), urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def request(self, route, fields=None):
        url = _url(route)
        data = urllib.parse.urlencode(fields).encode() if fields is not None else None
        request = urllib.request.Request(url, data=data, headers={
            "User-Agent": "ASRS-Curation/0.1 research-acquisition",
            **({"Content-Type": "application/x-www-form-urlencoded"} if data is not None else {})})
        started = datetime.now(timezone.utc).isoformat()
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                _url(response.url)
                if response.status != 200:
                    raise AcquisitionError("UNEXPECTED_HTTP_STATUS")
                raw = response.read(MAX_RESPONSE_BYTES + 1)
                if len(raw) > MAX_RESPONSE_BYTES:
                    raise AcquisitionError("RESPONSE_SIZE_LIMIT")
                self.receipts.append({"method": request.get_method(), "url": url,
                    "final_url": response.url, "status": response.status,
                    "content_type": response.headers.get("Content-Type", ""),
                    "content_disposition": response.headers.get("Content-Disposition", ""),
                    "request_started_utc": started,
                    "response_finished_utc": datetime.now(timezone.utc).isoformat(),
                    "bytes": len(raw), "sha256": digest(raw)})
                return raw
        except urllib.error.HTTPError as error:
            raise AcquisitionError(f"HTTP_{error.code}") from None
        except (OSError, urllib.error.URLError):
            raise AcquisitionError("HTTP_TRANSPORT_FAILURE") from None


def _one(values, reason="SERVICE_FORM_CHANGED"):
    if len(values) != 1:
        raise AcquisitionError(reason)
    return values[0]


def _image(form, image_name):
    return _one([i["name"] for i in form.inputs
                 if i.get("src", "").split("/")[-1].lower() == image_name.lower()])


def _post(session, form, fields):
    if "__VIEWSTATE" not in form.fields:
        raise AcquisitionError("SERVICE_FORM_CHANGED")
    return session.request(form.action, {**form.fields, **fields})


def _parse_month(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}", value):
        raise AcquisitionError("INVALID_MONTH_ARGUMENT")
    year, number = value.split("-")
    if not 1 <= int(number) <= 12:
        raise AcquisitionError("INVALID_MONTH_ARGUMENT")
    return year, MONTHS[int(number)]


def _csv_metadata(raw, result_count):
    try:
        rows = list(csv.reader(io.StringIO(raw.decode("utf-8"), newline="")))
        columns = resolve_columns(rows[0], rows[1])
        acns = [row[columns["record_id"]].strip() for row in rows[2:]
                if row and any(cell.strip() for cell in row)]
    except (UnicodeError, csv.Error, IndexError, CurationError):
        raise AcquisitionError("INVALID_OFFICIAL_CSV") from None
    if not all(acns) or len(acns) != result_count:
        raise AcquisitionError("EXPORT_COUNT_MISMATCH")
    return {"source_records": len(acns), "unique_acns": len(set(acns)),
            "data_rows_including_spacers": len(rows) - 2,
            "blank_spacer_rows": len(rows) - 2 - len(acns), "columns": columns}


def _download_window(start_month, end_month, output_dir, *, timeout=30):
    """Acquire one leaf window; the public function manages automatic splits.

    Months are inclusive YYYY-MM strings. Returns the acquisition manifest;
    saves unchanged source.csv and criteria.txt plus manifest.json in a new
    directory. Windows over 5,000 results fail before export; choose smaller
    windows and preserve their declared order for subsequent curation.
    """
    sy, sm = _parse_month(start_month)
    ey, em = _parse_month(end_month)
    if start_month > end_month:
        raise AcquisitionError("REVERSED_MONTH_BOUNDS")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
        raise AcquisitionError("INVALID_TIMEOUT")
    output = Path(output_dir)
    if output.exists():
        raise AcquisitionError("OUTPUT_ALREADY_EXISTS")
    session = _Session(timeout)
    initial = _Form(session.request("QueryWizard_Filter.aspx"))
    date_row = _one([r for r in initial.rows if "date of incident" in " ".join(r["text"].lower().split())])
    criterion = _one([i["name"] for i in date_row["inputs"] if i.get("type") == "image"])
    selected = _Form(_post(session, initial, {criterion + ".x": "1", criterion + ".y": "1"}))
    popup = _one(list(set(re.findall(r"openPopup\([\"']([^\"']*QueryWizard_DatePopup\.aspx[^\"']*)", " ".join(a["onclick"] for a in selected.links)))))
    date_form = _Form(session.request(popup))
    fields = dict(zip(("DropDownList1", "DropDownList2", "DropDownList3", "DropDownList4"), (sy, sm, ey, em)))
    for name, value in fields.items():
        if value not in [o["value"] for o in date_form.selects.get(name, [])]:
            raise AcquisitionError("DATE_WINDOW_UNAVAILABLE")
    save = _image(date_form, "QueryWizardSaveButton.png")
    _post(session, date_form, {**fields, save + ".x": "1", save + ".y": "1"})
    ready = _Form(session.request("QueryWizard_Filter.aspx"))
    bounds = [a["text"] for a in ready.links if "QueryWizard_DatePopup.aspx" in a["onclick"]]
    if Counter(bounds) != Counter((f"{sm}-{sy}", f"{em}-{ey}")):
        raise AcquisitionError("QUERY_BOUNDS_NOT_CONFIRMED")
    run = _image(ready, "QueryWizardRunSearchButton.png")
    results = _Form(_post(session, ready, {run + ".x": "1", run + ".y": "1"}))
    count = results.fields.get("AcnCount", "")
    if not re.fullmatch(r"[0-9]+", count):
        raise AcquisitionError("QUERY_RESULT_COUNT_UNAVAILABLE")
    count = int(count)
    if count > EXPORT_LIMIT:
        error = AcquisitionError("EXPORT_LIMIT_EXCEEDED")
        error.reported_count, error.request_operations = count, session.receipts
        raise error
    csv_link = _one([a["href"] for a in results.links if "ExportType=CSV" in a["href"]])
    raw = session.request(csv_link)
    if "text/csv" not in session.receipts[-1]["content_type"].lower():
        raise AcquisitionError("CSV_RESPONSE_TYPE_CHANGED")
    csv_info = _csv_metadata(raw, count)
    event = _one(list(set(re.findall(r"__doPostBack\(['\"]([^'\"]+)['\"],['\"]['\"]\)", " ".join(
        a["href"] for a in results.links if "text file" in a["text"].lower())))))
    criteria = _post(session, results, {"__EVENTTARGET": event, "__EVENTARGUMENT": ""})
    if ".txt" not in session.receipts[-1]["content_disposition"].lower():
        raise AcquisitionError("CRITERIA_RESPONSE_TYPE_CHANGED")
    try:
        criteria_text = criteria.decode("utf-8")
    except UnicodeError:
        raise AcquisitionError("CRITERIA_ENCODING_CHANGED") from None
    if any(token not in criteria_text for token in (sy, sm, ey, em)) or "__VIEWSTATE" in criteria_text:
        raise AcquisitionError("QUERY_CRITERIA_NOT_CONFIRMED")
    manifest = {"schema": "asrs-acquisition-v1", "software_version": "0.1.0",
        "acquisition_module_sha256": digest(Path(__file__).read_bytes()),
        "query": {"basis": "Date of Incident", "start_month": start_month,
                  "end_month": end_month, "reported_records": count},
        "source": {"file": "source.csv", "bytes": len(raw), "sha256": digest(raw), **csv_info},
        "criteria": {"file": "criteria.txt", "bytes": len(criteria), "sha256": digest(criteria)},
        "request_operations": session.receipts,
        "session_state_persisted": False, "browser_required": False}
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".asrs-acquisition-", dir=output.parent))
    try:
        (stage / "source.csv").write_bytes(raw)
        (stage / "criteria.txt").write_bytes(criteria)
        (stage / "manifest.json").write_bytes(encoded(manifest))
        if output.exists():
            raise AcquisitionError("OUTPUT_ALREADY_EXISTS")
        stage.rename(output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return manifest


def download_asrs(start_month, end_month, output_dir, *, timeout=30):
    """Acquire an inclusive YYYY-MM range, splitting oversized ranges automatically.

    Returns a collection manifest with ordered `sources` suitable for a curation
    profile. Original CSV/criteria and per-window manifests are preserved under
    windows/0001, windows/0002, etc. Existing outputs are never replaced.
    """
    _parse_month(start_month)
    _parse_month(end_month)
    if start_month > end_month:
        raise AcquisitionError("REVERSED_MONTH_BOUNDS")
    output = Path(output_dir)
    if output.exists():
        raise AcquisitionError("OUTPUT_ALREADY_EXISTS")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".asrs-collection-", dir=output.parent))
    windows, sources, splits = [], [], []
    def ordinal(value):
        year, month = map(int, value.split("-"))
        return year * 12 + month - 1
    def month_name(value):
        year, month = divmod(value, 12)
        return f"{year:04d}-{month+1:02d}"
    def acquire(first, last):
        relative = Path("windows") / f"{len(windows)+1:04d}"
        begin, end = month_name(first), month_name(last)
        try:
            manifest = _download_window(begin, end, stage / relative, timeout=timeout)
        except AcquisitionError as error:
            if str(error) != "EXPORT_LIMIT_EXCEEDED":
                raise
            if first == last:
                raise AcquisitionError("SINGLE_MONTH_EXPORT_LIMIT_EXCEEDED") from None
            splits.append({"start_month": begin, "end_month": end,
                           "reported_records": error.reported_count,
                           "request_operations": error.request_operations})
            midpoint = (first + last) // 2
            acquire(first, midpoint)
            acquire(midpoint + 1, last)
            return
        source = manifest["source"]
        sources.append({"path": (relative / "source.csv").as_posix(),
                        "sha256": source["sha256"], "bytes": source["bytes"],
                        "source_records": source["source_records"]})
        windows.append({"directory": relative.as_posix(), "query": manifest["query"],
                        "manifest_sha256": digest((stage / relative / "manifest.json").read_bytes())})
    try:
        acquire(ordinal(start_month), ordinal(end_month))
        result = {"schema": "asrs-acquisition-collection-v1", "software_version": "0.1.0",
                  "query": {"basis": "Date of Incident", "start_month": start_month, "end_month": end_month},
                  "sources": sources, "windows": windows, "split_queries": splits,
                  "source": {"source_records": sum(s["source_records"] for s in sources)},
                  "session_state_persisted": False, "browser_required": False}
        (stage / "manifest.json").write_bytes(encoded(result))
        if output.exists():
            raise AcquisitionError("OUTPUT_ALREADY_EXISTS")
        stage.rename(output)
        return result
    finally:
        if stage.exists():
            shutil.rmtree(stage)
