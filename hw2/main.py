# === ВАРИАНТ ===
# ДЗ2 · вариант для: TranHuyHiep
# Журнал трат из общего чата — как есть. Каждая трата делится поровну
# между её участниками. Компания («все») — все люди из ALIASES.
LOG = """
yulya: фрукты 5252₽, на Дмитрия, Петю, Татьяну, юлию, Екатерину и Колю
Петр: сувениры 3 780.82р, на Катю, Таню, Петю, Николая, дмитрия и Юлию
Юлия заплатила 6 200 р за прокат лодки, на всех
dima — 1 674₽, кафе, все кроме Димы, кати, Тани, юли
yulya заплатила 9 090.50 руб за экскурсию, на всех
Юля заплатила 9 570р за ужин, на всех
татьяна: продукты 247 р, на Петра, Катю, Диму, Юлию, Татьяну, Колю
Юлия: фрукты 5252 руб, на Колю, Диму, Юлю, екатерину, Таню, Петю
Петр — 2 174 р, лимонад, все кроме Татьяны, Николая, Дмитрия, Юли
Екатерина: дрова 798 руб, на Петю, Николая
"""

# Как человека могут написать в журнале (ключ — в нижнем регистре)
# → кто это на самом деле.
ALIASES = {
    "дмитрий": "Дмитрий", "дима": "Дмитрий", "дмитрия": "Дмитрий",
    "диму": "Дмитрий", "димы": "Дмитрий", "dima": "Дмитрий",
    "екатерина": "Екатерина", "катя": "Екатерина", "екатерину": "Екатерина",
    "катю": "Екатерина", "екатерины": "Екатерина", "кати": "Екатерина",
    "katya": "Екатерина",
    "николай": "Николай", "коля": "Николай", "николая": "Николай",
    "колю": "Николай", "коли": "Николай", "kolya": "Николай",
    "пётр": "Пётр", "петр": "Пётр", "петя": "Пётр", "петра": "Пётр",
    "петю": "Пётр", "пети": "Пётр", "petya": "Пётр",
    "татьяна": "Татьяна", "таня": "Татьяна", "татьяну": "Татьяна",
    "таню": "Татьяна", "татьяны": "Татьяна", "тани": "Татьяна",
    "tanya": "Татьяна",
    "юлия": "Юлия", "юля": "Юлия", "юлию": "Юлия", "юлю": "Юлия",
    "юлии": "Юлия", "юли": "Юлия", "yulya": "Юлия",
}
# === КОНЕЦ ВАРИАНТА ===

people = set(ALIASES.values())  # все люди, которых мы 
expenses = set()  # множество трат (дубли отбрасываются сами), которые мы будем парсить из LOG

for line in LOG.strip().splitlines():
    first_word = line.split()[0].lower().strip(":—")
    payer = ALIASES[first_word]  # кто заплатил

    if "на всех" in line:
        participants = people  # все люди
    else:
        # берём только часть строки с именами участников
        if "все кроме" in line:
            names_text = line.split("все кроме")[1]
        else:
            names_text = line.split(", на ")[1]

        participants = set()
        for word in names_text.lower().replace(", ", " ").split():
            if word in ALIASES:
                participants.add(ALIASES[word])

        if "все кроме" in line:
            participants = people - participants  # исключаем участников

    # ищем сумму траты
    number = ""
    for char in line:
        if char.isdigit() or char == '.':
            number += char

    if "." not in number:
        number += ".00"  # добавляем копейки, если их нет
    amount = int(number.replace(".", ""))  # сумма в копейках

    # на что потратили
    if " за " in line:
        item = line.split(" за ")[1].split(",")[0]
    elif ":" in line:
        item = ""
        for char in line.split(":")[1]:
            if char.isdigit():
                break
            item += char
        item = item.strip()
    else:
        item = line.split(", ")[1]

    # добавляем трату в список
    expenses.add((payer, frozenset(participants), amount, item))

balances = {person: 0 for person in people}  # словарь балансов (в копейках)
for payer, participants, amount, item in expenses:
    balances[payer] += amount  # добавляем сумму к балансу плательщика

    share = amount // len(participants)  # делим сумму на количество участников
    extra = amount % len(participants)  # остаток от деления (копейки)

    for participant in sorted(participants):
        balances[participant] -= share  # вычитаем долю участника из его баланса
        if extra > 0:
            balances[participant] -= 1  # вычитаем по одной копейке из остатка
            extra -= 1

# выводим балансы в рублях с двумя знаками после запятой
for person in sorted(balances):
    balance_rub = balances[person] / 100  # переводим копейки в рубли
    print(f"{person}: {balance_rub:.2f} ₽")

# Кто ни разу не платил
payers = set()
for payer, _, _, _ in expenses:
    payers.add(payer)

never_paid = people - payers
print("\nКто ни разу не платил:")
for person in sorted(never_paid):
    print(person)

# Кто участвовал во всех тратах
participants_in_all = set(people)
for _, participants, _, _ in expenses:
    participants_in_all &= participants  # пересечение множеств участников
print("\nКто участвовал во всех тратах:")
for person in sorted(participants_in_all):
    print(person)

#Переводы:
rest = dict(balances)  # копируем словарь балансов
transfers = []  # список переводов (кто кому сколько должен)
while any(value > 0 for value in rest.values()):
    debtor = min(sorted(rest), key=rest.get)  # человек с наименьшим балансом (должник)
    creditor = max(sorted(rest), key=rest.get)  # человек с наибольшим балансом (кредитор)
    transfer_amount = min(-rest[debtor], rest[creditor])  # сумма перевода 

    rest[debtor] += transfer_amount 
    rest[creditor] -= transfer_amount  
    transfers.append((debtor, creditor, transfer_amount))

# выводим список переводов
print("\nПереводы:")
for debtor, creditor, amount in sorted(transfers):
    print(f"{debtor} → {creditor}: {amount / 100:.2f} ₽")