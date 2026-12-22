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

people = set(ALIASES.values()) 

def find_names(text):
    names = set()
    for word in text.lower().replace(",", " ").split():
        if word in ALIASES:
            names.add(ALIASES[word])
    return names

def parse_participants(line):
    if "на всех" in line:
        return people

    if "все кроме" in line:
        excluded = find_names(line.split("все кроме")[1])
        return people - excluded

    return find_names(line.split(", на ")[1])

def parse_amount(line):
    number = ""
    for char in line:
        if char.isdigit() or char == '.':
            number += char
    return round(float(number.strip(".")) * 100)

def parse_item(line):
    if " за " in line:
        return line.split(" за ")[1].split(",")[0]
    if ":" not in line:
        return line.split(", ")[1]

    item = ""
    for char in line.split(":")[1]:
        if char.isdigit():
            break
        item += char
    return item.strip()

def parse_log(log: str) -> set:
    expenses = set()  # множество трат (payer, participants, amount, item)

    for line in log.strip().splitlines():
        payer = ALIASES[line.split()[0].lower().strip(":—")]  # кто заплатил
        participants = parse_participants(line)  
        amount = parse_amount(line) 
        item = parse_item(line)  
        expenses.add((payer, frozenset(participants), amount, item))

    return expenses

def count_balances(expenses: set) -> dict:
    balances = {person: 0 for person in people}  

    for payer, participants, amount, _ in expenses:
        balances[payer] += amount 

        share = amount // len(participants)  
        extra = amount % len(participants)  

        for person in sorted(participants):
            balances[person] -= share  
            if extra > 0:
                balances[person] -= 1 
                extra -= 1

    return balances

def make_transfers(balances: dict) -> list:
    rest = dict(balances) # persion → balance
    transfers = []  

    while any(value > 0 for value in rest.values()): # dict_values([-600, -400, 1000])
        debtor = min(sorted(rest), key=rest.get) 
        creditor = max(sorted(rest), key=rest.get) 
        transfer_amount = min(-rest[debtor], rest[creditor])

        rest[debtor] += transfer_amount 
        rest[creditor] -= transfer_amount  
        transfers.append((debtor, creditor, transfer_amount))

    return transfers

def print_names(title, names):
    print(f"\n{title}:")
    for name in sorted(names):
        print(name)

expenses = parse_log(LOG)
balances = count_balances(expenses)

for person in sorted(balances):
    print(f"{person}: {balances[person] / 100:.2f} ₽")

payers = set()
everywhere = set(people)
for payer, participants, _, _ in expenses:
    payers.add(payer)
    everywhere = everywhere.intersection(participants)

print_names("Кто ни разу не платил", people - payers)
print_names("Кто участвовал во всех тратах", everywhere)

print("\nПереводы:")
for debtor, creditor, amount in sorted(make_transfers(balances)):
    print(f"{debtor} → {creditor}: {amount / 100:.2f} ₽")