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
MOSCOW = ZoneInfo("Europe/Moscow")
BASE_DIR = Path(__file__).resolve().parent  # hw3 folder
LOGS_DIR = BASE_DIR / "logs"

def read_log(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return path.read_text(encoding="cp1251")

# parse line into: time, level, message
def parse_line(line):
    parts = line.split(" | ", 2)

    if len(parts) != 3:
        raise ValueError(f"ожидалось 3 части, а получено {len(parts)}")

    time_text, level, message = parts
    moment = datetime.fromisoformat(time_text)
    if level not in LEVELS:
        raise ValueError(f"неизвестный уровень {level!r}")

    return moment, level, message

# 1. Load logs
def load_logs():
    records = []
    bad_lines = []

    for log_file in sorted(LOGS_DIR.glob("*.log")):
        logs = read_log(log_file).splitlines()
        zone = ZoneInfo(SERVER_TIMEZONES[log_file.stem])  # server's time zone
        previous = None  # previous local time
        fold = 0         # 1 = second pass of the repeated hour
        line_no = 0

        for line in logs:
            line_no += 1
            line = line.strip()
            if not line: 
                continue   # empty line

            try:
                moment, level, message = parse_line(line)

                if moment.tzinfo is None:
                    if previous is not None and moment < previous:
                        fold = 1  # time went backwards: second pass of the repeated hour
                    previous = moment
                    moment = moment.replace(tzinfo=zone, fold=fold)

                records.append((moment.astimezone(timezone.utc), log_file.stem, level, message))

            except ValueError as e:
                bad_lines.append({"file": log_file.name, "line_no": line_no, "reason": str(e)})
                continue
    records.sort()
    return records, bad_lines

# 2. analyse logs
def analyse_logs(records, bad_lines):
    # count levels
    levels = {level: 0 for level in LEVELS}
    for _, _, level, _ in records:
        levels[level] += 1

    # errors by hour (Moscow time)
    errors_by_hour_msk = {f"{hour:02d}": 0 for hour in range(24)}
    for moment, _, level, _ in records:
        if level == "ERROR":
            hour_moscow = moment.astimezone(MOSCOW).hour
            errors_by_hour_msk[f"{hour_moscow:02d}"] += 1

    # top 5 errors
    error_counts = {}
    for _, _, level, message in records:
        if level == "ERROR":
            pattern = re.sub(r"\d+", "<N>", message)  # replace numbers with <N>
            error_counts[pattern] = error_counts.get(pattern, 0) + 1

    ranked = sorted(error_counts.items(), key=lambda x: (-x[1], x[0]))
    top_errors = [[pattern, count] for pattern, count in ranked[:5]]

    # longest gap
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

    return {
        "levels": levels,
        "errors_by_hour_msk": errors_by_hour_msk,
        "top_errors": top_errors,
        "longest_gap": longest_gap,
        "bad_lines": bad_lines,
    }

def format_section(title, rows):
    return "\n  ".join([title] + rows)

# 3. write report
def write_report(report, records):
    report_json = BASE_DIR / "report.json"
    report_json.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    levels = report["levels"]
    errors_by_hour_msk = report["errors_by_hour_msk"]
    top_errors = report["top_errors"]
    longest_gap = report["longest_gap"]
    bad_lines = report["bad_lines"]

    # outage
    if longest_gap is not None:
        start = datetime.fromisoformat(longest_gap["start"])
        end = datetime.fromisoformat(longest_gap["end"])
        minutes, seconds = divmod(longest_gap["seconds"], 60)
        outage = (f"с {start:%d.%m %H:%M:%S} по {end:%d.%m %H:%M:%S}\n"
                  f"({minutes} мин {seconds} с) ни один сервер не писал в лог.")
    else:
        outage = "не определён (в логах меньше двух строк)."

    # log period
    if records:
        first = records[0][0].astimezone(MOSCOW)
        last = records[-1][0].astimezone(MOSCOW)
        period = f"с {first:%d.%m %H:%M} по {last:%d.%m %H:%M}"
    else:
        period = "нет данных"

    # peak hour
    peak_hour = max(errors_by_hour_msk, key=errors_by_hour_msk.get)

    # critical events
    critical = []
    for moment, server, level, message in records:
        if level == "CRITICAL":
            time = moment.astimezone(MOSCOW).strftime("%d.%m %H:%M:%S")
            critical.append(f"{time}  {server:<9} {message}")

    # rows for the other sections
    error_rows = [f"{count:>3}  {pattern}" for pattern, count in top_errors]
    level_rows = [f"{level:<9} {count}" for level, count in levels.items()]
    bad_rows = [f"{b['file']}:{b['line_no']}  {b['reason']}" for b in bad_lines]

    sections = [
        f"ОТЧЁТ ПО ЛОГАМ (время московское)\nПериод логов: {period}",
        f"Сбой, вероятно: {outage}\n"
        f"Больше всего ошибок в {peak_hour}:00 — {errors_by_hour_msk[peak_hour]}.",
        format_section("Критические события:", critical or ["нет"]),
        format_section("Топ ошибок:", error_rows),
        format_section("Строк по уровням:", level_rows),
        format_section(f"Нераспознанных строк: {len(bad_rows)}", bad_rows),
    ]

    report_txt = BASE_DIR / "report.txt"
    report_txt.write_text("\n\n".join(sections) + "\n", encoding="utf-8")

records, bad_lines = load_logs()
report = analyse_logs(records, bad_lines)
write_report(report, records)