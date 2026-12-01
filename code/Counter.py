from pathlib import Path
import re

file = Path(r"C:\Users\Boomp\OneDrive\เอกสาร\การศึกษา\สถิติ\หลังจากใช้.txt")
text = file.read_text(encoding="utf-8")

counts = {str(number): 0 for number in range(1, 6)}

# นับเฉพาะบรรทัดที่มีเลข 1-5 เท่านั้น ไม่รวมคำถามหรือข้อความตัวเลือก
values = re.findall(r"(?m)^[1-5]\s*$", text)
for value in values:
    counts[value] += 1

for digit, count in counts.items():
    print(f"เลข {digit}: {count} จำนวน")

print(f"รวมทั้งหมด: {len(values)} จำนวน")