from pathlib import Path
from collections import Counter

file = Path(
    r"C:\Users\Boomp\OneDrive\เอกสาร\การศึกษา\สถิติ\เวลา.txt"
)

choices = [
    line.strip()
    for line in file.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

counts = Counter(choices)
total = len(choices)

for choice in dict.fromkeys(choices):
    count = counts[choice]
    percentage = count / total * 100 if total else 0

    print(f"{choice}: {count} คน ({percentage:.2f}%)")

print(f"รวมทั้งหมด: {total} คน")