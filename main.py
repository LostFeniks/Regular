import csv
import re
import os

# Определяем папку, где лежит main.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
print("Текущая папка:", BASE_DIR)

input_file = os.path.join(BASE_DIR, "phonebook_raw.csv")
output_file = os.path.join(BASE_DIR, "phonebook.csv")

print("Ожидаем входной файл:", input_file)
print("Будет сохранён:", output_file)

# читаем адресную книгу в формате CSV в список contacts_list
with open(input_file, encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# --------------------------
# 1. Приведение ФИО к нормальной структуре
# --------------------------
new_contacts = []
for contact in contacts_list:
    fio = " ".join(contact[:3]).split()
    while len(fio) < 3:  # если нет отчества
        fio.append("")
    lastname, firstname, surname = fio[:3]
    contact[:3] = [lastname, firstname, surname]
    new_contacts.append(contact)

# --------------------------
# 2. Приведение телефонов к формату
# --------------------------
pattern = re.compile(
    r"(\+7|8)?\s*\(?(\d{3})\)?[-\s]*(\d{3})[-\s]*(\d{2})[-\s]*(\d{2})(\s*\(?(доб.)\s*(\d+)\)?)?"
)
fixed_contacts = []
for contact in new_contacts:
    phone = contact[5]
    contact[5] = pattern.sub(
        lambda m: f"+7({m[2]}){m[3]}-{m[4]}-{m[5]}" + (f" доб.{m[7]}" if m[7] else ""),
        phone,
    )
    fixed_contacts.append(contact)

# --------------------------
# 3. Убираем дубликаты (по Фамилии+Имени)
# --------------------------
contacts_dict = {}
for contact in fixed_contacts:
    key = (contact[0], contact[1])  # lastname, firstname
    if key not in contacts_dict:
        contacts_dict[key] = contact
    else:
        old = contacts_dict[key]
        merged = []
        for i in range(len(contact)):
            if old[i] and contact[i] and old[i] != contact[i]:
                merged.append(f"{old[i]} {contact[i]}".strip())
            else:
                merged.append(old[i] if old[i] else contact[i])
        contacts_dict[key] = merged

result = list(contacts_dict.values())

# --------------------------
# 4. Сохраняем результат в CSV
# --------------------------
with open(output_file, "w", encoding="utf-8-sig", newline="") as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(result)

print("Файл успешно сохранён:", output_file)

# выводим первые 5 строк, чтобы сразу проверить результат
for row in result[:5]:
    print(row)
