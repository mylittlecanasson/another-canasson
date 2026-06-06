#!/usr/bin/env python
# coding: utf-8

# # scrap canal turf

# In[6]:


#pip install beautifulsoup4


# In[7]:


import requests
import os
import json
from bs4 import BeautifulSoup
import re
import datetime


# In[ ]:


for i in range(-1, 60): 
    datetime_delta = datetime.timedelta(days=i)
    formatdate = datetime.date.today() - datetime_delta
    rawdate = formatdate.strftime('%d%m%Y')

    formatdate = str(formatdate)
    rawdate = str(rawdate)

    print(formatdate)
    print(rawdate)

    URL = "https://www.canalturf.com/courses_archives.php?date=" + formatdate
    page = requests.get(URL)

    try:
        os.mkdir('./data_cturf/')
    except: 
        print("directory ./data_cturf already exist")
    
    try:
        os.mkdir('./data_cturf/' + rawdate)
    except: 
        print("directory ./data_cturf/" + rawdate + " already exist")
    
    if os.path.exists('./data_cturf/' + rawdate + '/infos.html'):
        print("cached")
        f = open('./data_cturf/' + rawdate + '/infos.html', "r")
        page = f.read()
        f.close()
    else:
        print("remote")
        page = requests.get(URL)
        page = page.content
        f = open('./data_cturf/' + rawdate + '/infos.html', "w")
        f.write(str(page))
        f.close()

    #print(page.text)

    soup = BeautifulSoup(page, "html.parser")

    output_json = {}

    job_elements = soup.find_all("div", class_="panel panel-bordered panel-dark")
    for job_element in job_elements:
        reunion = job_element.find_all("span", class_="text-lg")

        allrow = job_element.find_all("li", class_="list-group-item list-item-sm text-overflow")

        formatreunion = "r" + re.findall(r'\d+', reunion[0].text)[-1]
        for row in allrow:
            circuit = row.find_all("span", class_="badge")
            pronos = row.find_all("a", class_="btn btn-sm btn-primary mar-btm")
            resultats = row.find_all("a", class_="btn btn-sm btn-danger")

            formatcircuit = "c" + circuit[0].text
            formatpronos = pronos[0].get("href")
            formatresultats = resultats[0].get("href")

            if formatreunion not in output_json:
                output_json[formatreunion] = {}

            if formatcircuit not in output_json[formatreunion]:
                output_json[formatreunion][formatcircuit] = {}

            output_json[formatreunion][formatcircuit]['pronos'] = formatpronos
            output_json[formatreunion][formatcircuit]['resultats'] = formatresultats

    print('./data_cturf/' + rawdate + '/infos.json')
    with open("./data_cturf/" + rawdate + "/infos.json", 'w', encoding='utf-8') as f:
        json.dump(output_json, f, ensure_ascii=False, indent=4)  


# In[ ]:




