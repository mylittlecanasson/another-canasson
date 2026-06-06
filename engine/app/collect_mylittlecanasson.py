#!/usr/bin/env python
# coding: utf-8

# # collect

# ## methods declaration

# In[ ]:


#https://towardsdatascience.com/flattening-json-objects-in-python-f5343c794b10
def flatten_json(y):
    out = {}

    def flatten(x, name=''):
        if type(x) is dict:
            for a in x:
                flatten(x[a], name + a + '_')
        elif type(x) is list:
            i = 0
            for a in x:
                flatten(a, name + str(i) + '_')
                i += 1
        else:
            out[name[:-1]] = x

    flatten(y)
    return out


# In[ ]:


def normalize_json(my_json_array):

    normalized_json = {}
    
    for my_json in my_json_array:
        for key in my_json:
            if not key in normalized_json:
                normalized_json[key] = type(my_json[key])
            
    for my_json in my_json_array:
        for normalized_key, normalized_value in normalized_json.items():
            if not normalized_key in my_json:             
                ## int
                #if normalized_value is int:
                #    tostore = 99
                ## float
                #if normalized_value is float:
                #    tostore = 99.0
                ## bool
                #if normalized_value is bool:
                #    tostore = False
                ## str
                #if normalized_value is str:
                #    tostore = 'O'
                ## store    
                my_json[normalized_key] = float("NAN")


# In[ ]:


#https://www.geeksforgeeks.org/convert-json-to-csv-in-python/
#import csv

def write_json_in_csv(jsondata, filename):
    data_file = open(filename, 'w')
    #csv_writer = csv.writer(data_file)

    count = 0
    header_str = ""
    row_str = ""
    for data in jsondata:
        if count == 0:
            header = data.keys()
            for headervalue in header:
                header_str = header_str + headervalue + ','
                
            data_file.write(header_str[:-1] + '\n')
                
            count += 1
        
        for headervalue in header:
            row_str = row_str + str(data[headervalue]).replace(',', '.') + ','
            
        data_file.write(row_str[:-1] + '\n')
        row_str = ""
        
    data_file.close()


# ## focus on participants

# In[ ]:


import urllib.request, json
import pandas as pd
import datetime
import os

def download_data(context, delta, step):
    dict_participants = []

    datetime_delta = datetime.timedelta(days=step)
    datetime_day = datetime.date.today()

    for i in range(0, delta):

        # next day 
        datetime_day = datetime_day - datetime_delta
        strday = datetime_day.strftime('%d%m%Y')

        # if file exist skip
        if os.path.exists('./data_train/' + strday + '.csv'):
            print('skip: ./data_train/' + strday + '.csv', end=' ')
            continue

        print("\n" + strday, end='')

        urlday = "https://online.turfinfo.api.pmu.fr/rest/client/61/programme/" + strday + "/"
        dataday = {}
        with urllib.request.urlopen(urlday) as url:
            dataday = json.loads(url.read().decode())

        for reunion in dataday['programme']['reunions']:
            for course in reunion['courses']:
                strreunion = str(course['numReunion'])
                strcourse = str(course['numOrdre'])

        #################################################################################################################    

                # E_ paris exist?
                eparisexist = False
                for paris in course['paris']:
                    if paris['typePari'].startswith('E_'):
                        eparisexist = True
                if not eparisexist:
                    continue
                    
        #################################################################################################################    

                urlcourses = urlday + "R" + strreunion + "/C" + strcourse + "/"
                datacourses = course
                #print("query: " + urlcourses)
                #with urllib.request.urlopen(urlcourses) as url:
                #    datacourses = json.loads(url.read().decode())

                # flat it
                datacourses = flatten_json(datacourses)

        #################################################################################################################

                urlparticipants= urlcourses + "participants?specialisation=INTERNET"
                dataparticipants = []
                
                urlpronodetaille= urlcourses + "pronostics-detailles"
                datapronodetaille = []
                
                #print("query: " + strday + "/R" + strreunion + "/C" + strcourse + " -- ", end='')
                try:
                    with urllib.request.urlopen(urlparticipants) as url:
                        dataparticipants = json.loads(url.read().decode())
                    with urllib.request.urlopen(urlpronodetaille) as url:
                        datapronodetaille = json.loads(url.read().decode())
                except:
                    print("error with: " + strday + "/R" + strreunion + "/C" + strcourse)
                    continue

                # work on it
                for participant in dataparticipants['participants']:
                    # flat it
                    participant = flatten_json(participant)
                    
                    ####
                    # add some funky text next to horse
                    if "commentaire" in datapronodetaille and "texte" in datapronodetaille["commentaire"]:
                        participant["commentaire"] = datapronodetaille["commentaire"]["texte"]
                    else:
                        participant["commentaire"] = "Sans commentaire"
                        
                    if "cribles" in datapronodetaille:
                        for onepronodetail in datapronodetaille["cribles"]:
                            if onepronodetail["numPmu"] == participant["numPmu"]:
                                    participant["cribles"] = onepronodetail["commentaire"]
                                
                    if not "cribles" in participant:
                        participant["cribles"] = "Sans commentaire"
                    ####        
                    
                    # merge
                    participant = {**participant , **datacourses}      

                    # store it
                    dict_participants.append(participant)

        # write in data_train directory
        normalize_json(dict_participants)
        
        if "test" in context:
            try:
                os.mkdir('./data_' + context + '/' + strday)
            except: 
                print("directory test_" + strday + " already exist")
            strday = strday + "/query"
        
        write_json_in_csv(dict_participants, './data_' + context + '/' + strday + '.csv')
        dict_participants = []


# In[ ]:


# download tomorrow
download_data('test', 1, -1)


# In[ ]:


# download today
# download_data('test', 1, 0)


# In[ ]:


# download yesterdays
download_data('train', 60, 1)

