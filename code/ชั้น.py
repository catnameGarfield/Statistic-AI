from pathlib import Path
import re
from collections import Counter

file = Path(r"C:\Users\Boomp\OneDrive\เอกสาร\การศึกษา\สถิติ\ชั้น.txt")
text = file.read_text(encoding="utf-8")

grade_counts = Counter()
unknown = 0
total = 0

for line in text.splitlines():
    line = line.strip()
    if not line:
        continue

    # หาเลขชั้นตัวแรก เช่น ม.1/5, 6/4, M4/5
    match = re.search(r"(?<![0-9])(?:ม\.?|m\.?)?\s*([1-9][0-9]*)", line, re.IGNORECASE)

    if match:
        grade_counts[int(match.group(1))] += 1
        total += 1
    else:
        unknown += 1
        total += 1

for grade in sorted(grade_counts):
    print(f"ม.{grade}: {grade_counts[grade]} คน")

if unknown:
    print(f"อื่นๆ: {unknown} คน")

print(f"รวมทั้งหมด: {total} คน")