from pathlib import Path
import re
from collections import Counter, defaultdict

file = Path(
    r"C:\Users\Boomp\OneDrive\เอกสาร\การศึกษา\สถิติ\ชั้นและai.txt"
)

grade_counts = Counter()
ai_counts = Counter()
grade_ai_counts = defaultdict(Counter)
group_ai_counts = defaultdict(Counter)
group_counts = Counter()

grades = [f"ม.{number}" for number in range(1, 7)]
unknown_grades = 0
unknown_ai = 0


def extract_grade(text):
    text = text.strip()

    # กรณีพิเศษ 7C หมายถึง ม.1
    if re.search(r"\b7C\b", text, re.IGNORECASE):
        return 1

    match = re.search(r"[1-6]", text)
    return int(match.group()) if match else None


def normalize_ai(text):
    text = text.strip().lower()

    if "google" in text or "gemini" in text:
        return "Gemini"
    if "chatgpt" in text or "chat gpt" in text:
        return "ChatGPT"
    if "deepseek" in text:
        return "Deepseek"
    if "claude" in text:
        return "Claude"
    if "grok" in text:
        return "Grok"
    if text:
        return text.title()

    return None


for line in file.read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue

    parts = line.split("\t", 1)
    grade_text = parts[0]
    ai_text = parts[1] if len(parts) == 2 else ""

    grade = extract_grade(grade_text)
    ai = normalize_ai(ai_text)

    if grade is None:
        unknown_grades += 1
        continue

    grade_name = f"ม.{grade}"

    grade_counts[grade_name] += 1
    ai_counts[ai] += 1 if ai else 0
    grade_ai_counts[grade_name][ai] += 1 if ai else 0

    if 1 <= grade <= 3:
        group = "ม.ต้น"
    else:
        group = "ม.ปลาย"

    group_counts[group] += 1
    group_counts["มัธยมทั้งหมด"] += 1
    group_ai_counts[group][ai] += 1 if ai else 0
    group_ai_counts["มัธยมทั้งหมด"][ai] += 1 if ai else 0

    if ai is None:
        unknown_ai += 1


print("=== จำนวนตามชั้น ===")
for grade in grades:
    print(f"{grade}: {grade_counts[grade]} คน")

print(f"\nม.ต้น: {group_counts['ม.ต้น']} คน")
print(f"ม.ปลาย: {group_counts['ม.ปลาย']} คน")
print(f"มัธยมทั้งหมด: {group_counts['มัธยมทั้งหมด']} คน")

print("\n=== จำนวน AI ทั้งหมด ===")
for ai, count in ai_counts.most_common():
    if ai:
        print(f"{ai}: {count} คน")

print("\n=== จำนวน AI แยกตามชั้น ===")
for grade in grades:
    print(f"\n{grade}:")
    for ai, count in grade_ai_counts[grade].most_common():
        if ai:
            print(f"  {ai}: {count} คน")

print("\n=== จำนวน AI แยกตามกลุ่มชั้น ===")
for group in ("ม.ต้น", "ม.ปลาย", "มัธยมทั้งหมด"):
    print(f"\n{group}:")
    for ai, count in group_ai_counts[group].most_common():
        if ai:
            print(f"  {ai}: {count} คน")

if unknown_grades:
    print(f"\nบรรทัดที่ไม่พบชั้น: {unknown_grades}")

if unknown_ai:
    print(f"บรรทัดที่ไม่พบชื่อ AI: {unknown_ai}")