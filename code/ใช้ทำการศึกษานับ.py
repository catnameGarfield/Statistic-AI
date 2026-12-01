from pathlib import Path
from collections import Counter

file_path = Path(
    r"C:\Users\Boomp\OneDrive\เอกสาร\การศึกษา\สถิติ\ใช้ทำในการศึกษา.txt"
)

categories = [
    "ค้นหาความรู้",
    "อธิบายเนื้อหาที่ไม่เข้าใจ",
    "ทำการบ้าน",
    "สรุปบทเรียน",
    "แปลภาษา",
    "คิดไอเดีย/รวมความคิด",
    "ตรวจสอบคำตอบ",
    "เขียนเรียงความ",
]

counts = Counter()
total_people = 0
other_counts = Counter()

with file_path.open("r", encoding="utf-8") as file:
    for line in file:
        answer = line.strip()

        if not answer:
            continue

        total_people += 1

        for choice in answer.split(","):
            choice = choice.strip()

            if choice in categories:
                counts[choice] += 1
            elif choice:
                other_counts[choice] += 1

print("=== ผลการนับการใช้ AI ในการศึกษา ===")
print(f"จำนวนผู้ตอบทั้งหมด: {total_people} คน\n")

for category in categories:
    count = counts[category]
    percentage = count / total_people * 100 if total_people else 0
    print(f"{category}: {count} คน ({percentage:.2f}%)")

other_count = sum(other_counts.values())
other_percentage = other_count / total_people * 100 if total_people else 0
print(f"อื่นๆ: {other_count} คน ({other_percentage:.2f}%)")

if other_counts:
    print("\nรายละเอียดอื่นๆ:")
    for choice, count in sorted(other_counts.items()):
        percentage = count / total_people * 100 if total_people else 0
        print(f"- {choice}: {count} คน ({percentage:.2f}%)")