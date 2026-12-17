# === ВАРИАНТ ===
# ДЗ3 · вариант для: TranHuyHiep
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "cache": "Asia/Yekaterinburg",
    "orders": "Europe/Athens",
    "payments": "UTC",
    "storage": "Europe/Warsaw",
}
# === КОНЕЦ ВАРИАНТА ===

from pathlib import Path
from datetime import datetime

LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

# 1.read file
BASE_DIR = Path(__file__).resolve().parent  # папка hw3
LOGS_DIR = BASE_DIR / "logs"

def read_log(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return path.read_text(encoding="cp1251")

# 2. Process log entries: time, level, message
def parse_line(line):
    parts = line.split(" | ", 2)
    if len(parts) != 3:
        raise ValueError(f"ожидалось 3 части, а получено {len(parts)}")

    time_text, level, message = parts
    moment = datetime.fromisoformat(time_text)
    if level not in LEVELS:
        raise ValueError(f"неизвестный уровень {level!r}")

    return moment, level, message

records = []    # нормальные строки
bad_lines = []  # битые строки

for log_file in sorted(LOGS_DIR.glob("*.log")):
    logs = read_log(log_file).splitlines()

    for line_no, line in enumerate(logs, start=1):
        line = line.strip()
        if not line: 
            continue   # пустая строка

        try:
            moment, level, message = parse_line(line)
            records.append((log_file.stem, moment, level, message))
        except ValueError as e:
            bad_lines.append({"file": log_file.name, "line_no": line_no, "reason": str(e)})

print(len(records), len(bad_lines))