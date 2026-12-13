"""Calculate the two provisional totals from the saved solo review findings."""
from decimal import Decimal
from pathlib import Path
from hashlib import sha256
import json
here=Path(__file__).resolve().parent
root=here.parents[3]
asset=root/'modular/buildings/tarkington_hall.blend'
read=lambda name:json.loads((here/name).read_text())
def evaluate():
    probe=read('probe.json')
    paths=read('paths.json')
    digest=sha256(asset.read_bytes()).hexdigest()
    assert digest==probe['sha256']==paths['sha256']
    assert not any(probe[k] for k in ('invalid','unpacked','libraries'))
    assert probe['collection']=='Asset_tarkington_hall' and probe['bounds'][0][2]==0
    assert paths['blocked']==0 and paths['checks']==9*len(paths['paths'])
    assert len(probe['views'])==len(probe['renders'])==48
    for row in probe['renders']:
        assert sha256((here/row['file']).read_bytes()).hexdigest()==row['sha256']
    result=dict(building_id=asset.stem,revision=here.name,asset_sha256=digest,
                reviewer='Solo builder review',accepted=False,independent=False,
                evidence=['README.md','probe.json','paths.json'])
    for category,criteria in read('criteria.json').items():
        total=Decimal('0')
        assert sum(Decimal(str(row['maximum'])) for row in criteria)==10
        for row in criteria:
            assert row['source'] and row['views'] and row['finding']
            assert all(0<=v<len(probe['views']) for v in row['views'])
            maximum=Decimal(str(row['maximum']))
            deduction=Decimal(str(row['deduction']))
            assert 0<=deduction<=maximum
            total+=maximum-deduction
            row['awarded']=float(maximum-deduction)
        result[category]=dict(score=float(total),max_score=10,criteria=criteria)
    return result
if __name__=='__main__':
    assessment=evaluate()
    (here/'solo.json').write_text(json.dumps(assessment,indent=2)+'\n')
    for key in ('exterior','interior'):
        print(key,assessment[key]['score'])
