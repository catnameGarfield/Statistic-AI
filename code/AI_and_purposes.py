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
TIMESTAMP_COLUMN = "ประทับเวลา"
CUTOFF_TIMESTAMP = "1/12/2026, 17:42:56"
PURPOSE_COLUMNS = (
    "คุณใช้ AI กับเรื่องอะไรบ้าง? (เลือกได้หลายข้อ)",
    "คุณใช้ AI ช่วยในเรื่องใดบ้างในการเรียน? (เลือกได้หลายข้อ)",
)
AI_ORDER = ("ChatGPT", "Gemini", "Claude", "Grok", "Deepseek")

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


def fetch_responses():
    with urlopen(SHEET_CSV_URL, timeout=30) as response:
        content = response.read().decode("utf-8-sig")

    reader = csv.DictReader(io.StringIO(content))
    required_columns = (TIMESTAMP_COLUMN, AI_COLUMN) + PURPOSE_COLUMNS
    missing_columns = set(required_columns) - set(reader.fieldnames or ())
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
            return responses[: index + 1]

    raise ValueError(f"ไม่พบคำตอบ ณ เวลา {CUTOFF_TIMESTAMP} ในชีต")


def normalize_ai(value):
    name = value.strip()
    compact_name = re.sub(r"[\s_-]+", "", name.casefold())
    return AI_ALIASES.get(compact_name, name)


def split_choices(value):
    return [choice.strip() for choice in value.split(",") if choice.strip()]


def print_purpose_counts(title, counts, respondent_count):
    print(f"  {title}")
    if not counts:
        print("    ไม่มีคำตอบ")
        return

    for purpose, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        percentage = count / respondent_count * 100 if respondent_count else 0
        print(f"    {purpose}: {count} คน ({percentage:.2f}%)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    responses = fetch_responses()
    respondents_by_ai = Counter()
    purposes_by_ai = {
        column: defaultdict(Counter) for column in PURPOSE_COLUMNS
    }
    missing_ai_count = 0

    for row in responses:
        ai_value = row[AI_COLUMN].strip()
        if not ai_value:
            missing_ai_count += 1
            continue

        ai = normalize_ai(ai_value)
        respondents_by_ai[ai] += 1
        for column in PURPOSE_COLUMNS:
            purposes_by_ai[column][ai].update(split_choices(row[column] or ""))

    total_with_ai = sum(respondents_by_ai.values())
    observed_other_ais = sorted(
        ai for ai in respondents_by_ai if ai not in AI_ORDER
    )

    print("=== วัตถุประสงค์การใช้ AI แยกตาม AI ที่ใช้บ่อยที่สุด ===")
    print(f"จำนวนคำตอบทั้งหมด: {len(responses)} ราย")
    print(f"จำนวนคำตอบที่ระบุ AI: {total_with_ai} ราย")
    if missing_ai_count:
        print(f"ไม่ระบุ AI: {missing_ai_count} ราย")

    ais_to_report = AI_ORDER + tuple(observed_other_ais)
    for ai in ais_to_report:
        respondent_count = respondents_by_ai[ai]
        if respondent_count == 0:
            continue

        share = respondent_count / total_with_ai * 100 if total_with_ai else 0
        print(f"\n{ai}: {respondent_count} คน ({share:.2f}% ของผู้ระบุ AI)")
        print_purpose_counts(
            PURPOSE_COLUMNS[0],
            purposes_by_ai[PURPOSE_COLUMNS[0]][ai],
            respondent_count,
        )
        print_purpose_counts(
            PURPOSE_COLUMNS[1],
            purposes_by_ai[PURPOSE_COLUMNS[1]][ai],
            respondent_count,
        )


if __name__ == "__main__":
    main()