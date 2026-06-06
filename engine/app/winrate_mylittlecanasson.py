#!/usr/bin/env python
# coding: utf-8

# In[4]:


# https://stackoverflow.com/a/40347279

def fast_scandir(dirname):
    subfolders= [f.path for f in os.scandir(dirname) if f.is_dir() and not f.name.startswith(".")]
    for dirname in list(subfolders):
        subfolders.extend(fast_scandir(dirname))
    return subfolders


# In[5]:


import os
import json
import urllib.request
from datetime import datetime
import traceback

dirtostudy = fast_scandir("./data_test")
dirtostudy = [f.split('/')[-1] for f in dirtostudy]
#dirtostudy = ['02092023']
dirtostudy.sort(key=lambda date: datetime.strptime(date, "%d%m%Y"))
#dirtostudy = dirtostudy[:-1]

print(dirtostudy)


# # CRAZY BET

# In[6]:


# https://online.turfinfo.api.pmu.fr/rest/client/61/programme/21072022/R3/C2/performances-detaillees/pretty
# https://online.turfinfo.api.pmu.fr/rest/client/61/programme/21072022/R3/C2/rapports-definitifs?specialisation=INTERNET&combinaisonEnTableau=true

mycurrentroi = {}
# I play 5 euros
iplay=500
toHtml=""
for datedir in dirtostudy:
    # catch if content folder is inconsistant
    try:
        datestr = datedir.split('/')[-1]
        response = json.load(open("./data_test/" + datedir + "/response.json"))
        
        # hot init
        if not datestr in mycurrentroi:
            mycurrentroi[datestr] = 0
         
        ################
        # store data
        try:
            os.mkdir('./data_gain/' + datedir)
        except: 
            print("directory data_gain/" + datedir + " already exist")
        ################
                
            
        # build map name to numpmu
        nametonumpmu_dict = {}
        # get dividende from bet
        horsetodividende = {}
        for reunionkey in response:
            for circuitkey in response[reunionkey]:
                baseurl = response[reunionkey][circuitkey]['url'].split('/')[-3:]
                extendedurl = "https://online.turfinfo.api.pmu.fr/rest/client/61/programme/" + baseurl[0] + "/" + baseurl[1].upper() + "/" + baseurl[2].upper() + "/performances-detaillees/pretty"
                # verify if is internet compliant (https://www.pmu.fr/point-de-vente/)
                try:
                    if os.path.exists('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'performances_detaillees_pretty.json'):
                        data = json.load(open('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'performances_detaillees_pretty.json'))
                    else:
                        with urllib.request.urlopen(extendedurl) as url:
                            data = json.loads(url.read().decode())
                     
                    ################
                    # store data
                    with open('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'performances_detaillees_pretty.json', 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=4)    
                    ################
                    
                    for participant in data['participants']:
                        nametonumpmu_dict[participant['numPmu']] = participant['nomCheval']
                except:
                    a = 0
                    #print("name to numpmu error occured on " + baseurl[0] + "/" + baseurl[1].upper() + "/" + baseurl[2].upper())

                baseurl = response[reunionkey][circuitkey]['url'].split('/')[-3:]
                extendedurl = "https://online.turfinfo.api.pmu.fr/rest/client/61/programme/" + baseurl[0] + "/" + baseurl[1].upper() + "/" + baseurl[2].upper() + "/rapports-definitifs?specialisation=INTERNET&combinaisonEnTableau=true"

                # verify if is internet compliant (https://www.pmu.fr/point-de-vente/)
                try:
                    if os.path.exists('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'rapports-definitifs.json'):
                        data = json.load(open('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'rapports-definitifs.json'))
                    else:
                        with urllib.request.urlopen(extendedurl) as url:
                            data = json.loads(url.read().decode())
                        
                    ################
                    # store data
                    with open('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'rapports-definitifs.json', 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=4)    
                    ################    
                        
                    for typepari in data:
                        if "E_SIMPLE_PLACE" in typepari['typePari'] or \
                            "SIMPLE_PLACE_INTERNATIONAL" in typepari['typePari']:
                            for rapport in typepari['rapports']:
                                placedwinner = rapport['combinaison'][0]
                                dividente = ( rapport['dividende'] * (iplay/100) ) - iplay
                                try:
                                    horsetodividende[nametonumpmu_dict[placedwinner]] = int(dividente)
                                except:
                                    #print("continue")
                                    a = 0 
                except:
                    a = 0
                    #print("horse to dividende error occured on " + baseurl[0] + "/" + baseurl[1].upper() + "/" + baseurl[2].upper())
                
                
                # manage incidents
                extendedurl = "https://online.turfinfo.api.pmu.fr/rest/client/61/programme/" + baseurl[0] + "/" + baseurl[1].upper() + "/" + baseurl[2].upper() + "?specialisation=INTERNET&combinaisonEnTableau=true"
                try:
                    if os.path.exists('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'incidents.json'):
                        data = json.load(open('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'incidents.json'))
                    else:
                        with urllib.request.urlopen(extendedurl) as url:
                            data = json.loads(url.read().decode())

                    ################
                    # store data
                    with open('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'incidents.json', 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=4)    
                    ################   

                    for incidentsbytype in data['incidents']:
                        if "NON_PARTANT" in incidentsbytype['type']:
                            for numincident in incidentsbytype['numeroParticipants']:
                                horsetodividende[nametonumpmu_dict[numincident]] = 0
                except:
                    a = 0
                    #print("horse to dividende error occured on " + baseurl[0] + "/" + baseurl[1].upper() + "/" + baseurl[2].upper())
        
        #print(horsetodividende)

        
        # get roi
        # play the most qualitative horse by day
        horses = []
        
        maxRatio = 0
        secondMaxRatio = 0
        maxRatioDelta = 0
        reunionToPlay = ""
        circuitToPlay = ""
        for reunion in response:
            for circuit in response[reunion]:
                for selected_horse in response[reunion][circuit]["horses"]:
                    if maxRatio < selected_horse["rel_prob"][1]:
                        secondMaxRatio = maxRatio
                        maxRatio = selected_horse["rel_prob"][1]
                        
                if maxRatioDelta < maxRatio - secondMaxRatio:
                    maxRatioDelta = maxRatio - secondMaxRatio
                    reunionToPlay = reunion
                    circuitToPlay = circuit

        reunionkey = reunionToPlay
        circuitkey = circuitToPlay
        print("BEST: " + reunionkey + circuitkey)
        
        for horse in response[reunionkey][circuitkey]['horses']:
            horse['reunionkey']=reunionkey
            horse['circuitkey']=circuitkey
            horses.append(horse)
                
        horses = sorted(horses, key=lambda k: k['prob'][1], reverse=True)

        ##
        # play all horses in green state
        #for horse in horses:

        # play the most qualitative horse in horses only
        horse = horses[0]
        reunionkey = horses[0]['reunionkey']
        circuitkey = horses[0]['circuitkey']
        #print(horses[0])

        
        if horse['nom_query'] in horsetodividende:
            mycurrentroi[datestr] = mycurrentroi[datestr] + horsetodividende[horse['nom_query']]
            print(horse['nom_query'] + " -- " + str(horsetodividende[horse['nom_query']]))
            str_ = "<tr><td>" + horse['numPmu_query'] + " - " + horse['nom_query'] + "</td><td>+" + str(horsetodividende[horse['nom_query']]) + "</td><td><a href=" +\
            response[reunionkey][circuitkey]['url'] + " target=\"_blank\">" +\
            response[reunionkey][circuitkey]['url'] +"</a></td></tr>"
            toHtml = str_ + "\n" + toHtml

        else:
            try:
                # if the course never start horsetodividende is empty
                if not horsetodividende:
                    str_ = "<tr><td>" + horse['numPmu_query'] + " - " + horse['nom_query'] + "</td><td>0</td><td><a href=" +\
                    response[reunionkey][circuitkey]['url'] + " target=\"_blank\">" +\
                    response[reunionkey][circuitkey]['url'] + "</a></td></tr>"
                    toHtml = str_ + "\n" + toHtml
                else:
                    baseurl = response[reunionkey][circuitkey]['url'].split('/')[-3:]
                    extendedurl = "https://online.turfinfo.api.pmu.fr/rest/client/61/programme/" + baseurl[0] + "/" + baseurl[1].upper() + "/" + baseurl[2].upper() + "/pronostics-detailles"
                    if os.path.exists('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'pronostics_detailles.json'):
                        data = json.load(open('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'pronostics_detailles.json'))
                    else:
                        with urllib.request.urlopen(extendedurl) as url:
                            data = url.read().decode()

                    ################
                    # store data
                    with open('./data_gain/' + datedir + '/' + baseurl[0] + baseurl[1].upper() + baseurl[2].upper() + 'pronostics_detailles.json', 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=4)    
                    ################       
                        
                    if data.strip():
                        #print("it's not an empty or blank string")

                        mycurrentroi[datestr] = mycurrentroi[datestr] - iplay
                        str_ = "<tr><td>" + horse['numPmu_query'] + " - " + horse['nom_query'] + "</td><td>-500</td><td><a href=" +\
                        response[reunionkey][circuitkey]['url'] + " target=\"_blank\">" +\
                        response[reunionkey][circuitkey]['url'] + "</a></td></tr>"
                        toHtml = str_ + "\n" + toHtml
                    else:
                        a = 0
                        #print("it's an empty or blank string: " + extendedurl) 
            except:
                a = 0
                #print("oups")
                
        #print(datestr)
        #print(json.dumps(horsetodividende, indent=2))
    except:
        a = 0
        #traceback.print_exc()
        #print("error occured in directory " + datestr)

toHtml = "<table><tr><td>Chevaux joués</td><td>Gains</td><td>URL Circuits</td></tr>" + toHtml + "</table>"
toHtml = "<img src = \"/candle.png\" alt=\"candle chart\"/>" + toHtml


# In[7]:


with open("./bethistory-template.html") as f:
    data_file_input = f.read()
    
data_file_output = open("./data_test/bethistory.html", 'w')

data_file_input = data_file_input.replace("{%MAINCASE%}", toHtml)
data_file_output.write(data_file_input)

data_file_output.close()
#print(toHtml)
#mycurrentroi


# In[8]:


import pandas as pd
from itertools import accumulate

# uncomment to keep last n days
# mycurrentroi = {k: mycurrentroi[k] for k in list(mycurrentroi.keys())[-21:]}

# accumulate value
acc_prices = list(accumulate(mycurrentroi.values()))

#create DataFrame
prices = pd.DataFrame({'open': [0] * len(mycurrentroi),
                       'close': mycurrentroi.values(),
                       'high': mycurrentroi.values(),
                       'low': [0] * len(mycurrentroi)},
                       index=mycurrentroi.keys())

#display DataFrame
print(prices)

import matplotlib.pyplot as plt

#create figure
plt.figure(figsize=(12,9))

#define width of candlestick elements
width = .4
width2 = .05

#define up and down prices
up = prices[prices.close>=prices.open]
down = prices[prices.close<prices.open]

#define colors to use
col1 = 'green'
col2 = 'red'

# plot acc curve
plt.plot(mycurrentroi.keys(), acc_prices)
plt.title("From " + str(iplay/100) + "€ to " + str(acc_prices[len(acc_prices) -1]/100) + "€ (ROI= x" + str((acc_prices[len(acc_prices) -1]) / iplay)+ ")")

#plot up prices
plt.bar(up.index,up.close-up.open,width,bottom=up.open,color=col1)
plt.bar(up.index,up.high-up.close,width2,bottom=up.close,color=col1)
plt.bar(up.index,up.low-up.open,width2,bottom=up.open,color=col1)

#plot down prices
plt.bar(down.index,down.close-down.open,width,bottom=down.open,color=col2)
plt.bar(down.index,down.high-down.open,width2,bottom=down.open,color=col2)
plt.bar(down.index,down.low-down.close,width2,bottom=down.close,color=col2)

#rotate x-axis tick labels
plt.xticks(rotation=45, ha='right')

#display candlestick chart
#plt.show()
plt.savefig("./data_test/candle.png", bbox_inches='tight')


# # GITHUB PUSH

# In[10]:


import shutil
shutil.rmtree('generated', ignore_errors=True)

from git import Repo
Repo.clone_from("git@github.com:mylittlecanasson/mylittlecanasson.github.io.git", "generated")

PATH_OF_GIT_REPO = r'generated'  # make sure .git folder is properly configured
COMMIT_MESSAGE = 'comment from python script'

def git_push():
    try:
        repo = Repo(PATH_OF_GIT_REPO)
        repo.git.add('--all')
        repo.index.commit(COMMIT_MESSAGE)
        origin = repo.remote(name='origin')
        origin.push()
    except:
        print('Some error occured while pushing the code')

#in container
prefix_path = "/app/"
#out container
#prefix_path = ""
shutil.copyfile(prefix_path + "data_test/bethistory.html", "generated/bethistory.html")
shutil.copyfile(prefix_path + "data_test/candle.png", "generated/candle.png")

git_push()

