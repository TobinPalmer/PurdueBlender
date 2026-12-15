"""Print the current campus-recognition queue after regenerating README.md."""
import re
from pathlib import Path

# Main table ranks and standalone GIS IDs. This is an editorial order, not a survey.
# Earlier entries automatically reappear if their hash changes or a grade drops.
PRIORITY = (
    3, 13, 1, 18, 5, 16, 6, 135, 97, 68, 11, 26,
    # Campus destinations, large shared classrooms, arts, athletics and services.
    45, 151, 32, 40, 128, 12, 93, 114, 91, 29, 103, 43, 24, 23, 232,
    27, 41, 124, 179, 181, 19, 37, 36, 47, 34, 134, 80, 44, 42, 111,
    38, 115, 132, 82, 70, 65, 78, 154, 217, 811, 197, 22, 143, 170,
    157, 159, 173, 162, 52, 61, 66, 141, 100, 87, 58,
    # Research buildings and residential communities.
    172, 153, 156, 152, 180, 146, 138, 808, 142, 168, 120, 155,
    176, 178, 55, 46, 62, 75, 194, 76, 49, 51, 54, 57, 69, 74, 85,
    86, 90, 98, 99, 104, 107, 108, 112, 117, 118, 126, 182, 186,
    187, 195, 199, 200, 202, 204, 209, 210, 212, 213, 216, 220, 221,
    211, 60, 64, 137, 171, 177, 206,
    # Neighborhood properties and support facilities.
    147, 136, 230, 231, 228, 183, 189, 227, 219, 222, 225, 229,
    223, 224, 226, 63, 148, 167, 161, 184, 207, 810, 807,
)


def remaining(readme):
    rows = {}
    for line in readme.splitlines():
        fields = [x.strip() for x in line.strip('|').split('|')]
        if len(fields) not in (4, 5, 6) or not fields[0].isdigit():
            continue
        if '(modular/buildings/' not in fields[1]:
            continue
        key = int(fields[0])
        grade_cell = fields[4] if len(fields) == 6 or (len(fields) == 5 and fields[3].endswith("%")) else fields[3]
        grade = re.search(r'([\d.]+)(?:/10)? ext · ([\d.]+)(?:/10)? int', grade_cell)
        if grade or 'Incomplete' in grade_cell:
            if key in rows:
                raise ValueError(f'Duplicate building {key}')
            rows[key] = (fields[1].split('](')[0].lstrip('['),
                         tuple(map(float, grade.groups())) if grade else None)
    if len(rows) != 240 or len(set(PRIORITY)) != len(PRIORITY):
        raise ValueError(f'Check priority IDs and README format. Parsed {len(rows)} buildings')
    for key in dict.fromkeys((*PRIORITY, *sorted(rows))):
        name, scores = rows[key]
        if not scores or min(scores) < 9:
            yield key, name, scores


if __name__ == '__main__':
    table = (Path(__file__).resolve().parents[1] / 'README.md').read_text(encoding='utf-8')
    for index, (key, name, scores) in enumerate(remaining(table), 1):
        grade = ' / '.join(map(str, scores)) if scores else 'incomplete'
        print(f'{index:3}. {name}  [{key}]  {grade}')
