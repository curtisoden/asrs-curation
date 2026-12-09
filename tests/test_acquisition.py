"""Authored transport fixtures; these tests make no live NASA requests."""
import io
import json
import urllib.error
import urllib.parse
import urllib.request

import pytest

from asrs_curation import AcquisitionError, download_asrs
from asrs_curation import acquisition as api


def page(body, action="QueryWizard_Filter.aspx"):
    return (f'<form action="{action}"><input type="hidden" name="__VIEWSTATE" value="fixture-state">'
            f'{body}</form>').encode()


def fixtures(*, count=1, confirmed=True, csv_body=None, criteria_body=None):
    initial = page('<table><tr><td><input type="image" name="date-control" src="images/plus_button.gif"></td>'
                   '<td>Date of Incident was between [date] and [date]</td></tr></table>')
    link = '<a href="#" onclick="openPopup(\'QueryWizard_DatePopup.aspx?statementId=2&amp;statementType=Filter\')">Click Here</a>'
    selected = page(link + link)
    selects = ''.join(f'<select name="DropDownList{i}"><option value="{v}">{v}</option></select>'
                      for i, v in enumerate(('2024', 'April', '2024', 'April'), start=1))
    dates = page(selects + '<input type="image" name="save-date" src="images/QueryWizardSaveButton.png">',
                 'QueryWizard_DatePopup.aspx?statementId=2&statementType=Filter')
    ready = page((link.replace('Click Here', 'April-2024' if confirmed else 'May-2024') * 2) +
                 '<input type="image" name="dynamic-run" src="images/QueryWizardRunSearchButton.png">')
    results = page(f'<input type="hidden" name="AcnCount" value="{count}">'
                   '<a href="QueryWizard_ExportExcel.aspx?ExportType=CSV">CSV</a>'
                   '<a href="javascript:__doPostBack(\'criteria-event\',\'\')">Text File</a>', 'QueryWizard_Results.aspx')
    csv_body = csv_body if csv_body is not None else b',Time,Report 1\r\nACN,Date,Narrative\r\nsample,202404,Authored example\r\n'
    criteria_body = criteria_body if criteria_body is not None else b'Date of Incident: April-2024 through April-2024\r\n'
    return [(initial, 'text/html', ''), (selected, 'text/html', ''),
            (dates, 'text/html', ''), (dates, 'text/html', ''),
            (ready, 'text/html', ''), (results, 'text/html', ''),
            (csv_body, 'text/csv; charset=utf-8', 'attachment; filename=ASRS_DBOnline.csv'),
            (criteria_body, 'text/csv; charset=utf-8', 'attachment; filename=ASRS_DBOnlineCriteria.txt')]


class Response(io.BytesIO):
    def __init__(self, raw, url, content_type, disposition):
        super().__init__(raw)
        self.url, self.status = url, 200
        self.headers = {'Content-Type': content_type, 'Content-Disposition': disposition}


class FakeOpener:
    def __init__(self, responses):
        self.responses, self.calls = responses, []

    def open(self, request, timeout):
        self.calls.append(request)
        raw, kind, disposition = self.responses[len(self.calls) - 1]
        return Response(raw, request.full_url, kind, disposition)


def install(monkeypatch, responses):
    opener = FakeOpener(responses)
    monkeypatch.setattr(urllib.request, 'build_opener', lambda *handlers: opener)
    return opener


def test_complete_download_and_no_session_state_persistence(tmp_path, monkeypatch):
    responses = fixtures()
    opener = install(monkeypatch, responses)
    output = tmp_path / 'download'
    manifest = download_asrs('2024-04', '2024-04', output)
    assert [r.get_method() for r in opener.calls] == ['GET', 'POST', 'GET', 'POST', 'GET', 'POST', 'GET', 'POST']
    payloads = [urllib.parse.parse_qs(r.data.decode()) for r in opener.calls if r.data is not None]
    assert payloads[0]['date-control.x'] == ['1']
    assert payloads[1]['DropDownList2'] == ['April']
    assert payloads[2]['dynamic-run.x'] == ['1']
    assert payloads[3]['__EVENTTARGET'] == ['criteria-event']
    assert all(p['__VIEWSTATE'] == ['fixture-state'] for p in payloads)
    assert manifest['source']['source_records'] == 1
    assert (output / 'windows/0001/source.csv').read_bytes() == responses[6][0]
    assert (output / 'windows/0001/criteria.txt').read_bytes() == responses[7][0]
    assert {p.name for p in output.iterdir()} == {'windows', 'manifest.json'}
    assert 'fixture-state' not in (output / 'manifest.json').read_text()
    assert manifest['session_state_persisted'] is False and manifest['browser_required'] is False
    assert all(r['status'] == 200 and r['request_started_utc'] <= r['response_finished_utc'] for r in json.loads((output / 'windows/0001/manifest.json').read_text())['request_operations'])


def test_export_limit_stops_before_export(tmp_path, monkeypatch):
    opener = install(monkeypatch, fixtures(count=5001))
    with pytest.raises(AcquisitionError, match='EXPORT_LIMIT_EXCEEDED'):
        download_asrs('2024-04', '2024-04', tmp_path / 'download')
    assert len(opener.calls) == 6 and not (tmp_path / 'download').exists()


@pytest.mark.parametrize('changes,reason', [
    ({'confirmed': False}, 'QUERY_BOUNDS_NOT_CONFIRMED'),
    ({'count': 2}, 'EXPORT_COUNT_MISMATCH'),
    ({'csv_body': b'not an official export'}, 'INVALID_OFFICIAL_CSV'),
    ({'criteria_body': b'Wrong query'}, 'QUERY_CRITERIA_NOT_CONFIRMED'),
])
def test_invalid_source_contract_does_not_publish_output(tmp_path, monkeypatch, changes, reason):
    install(monkeypatch, fixtures(**changes))
    with pytest.raises(AcquisitionError, match=reason):
        download_asrs('2024-04', '2024-04', tmp_path / 'download')
    assert not (tmp_path / 'download').exists()
    assert not list(tmp_path.glob('.asrs-acquisition-*'))


def test_existing_output_and_invalid_month_make_no_request(tmp_path, monkeypatch):
    opener = install(monkeypatch, [])
    with pytest.raises(AcquisitionError, match='OUTPUT_ALREADY_EXISTS'):
        download_asrs('2024-04', '2024-04', tmp_path)
    with pytest.raises(AcquisitionError, match='INVALID_MONTH_ARGUMENT'):
        download_asrs('2024-13', '2024-13', tmp_path / 'other')
    assert opener.calls == []


def test_http_denial_is_reason_coded(tmp_path, monkeypatch):
    def denied(*args, **kwargs):
        raise urllib.error.HTTPError(api.BASE_URL, 403, 'Forbidden', {}, None)
    opener = FakeOpener([])
    opener.open = denied
    monkeypatch.setattr(urllib.request, 'build_opener', lambda *handlers: opener)
    with pytest.raises(AcquisitionError, match='HTTP_403'):
        download_asrs('2024-04', '2024-04', tmp_path / 'download')
    assert not (tmp_path / 'download').exists()


def test_download_cli_calls_same_api(tmp_path, monkeypatch, capsys):
    from asrs_curation.__main__ import main
    install(monkeypatch, fixtures())
    assert main(['download', '--start', '2024-04', '--end', '2024-04', '--output', str(tmp_path / 'cli')]) == 0
    assert json.loads(capsys.readouterr().out)['source_records'] == 1


def test_unexpected_redirect_host_is_rejected():
    with pytest.raises(AcquisitionError, match='UNEXPECTED_SERVICE_URL'):
        api._url('https://example.org/export')
