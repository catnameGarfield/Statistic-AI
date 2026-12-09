import csv
import io
import re
import sys
from collections import Counter, defaultdict
from urllib.request import urlopen


SHEET_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/"
    "1bkQpCXiT5XGpCRjMqwGA8B75dXKCTOv8D3xlrSCrVOM/"
    "export?format=csv&gid=1762189684"
)

AI_COLUMN = "AI ที่คุณใช้บ่อยที่สุดคือตัวใหน?"
SUBJECT_QUESTION = "วิชาใดที่คุณใช้ AI ช่วยมากที่สุด"
TIMESTAMP_COLUMN = "ประทับเวลา"
CUTOFF_TIMESTAMP = "1/12/2026, 17:42:56"
AI_ORDER = ("ChatGPT", "Gemini", "Claude", "Grok", "Deepseek")
SUBJECT_ORDER = (
    "ภาษาไทย",
    "คณิตศาสตร์",
    "วิทยาศาสตร์",
    "สังคม",
    "สุขศึกษาและพลศึกษา",
    "ศิลปะ",
    "การงานอาชีพ",
    "ภาษาต่างประเทศ",
)

AI_ALIASES = {
    "chatgpt": "ChatGPT",
    "gemini": "Gemini",
    "google": "Gemini",
    "googleai": "Gemini",
    "googlegemini": "Gemini",
    "claude": "Claude",
    "grok": "Grok",
    "deepseek": "Deepseek",
}

SUBJECT_ALIASES = (
    (
        "การงานอาชีพ",
        ("การงานอาชีพ", "การงาน", "เทคโนโลยี", "เศรษฐศาสตร์", "กฎหมาย", "กฏหมาย"),
    ),
    (
        "วิทยาศาสตร์",
        ("วิทยาศาสตร์", "ฟิสิกส์", "เคมี", "ชีววิทยา", "ชีวะ", "ดาราศาสตร์"),
    ),
    ("สังคม", ("สังคม", "ศาสนา", "ประวัติศาสตร์", "ภูมิศาสตร์")),
    ("สุขศึกษาและพลศึกษา", ("สุขศึกษา", "พลศึกษา", "พละ")),
    ("ภาษาต่างประเทศ", ("ภาษาต่างประเทศ", "ภาษาอังกฤษ", "ภาษาจีน", "ภาษาญี่ปุ่น")),
    ("คณิตศาสตร์", ("คณิตศาสตร์",)),
    ("ภาษาไทย", ("ภาษาไทย",)),
    ("ศิลปะ", ("ศิลปะ", "ทัศนศิลป์", "ทัศนะศิลป์", "ดนตรี", "นาฏศิลป์")),
)


def fetch_responses():
    with urlopen(SHEET_CSV_URL, timeout=30) as response:
        content = response.read().decode("utf-8-sig")

    reader = csv.DictReader(io.StringIO(content))
    fieldnames = reader.fieldnames or ()
    subject_column = next(
        (
            name
            for name in fieldnames
            if name and name.strip().startswith(SUBJECT_QUESTION)
        ),
        None,
    )
    required_columns = (TIMESTAMP_COLUMN, AI_COLUMN)
    missing_columns = set(required_columns) - set(fieldnames)
    if subject_column is None:
        missing_columns.add(SUBJECT_QUESTION)
    if missing_columns:
        raise ValueError(
            "ไม่พบคอลัมน์ที่ต้องใช้ในชีต: " + ", ".join(sorted(missing_columns))
        )

    responses = [
        row
        for row in reader
        if any(value and value.strip() for value in row.values() if value)
    ]
    for index, row in enumerate(responses):
        if row[TIMESTAMP_COLUMN].strip() == CUTOFF_TIMESTAMP:
            return responses[: index + 1], subject_column

    raise ValueError(f"ไม่พบคำตอบ ณ เวลา {CUTOFF_TIMESTAMP} ในชีต")


def normalize_ai(value):
    name = value.strip()
    compact_name = re.sub(r"[\s_-]+", "", name.casefold())
    return AI_ALIASES.get(compact_name, name)


def normalize_subject(value):
    subject = value.strip()
    compact_subject = re.sub(r"[\s_-]+", "", subject.casefold())
    for category, aliases in SUBJECT_ALIASES:
        if any(alias.casefold() in compact_subject for alias in aliases):
            return category
    return subject


def print_subject_counts(counts, respondent_count):
    if not counts:
        print("  ไม่มีคำตอบวิชา")
        return

    subjects_to_report = SUBJECT_ORDER + tuple(
        sorted(subject for subject in counts if subject not in SUBJECT_ORDER)
    )
    for subject in subjects_to_report:
        count = counts[subject]
        if not count:
            continue
        percentage = count / respondent_count * 100 if respondent_count else 0
        print(f"  {subject}: {count} คน ({percentage:.2f}%)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    responses, subject_column = fetch_responses()
    respondents_by_ai = Counter()
    subjects_by_ai = defaultdict(Counter)
    missing_ai_count = 0
    missing_subject_by_ai = Counter()

    for row in responses:
        ai_value = row[AI_COLUMN].strip()
        if not ai_value:
            missing_ai_count += 1
            continue

        ai = normalize_ai(ai_value)
        respondents_by_ai[ai] += 1

        subject_value = row[subject_column].strip()
        if not subject_value:
            missing_subject_by_ai[ai] += 1
            continue

        subjects_by_ai[ai][normalize_subject(subject_value)] += 1

    total_with_ai = sum(respondents_by_ai.values())
    observed_other_ais = sorted(ai for ai in respondents_by_ai if ai not in AI_ORDER)

    print("=== วิชาที่ใช้ AI ช่วยมากที่สุด แยกตาม AI ที่ใช้บ่อยที่สุด ===")
    print(f"จำนวนคำตอบทั้งหมด: {len(responses)} ราย")
    print(f"จำนวนคำตอบที่ระบุ AI: {total_with_ai} ราย")
    if missing_ai_count:
        print(f"ไม่ระบุ AI: {missing_ai_count} ราย")

    for ai in AI_ORDER + tuple(observed_other_ais):
        respondent_count = respondents_by_ai[ai]
        if not respondent_count:
            continue

        subject_counts = subjects_by_ai[ai]
        subject_respondent_count = sum(subject_counts.values())
        share = respondent_count / total_with_ai * 100 if total_with_ai else 0
        print(f"\n{ai}: {respondent_count} คน ({share:.2f}% ของผู้ระบุ AI)")
        print(f"ผู้ระบุวิชา: {subject_respondent_count} คน")
        print_subject_counts(subject_counts, subject_respondent_count)
        if missing_subject_by_ai[ai]:
            print(f"ไม่ระบุวิชา: {missing_subject_by_ai[ai]} คน")


if __name__ == "__main__":
    main()