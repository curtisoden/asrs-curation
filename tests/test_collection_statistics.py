import json
from pathlib import Path

from asrs_curation import acquisition, describe_corpus
from asrs_curation.core import encoded, digest
from test_curation import prepare, row


def test_oversized_ranges_split_recursively_in_chronological_order(tmp_path, monkeypatch):
    attempts=[]
    def leaf(first,last,output,**kwargs):
        attempts.append((first,last))
        if int(last[-2:])-int(first[-2:])>=3:
            error=acquisition.AcquisitionError('EXPORT_LIMIT_EXCEEDED')
            error.reported_count=6000; error.request_operations=[]
            raise error
        output=Path(output); output.mkdir(parents=True)
        manifest={'query':{'start_month':first,'end_month':last},
                  'source':{'sha256':digest(b'fixture'),'bytes':7,'source_records':1}}
        (output/'source.csv').write_bytes(b'fixture')
        (output/'manifest.json').write_bytes(encoded(manifest))
        return manifest
    monkeypatch.setattr(acquisition,'_download_window',leaf)
    result=acquisition.download_asrs('2024-01','2024-12',tmp_path/'collection')
    assert [(w['query']['start_month'],w['query']['end_month']) for w in result['windows']]==[
        ('2024-01','2024-03'),('2024-04','2024-06'),('2024-07','2024-09'),('2024-10','2024-12')]
    assert len(attempts)==7 and len(result['split_queries'])==3
    assert [s['path'] for s in result['sources']]==[f'windows/{i:04d}/source.csv' for i in range(1,5)]
    assert result['source']['source_records']==4


def test_statistics_use_verified_corpus_and_do_not_include_text(tmp_path):
    from asrs_curation import curate
    config=prepare(tmp_path,[row('one'),row('two',incident_month='202403')])
    profile=json.loads(config.read_text()); profile['status']='frozen'
    config.write_bytes(encoded(profile))
    output=tmp_path/'corpus'; result=curate(config,output)
    assert result['status']=='frozen'
    stats=describe_corpus(output)
    assert stats['flow']['included']==1 and stats['flow']['excluded']==1
    assert stats['included_incident_month_counts']=={'202404':1}
    assert stats['redaction']=={'replacement_tokens':1,'records_with_replacements':1}
    assert stats['narratives_per_record']=={'1':1}
    assert 'Aircraft at' not in json.dumps(stats)
