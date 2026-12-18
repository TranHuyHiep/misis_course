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
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import re
import json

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

# 3. Местное время без пояса -> время с поясом (с учётом двойного часа)
def localize(moment, zone, previous, fold):
    if previous is not None and moment < previous:
        fold = 1  # время пошло назад — второй проход двойного часа
    return moment.replace(tzinfo=zone, fold=fold), moment, fold

records = []    # нормальные строки
bad_lines = []  # битые строки

for log_file in sorted(LOGS_DIR.glob("*.log")):
    logs = read_log(log_file).splitlines()
    
    zone = ZoneInfo(SERVER_TIMEZONES[log_file.stem])  # часовой пояс сервера
    previous = None  # предыдущая строка
    fold = 0         # 1 — второй проход двойного часа

    for line_no, line in enumerate(logs, start=1):
        line = line.strip()
        if not line: 
            continue   # пустая строка

        try:
            moment, level, message = parse_line(line)

            if moment.tzinfo is None:
                moment, previous, fold = localize(moment, zone, previous, fold)

            records.append((moment.astimezone(timezone.utc), log_file.stem, level, message))

        except ValueError as e:
            bad_lines.append({"file": log_file.name, "line_no": line_no, "reason": str(e)})
            continue

records.sort()

# 4. count levels        
levels = {level: 0 for level in LEVELS}
for _, _, level, _ in records:
    levels[level] += 1

# 5. count errors by hour in Moscow time
MOSCOW = ZoneInfo("Europe/Moscow")

errors_by_hour_msk = {f"{hour:02d}": 0 for hour in range(24)}
for moment, _, level, _ in records:
    if level == "ERROR":
        hour_moscow = moment.astimezone(MOSCOW).hour
        errors_by_hour_msk[f"{hour_moscow:02d}"] += 1

# 6. top 5 errors
error_counts = {}
for _, _, level, message in records:
    if level == "ERROR":
        pattern = re.sub(r"\d+", "<N>", message)  # заменяем числа на <N>
        error_counts[pattern] = error_counts.get(pattern, 0) + 1

ranked = sorted(error_counts.items(), key=lambda x: (-x[1], x[0]))
top_errors = [[pattern, count] for pattern, count in ranked[:5]]

# 7. longest gap between logs
longest_gap_seconds = -1
longest_gap = gap_start = gap_end = None

for i in range(len(records) - 1):
    before = records[i][0]
    after = records[i + 1][0]
    gap = int((after - before).total_seconds())
    if gap > longest_gap_seconds:
        longest_gap_seconds = gap
        gap_start = before
        gap_end = after

if(gap_start is not None):
    longest_gap = {
        "start": gap_start.astimezone(MOSCOW).isoformat(),
        "end": gap_end.astimezone(MOSCOW).isoformat(),
        "seconds": longest_gap_seconds
    }

# 8. write to json
report = {
    "levels": levels,
    "errors_by_hour_msk": errors_by_hour_msk,
    "top_errors": top_errors,
    "longest_gap": longest_gap,
    "bad_lines": bad_lines,
}

REPORT_JSON = BASE_DIR / "report.json"

REPORT_JSON.write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

#9. print report
#9.1. outage
if longest_gap is not None:
    minutes, seconds = divmod(longest_gap["seconds"], 60)
    outage = (f"с {longest_gap['start']} по {longest_gap['end']}\n"
              f"({minutes} мин {seconds} с) ни один сервер не писал в лог.")
else:
    outage = "не определён (в логах меньше двух строк)."

#9.2. peak hour
peak_hour = max(errors_by_hour_msk, key=errors_by_hour_msk.get)

#9.3. critical events
critical_text = "\n".join(
    f"  {moment.astimezone(MOSCOW):%d.%m %H:%M:%S}  {server:<9} {message}"
    for moment, server, level, message in records
    if level == "CRITICAL"
) or "  нет"

#9.4. top errors
errors_text = "\n".join(f"  {count:>3}  {pattern}" for pattern, count in top_errors)

#9.5. levels
levels_text = "\n".join(f"  {level:<9} {count}" for level, count in levels.items())

#9.6. bad lines
bad_text = "\n".join(f"  {b['file']}:{b['line_no']}  {b['reason']}" for b in bad_lines)

text = f"""ОТЧЁТ ПО ЛОГАМ (время московское)

Сбой, вероятно: {outage}
Больше всего ошибок в {peak_hour}:00 — {errors_by_hour_msk[peak_hour]}.

Критические события:
{critical_text}

Топ ошибок:
{errors_text}

Строк по уровням:
{levels_text}

Нераспознанных строк: {len(bad_lines)}
{bad_text}
"""

REPORT_TXT = BASE_DIR / "report.txt"
REPORT_TXT.write_text(text, encoding="utf-8")