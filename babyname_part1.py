import csv
import time
import requests
from bs4 import BeautifulSoup
from selenium import webdriver


result = []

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
        name= link.text.strip()
        if not any(d['babyname'] == name for d in result):
            result.append({'babyname':name})

driver.quit()


number = 1
for i in range(1,201):
    url = 'https://gahvare.net/names?page='
    number = str(number)
    page = url + number
    response = requests.get(page)
    soup2 = BeautifulSoup(response.text, 'html.parser')

    rows = soup2.find_all('tr')[1:]
    for row in rows:
        link = row.find('td').find('a')
        if link:
            name2 = link.text.strip()
            if not any(d['babyname'] == name2 for d in result):
                result.append({'babyname': name2})

    number = int(number)
    number += 1


with open('babyname.csv', 'w', encoding='utf-8-sig', newline='') as file:
    csv_writer = csv.DictWriter(f=file, fieldnames=['babyname'])
    csv_writer.writeheader()
    csv_writer.writerows(result)