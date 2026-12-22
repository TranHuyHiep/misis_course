# === ВАРИАНТ ===
# ДЗ1 · вариант для: TranHuyHiep
# Календарь вашей планеты. Годы считаются с нулевого.
#
# Високосность: год високосный, если делится на LEAP_A, кроме тех,
# что делятся на LEAP_B, но делящиеся на LEAP_C — снова високосные.
LEAP_A = 3
LEAP_B = 9
LEAP_C = 27

# Месяцы по порядку: (название, дней в обычный год, дней в високосный год).
# Пользователь вводит номер месяца, первый месяц — номер 1.
MONTHS = [
    ("Шупужист", 24, 24),
    ("Нумужуна", 25, 27),
    ("лапена", 22, 22),
    ("Зоситень", 21, 21),
    ("  Гумидарь", 33, 33),
    ("Танарь", 36, 36),
    ("Шепань", 37, 39),
    ("Лосар", 29, 29),
    ("Бишонь", 23, 23),
    ("Гелан", 22, 22),
    ("ДОЛГОКЕПЕНАДАРЬ", 31, 31),
    ("Гунань", 26, 27),
    ("Тожетень", 36, 36),
]

# Дни недели по порядку. Сколько названий — столько дней в неделе.
WEEKDAYS = [
    "Жепуж", "Лазаж", "Нежоца", "Пилад", "Лутад", "Мадорник", "Дуник",
    "Неканик", "Теруца", "Мибитень",
]

# Каким днём недели было 1-е число первого месяца года 0:
# индекс в списке WEEKDAYS (считая с нуля).
FIRST_WEEKDAY = 3

# Проверьте себя:
#   год 2790 — не високосный, в нём 365 дней;
#   год 2160 — високосный, в нём 370 дней;
#   1-е число месяца №8 в 2030 году — Дуник.
# === КОНЕЦ ВАРИАНТА ===

def is_leap (year: int) -> bool:
    if year % LEAP_A == 0:
        if year % LEAP_B == 0 and year % LEAP_C != 0: return False
        return True
    return False

def days_in_month(year: int, month: int) -> int:
    is_leap_year = is_leap(year)
    return MONTHS[month - 1][2] if is_leap_year else MONTHS[month - 1][1]

def days_in_year(year: int) -> int:
    is_leap_year = is_leap(year)
    return sum(month[2] if is_leap_year else month[1] for month in MONTHS)

def first_weekday(year: int, month: int) -> int:
    total_days = 0
    for y in range(year): total_days += days_in_year(y)
    for m in range(1, month): total_days += days_in_month(year, m)
    return (FIRST_WEEKDAY + total_days) % len(WEEKDAYS)

def print_calendar(year: int, month: int) -> None:
    week_length = len(WEEKDAYS)
    width = max(len(name) for name in WEEKDAYS)

    title = f"{MONTHS[month - 1][0].strip()} {year}"
    print(title.center(week_length * width).rstrip())

    for name in WEEKDAYS:
        print(f"{name:>{width}}", end=" ")
    print()

    offset = first_weekday(year, month)      # number of day empty
    for i in range(offset):
        print(" " * width, end=" ")

    for day in range(1, days_in_month(year, month) + 1):
        print(f"{day:>{width}}", end=" ")
        if (offset + day) % week_length == 0:
            print()
            
    print()

year = int(input("Введите год: "))
month = int(input("Введите номер месяца: "))

if is_leap(year): 
    print(f"Год {year} — високосный.")
else: 
    print(f"Год {year} — не високосный.")

print(f"В году {days_in_year(year)} дней.")

if 1 <= month <= len(MONTHS): 
    print_calendar(year, month)
else: 
    print("Такого месяца нет.")