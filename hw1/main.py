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

year = int(input("Введите год: "))

is_leap = False
if year % LEAP_A == 0:
    is_leap = True
    if year % LEAP_B == 0 and year % LEAP_C != 0:
        is_leap = False

if(is_leap):
    print(f"Год {year} — високосный.")
else:
    print(f"Год {year} — не високосный.")

num_of_year = sum(month[2] if is_leap else month[1] for month in MONTHS)
print(f"В году {num_of_year} дней.")

month = int(input("Введите номер месяца: "))
if(month < 1 or month > len(MONTHS)):
    print("Такого месяца нет.")
else:
    # Дни всех прошлых лет: от года 0 до year - 1 (toan bo nam truoc nam hien tai)
    sum_days_before_year = 0
    for past_year in range(year):
        past_is_leap = past_year % LEAP_A == 0
        if past_year % LEAP_B == 0 and past_year % LEAP_C != 0:
            past_is_leap = False
        sum_days_before_year += sum(m[2] if past_is_leap else m[1] for m in MONTHS)

    # Дни прошедших месяцев этого года (toan bo thang truoc thang hien tai)
    sum_days_before_month = sum(m[2] if is_leap else m[1] for m in MONTHS[:month-1])

    first_day_of_month = (FIRST_WEEKDAY + sum_days_before_year + sum_days_before_month) % len(WEEKDAYS)
    print(f"1-е число месяца №{month} в {year} году — {WEEKDAYS[first_day_of_month]}.")

    # Календарь месяца
    days_in_month = MONTHS[month-1][2] if is_leap else MONTHS[month-1][1]
    max_width_nameday = max(len(name) for name in WEEKDAYS)
    table_width = len(WEEKDAYS) * max_width_nameday + (len(WEEKDAYS) - 1) # пробелы между днями недели (spaces between days of the week)

    calender = f"{MONTHS[month-1][0].strip()} {year}".center(table_width)
    calender += "\n" + " ".join(f"{name:>{max_width_nameday}}" for name in WEEKDAYS)

    calender += "\n" + " " * (first_day_of_month * (max_width_nameday + 1)) # +1 — пробел между днями недели (the space between days of the week)
    for day in range(1, days_in_month + 1):
        calender += f"{day:>{max_width_nameday}}"
        if (first_day_of_month + day) % len(WEEKDAYS) == 0:
            calender += "\n"   
        else:
            calender += " "   

    print(calender.rstrip())
