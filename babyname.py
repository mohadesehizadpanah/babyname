import csv
import time
import difflib
import requests
import streamlit
from bs4 import BeautifulSoup
from selenium import webdriver


# تابع برای استخراج نام‌ها
def fetch_baby_names():

    result = []
    # استخراج نام‌ها
    driver = webdriver.Chrome()
    driver.get('https://nameniko.com/names')
    time.sleep(5)

    last = driver.execute_script('return document.body.scrollHeight')
    while True:
        driver.execute_script('window.scrollTo(0, document.body.scrollHeight);')
        time.sleep(2)
        new = driver.execute_script('return document.body.scrollHeight')
        if new == last: break
        last = new

    soup1 = BeautifulSoup(driver.page_source, 'html.parser')
    rows = soup1.find_all('tr', class_='r-name')
    for row in rows:
        link = row.find('td').find('a')
        if link:
            name = link.text.strip()
            if not any(d['babyname'] == name for d in result):
                result.append({'babyname': name})

    driver.quit()

    for number in range(1, 201):
        url = 'https://gahvare.net/names?page=' + str(number)
        response = requests.get(url)
        soup2 = BeautifulSoup(response.text, 'html.parser')

        rows = soup2.find_all('tr')[1:]
        for row in rows:
            link = row.find('td').find('a')
            if link:
                name2 = link.text.strip()
                if not any(d['babyname'] == name2 for d in result):
                    result.append({'babyname': name2})

    with open('babyname.csv', 'w', encoding='utf-8-sig', newline='') as file:
        csv_writer = csv.DictWriter(file, fieldnames=['babyname'])
        csv_writer.writeheader()
        csv_writer.writerows(result)

    return result

# تابع برای پیدا کردن نام‌های مشابه
def find_similar_names(mother_name, father_name):

    names = []
    good_names = []
    similar_names = []

    with open('babyname.csv', 'r', encoding='utf-8-sig') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            names.append(row['babyname'])

    mother_set = set(mother_name)
    father_set = set(father_name)
    union = father_set | mother_set

    for name in names:
        name_norm = name.replace('آ', 'ا')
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
        similar_names.append({'name': name, 'score': sim})

    similar_names.sort(key=lambda x: x['score'], reverse=True)

    with open('result_baby.csv', 'w', encoding='utf-8-sig', newline='') as f:
        csv_writer = csv.DictWriter(f, fieldnames=['name', 'score'])
        csv_writer.writeheader()
        csv_writer.writerows(similar_names)

    return similar_names

# عنوان برنامه
streamlit.title('پیدا کردن نام‌های نوزاد')

# ورودی نام مادر و پدر
mother_name = streamlit.text_input('نام مادر را وارد کنید:')
father_name = streamlit.text_input('نام پدر را وارد کنید:')

# دکمه برای استخراج نام‌ها
if streamlit.button('استخراج نام‌ها'):
    with streamlit.spinner('در حال استخراج نام‌ها...'):
        names = fetch_baby_names()
        streamlit.success('نام‌ها با موفقیت استخراج شدند!')
        streamlit.write(names)

# دکمه برای پیدا کردن نام‌های مشابه
if streamlit.button('پیدا کردن نام‌های مشابه'):
    with streamlit.spinner('در حال پیدا کردن نام‌های مشابه...'):
        similar_names = find_similar_names(mother_name, father_name)
        streamlit.success('نام‌های مشابه با موفقیت پیدا شدند!')
        streamlit.write(similar_names)
