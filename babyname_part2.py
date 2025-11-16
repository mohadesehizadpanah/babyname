import csv
import difflib


mother_name = input('Enter Mother name: ')
father_name = input('Enter father name: ')
names = []
good_names = []
similar_names = []


with open ('babyname.csv', 'r', encoding='utf-8-sig') as file:
    csv_reader = csv.DictReader(file)
    for row in csv_reader:
        names.append(row['babyname'])

mother_set = set(mother_name)
father_set = set(father_name)
union = father_set | mother_set
print(union)

for name in names:
    name_norm = name.replace('آ','ا')
    intersection = len(set(name_norm) & union)
    if len(name_norm) <= 3:
        min_letter = 2
    elif len(name_norm) <= 4:
        min_letter = 3
    else:
        min_letter = 4

    if min_letter <= intersection and name_norm != mother_name and name_norm != father_name:
        good_names.append(name_norm)

for name in good_names:
    sim_father = difflib.SequenceMatcher(None, father_name, name).ratio()
    sim_mother = difflib.SequenceMatcher(None, mother_name, name).ratio()
    sim = (sim_father + sim_mother) / 2
    similar_names.append({'name':name, 'score':sim})

similar_names.sort(key=lambda x: x['score'],reverse=True)


with open('result_baby.csv', 'w', encoding='utf-8-sig', newline='') as f:
    csv_writer = csv.DictWriter(f, fieldnames=['name', 'score'])
    csv_writer.writeheader()
    csv_writer.writerows(similar_names)