"""Reproduce the recorded rubric arithmetic; judgments are visual and source-based."""
import json
from pathlib import Path

def evaluate():
    result = json.loads(Path(__file__).with_name('result.json').read_text())
    for side in ('exterior', 'interior'):
        items = result['criteria'][side]
        assert abs(sum(x['max_score'] for x in items) - 10) < 1e-9
        assert abs(sum(x['score'] for x in items) - result[side + '_score']) < 1e-9
    assert result['score'] == min(result['exterior_score'], result['interior_score'])
    assert result['passed_7'] == (result['score'] >= result['target_score'])
    return result

if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
