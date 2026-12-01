from pathlib import Path
from collections import Counter

file_path = Path(
    r"C:\Users\Boomp\OneDrive\เอกสาร\การศึกษา\สถิติ\วัตถุประสงค์.txt"
)

categories = [
    "การเรียน / การศึกษา / ทำการบ้าน",
    "การค้นหาข้อมูล / หาความรู้ทั่วไป",
    "การเขียนบทความ / สรุปเนื้อหา / แปลภาษา",
    "การทำงาน / งานเอกสาร",
    "การออกแบบ / สร้างรูปภาพ / ตกแต่งภาพ",
    "การคิดไอเดีย / ระดมความคิด / วางแผน",
    "การใช้ในชีวิตประจำวัน / แก้ปัญหาทั่วไป",
    "การวิเคราะห์ข้อมูล / ทำรายงาน / สร้างกราฟ",
    "ใช้ AI เพื่อพูดคุยหรือปรึกษาปัญหาส่วนตัว",
    "การเขียนโปรแกรม / พัฒนาเว็บไซต์",
    "ความบันเทิง / เล่นเกม / สร้างเรื่องราว",
    "การฝึกภาษา / ฝึกสนทนา",
    "การทำธุรกิจ / การตลาด / การขาย",
    "การสร้างและตัดต่อวิดีโอ",
    "การสร้างคอนเทนต์ลง Social Media",
]

purpose_counts = Counter()
responses = []

with file_path.open("r", encoding="utf-8") as file:
    for line in file:
        response = line.strip()

        if not response:
            continue

        responses.append(response)

        for purpose in response.split(","):
            purpose = purpose.strip()

            if purpose:
                purpose_counts[purpose] += 1

total_people = len(responses)
other_counts = Counter()

print("=== ผลการนับวัตถุประสงค์ ===")
print(f"จำนวนผู้ตอบทั้งหมด: {total_people} คน\n")

for category in categories:
    count = purpose_counts[category]
    percentage = count / total_people * 100 if total_people else 0

    print(f"{category}: {count} คน ({percentage:.2f}%)")

for purpose, count in purpose_counts.items():
    if purpose not in categories:
        other_counts[purpose] += count

other_count = sum(other_counts.values())
other_percentage = other_count / total_people * 100 if total_people else 0

print(f"อื่นๆ: {other_count} คน ({other_percentage:.2f}%)")

if other_counts:
    print("\nรายละเอียดหัวข้ออื่นๆ:")
    for purpose, count in sorted(other_counts.items()):
        percentage = count / total_people * 100 if total_people else 0
        print(f"- {purpose}: {count} คน ({percentage:.2f}%)")