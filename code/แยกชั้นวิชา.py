from pathlib import Path
import re
from collections import Counter

file_path = Path(
    r"C:\Users\Boomp\OneDrive\เอกสาร\การศึกษา\สถิติ\ชั้นและวิชา.txt"
)

group_counts = {
    "ม.ต้น": Counter(),
    "ม.ปลาย": Counter(),
}

subject_counts = Counter()
group_totals = {"ม.ต้น": 0, "ม.ปลาย": 0}
subject_order = []
unknown_lines = 0


def extract_grade(text):
    if re.search(r"\b7C\b", text, re.IGNORECASE):
        return 1

    match = re.search(r"\b([1-6])\b", text)

    if match:
        return int(match.group(1))

    match = re.search(r"ม\.?\s*(\d)", text, re.IGNORECASE)
    if match:
        grade = int(match.group(1))
        if 1 <= grade <= 6:
            return grade

    match = re.search(r"(?<![0-9])([1-6])(?![0-9])", text)
    if match:
        return int(match.group(1))

    return None


with file_path.open("r", encoding="utf-8") as file:
    for line in file:
        line = line.strip()

        if not line:
            continue

        parts = line.split("\t", 1)

        if len(parts) != 2:
            unknown_lines += 1
            continue

        grade_text = parts[0].strip()
        subject = parts[1].strip()

        grade = extract_grade(grade_text)

        if grade is None or not subject:
            unknown_lines += 1
            continue

        if subject not in subject_order:
            subject_order.append(subject)

        subject_counts[subject] += 1

        group = "ม.ต้น" if 1 <= grade <= 3 else "ม.ปลาย"
        group_counts[group][subject] += 1
        group_totals[group] += 1


print("=== จำนวนผู้ตอบทั้งหมดแยกตามวิชา ===")
for subject in subject_order:
    count = subject_counts[subject]
    percentage = count / sum(subject_counts.values()) * 100
    print(f"{subject}: {count} คน ({percentage:.2f}%)")

for group in ("ม.ต้น", "ม.ปลาย"):
    print(f"\n=== {group}: {group_totals[group]} คน ===")

    for subject in subject_order:
        count = group_counts[group][subject]

        if count:
            percentage = (
                count / group_totals[group] * 100
                if group_totals[group]
                else 0
            )
            print(f"{subject}: {count} คน ({percentage:.2f}%)")

if unknown_lines:
    print(f"\nบรรทัดที่อ่านไม่ได้: {unknown_lines}")