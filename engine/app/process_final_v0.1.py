#!/usr/bin/env python
# coding: utf-8

# # DECLARE FUNCTIONS

# In[ ]:


# https://stackoverflow.com/a/51046503
import sys
def sizeof_fmt(num, suffix='B'):
    ''' by Fred Cirera,  https://stackoverflow.com/a/1094933/1870254, modified'''
    for unit in ['','Ki','Mi','Gi','Ti','Pi','Ei','Zi']:
        if abs(num) < 1024.0:
            return "%3.1f %s%s" % (num, unit, suffix)
        num /= 1024.0
    return "%.1f %s%s" % (num, 'Yi', suffix)

# to use
#for name, size in sorted(((name, sys.getsizeof(value)) for name, value in locals().items()),
#                         key= lambda x: -x[1])[:10]:
#    print("{:>30}: {:>8}".format(name, sizeof_fmt(size)))


# In[ ]:


# https://lucidar.me/fr/python/compute-factors-of-a-number/
# This function returns a list containing all the factors of a ginven parameters n
def getFactors(n):
    # Create an empty list for factors
    factors=[];

    # Loop over all factors
    for i in range(1, n + 1):
        if n % i == 0:
            factors.append(i)

    # Return the list of factors
    return factors

# Call the function with a given value
print (getFactors(256))


# # INITIALISATION

# In[ ]:


#Imported libraries
import pandas as pd
import numpy as np
import re
import os
import math
import json
import sys

import matplotlib.pyplot as plt
from sklearn.preprocessing import LabelEncoder, OrdinalEncoder
from sklearn import preprocessing, model_selection
from sklearn.metrics import confusion_matrix
import datetime

#%matplotlib inline
import seaborn as sns

pd.set_option('display.max_columns', None)


# In[ ]:


df_train = pd.DataFrame()
dir_path = './data_train/'
file_list = []

## init
datetime_delta = datetime.timedelta(days=1)
print('Number of arguments:'+ str(len(sys.argv))+ 'arguments.')
print('Argument List:'+ str(sys.argv))
if 1 < len(sys.argv) and not "jupyter" in str(sys.argv):
    datetime_day = datetime.datetime.strptime(sys.argv[1], '%d%m%Y')
else:
    datetime_day = datetime.date.today()

#################################################
# uncomment to predict tomorrow
datetime_day = datetime_day + datetime_delta
date_query = datetime_day.strftime('%d%m%Y')
datetime_day = datetime_day - datetime_delta

# uncomment to predict today
#date_query = datetime_day.strftime('%d%m%Y')
#datetime_day = datetime_day - datetime_delta
#################################################

print("query: " + date_query)

## build list from <date>.csv
delta = 60
for i in range(0, delta):
    datetime_day = datetime_day - datetime_delta
    strday = datetime_day.strftime('%d%m%Y')    
    file_list.insert(0, strday + ".csv")

print("from: " + file_list[len(file_list) - 1] + " to " + file_list[0])

## add it to df_train if exist and display potentials errors
for path in file_list: #os.listdir(dir_path):
    try:
        # check if current path is a file
        if os.path.isfile(os.path.join(dir_path, path)):
            df_tmp = pd.read_csv(dir_path + path)
            #df_tmp = df_tmp[df_tmp['allure'] != 'GALOP'] 
            df_tmp = df_tmp[df_tmp['discipline'] == 'PLAT'] 
            df_tmp = df_tmp[(df_tmp['nombreDeclaresPartants'] >= 8) & (df_tmp['nombreDeclaresPartants'] <= 12)] 
            df_tmp = df_tmp[(df_tmp['distance'] >= 1500) & (df_tmp['distance'] <= 2100)] 
            df_train = df_train.append(df_tmp)
            df_train.reset_index(inplace = True, drop = True)
        else:
            print("ERROR: " + path)
    except:
        print("Incompatible type occured while compare" + path)
print(df_train.shape)


# ## encode

# In[ ]:


df_query = pd.read_csv('./data_test/' + date_query + '/query.csv')
#df_query = df_query[df_query['allure'] != 'GALOP']
df_query = df_query[df_query['discipline'] == 'PLAT']
df_query = df_query[(df_query['nombreDeclaresPartants'] >= 8) & (df_query['nombreDeclaresPartants'] <= 12)]
df_query = df_query[(df_query['distance'] >= 1500) & (df_query['distance'] <= 2100)] 
df_query.reset_index(inplace = True, drop = True)

print(df_query.shape)


# In[ ]:


#df_query.head()


# In[ ]:


merge_df = df_train.append(df_query)
print(merge_df.shape)

# TODO MODIFY COLLECT MY LITTLECANASSON
# merge_df.fillna('O', inplace=True)


# In[ ]:


##
encoder_list = {}

### WORK HERE
for column_name in merge_df.columns.values.tolist():
    try:
        merge_df[column_name] = merge_df[column_name].astype(int)
    except: 
        merge_df[column_name] = merge_df[column_name].astype(str)
###

for column_name in merge_df.columns.values.tolist():
    encoder = LabelEncoder()
    merge_df[column_name] = encoder.fit_transform(merge_df[column_name])
    encoder_list[column_name] = encoder
        
encoded_df_train = merge_df.iloc[:df_train.shape[0]]        # Create upper data set
encoded_df_query = merge_df.iloc[df_train.shape[0]:]

print(encoded_df_train.shape)
print(encoded_df_query.shape)
del merge_df


# In[ ]:


##
#encoder = OrdinalEncoder()
#encoded_df_train = encoder.fit_transform(df_train)
#encoded_df_train = pd.DataFrame(encoded_df_train, index=df_train.index.tolist(), columns=df_train.columns.values.tolist())


# In[ ]:


## ordre arrivee == 0, 1 or 2 is 1st, 2nd, and 3rd places
encoded_df_train["ordreArrivee"] = df_train.apply(lambda x: 1 if x["ordreArrivee"] < 3 else 0, axis=1)


# ## find valuables parameters from dataframe

# In[ ]:


deltareshape = 9999
listsize = len(df_query.columns.values.tolist())
factors = getFactors(listsize)

reshapeX = factors[0]
reshapeY = listsize / factors[0]

for factor in factors: 
    if deltareshape > abs(factor - (listsize / factor)):
        reshapeY = factor
        reshapeX = listsize / factor
        deltareshape = abs(reshapeX - reshapeY)
print(str(reshapeX) + " -- " + str(reshapeY))


# In[ ]:


reshaped_data_explore = np.array(df_query.columns.values.tolist()).reshape(int(reshapeX),int(reshapeY))
data_explore = []
for explore in reshaped_data_explore:
    if not 'ordreArrivee' in explore:
        explore = np.append(explore, 'ordreArrivee')
    if not 'nom' in explore:
        explore = np.append(explore, 'nom')
    data_explore.append(explore.tolist())


# In[ ]:


#heatmap_columns = df.drop(['race_date','track', 'card_id', 'breed', 'finish_time'], axis=1)
pertinent_index = []
for explore in data_explore:
    heatmap_columns = encoded_df_train[explore]
    matrix = heatmap_columns.corr().round(2)
    for index, value in matrix['ordreArrivee'].items():
        # keep valuable arguments (greater than nom:ordreArrivee)
        if value >= matrix['nom']['ordreArrivee'] and 'ordreArrivee' not in index and 'nom' not in index:
            pertinent_index.append(str(index))
    ###Lets see the correlation between features in our dataset

regex = re.compile(r'paris_.*')
pertinent_index = [i for i in pertinent_index if not regex.match(i)]

regex = re.compile(r'^incident.*')
pertinent_index = [i for i in pertinent_index if not regex.match(i)]

if not 'nom' in pertinent_index:
     pertinent_index.insert(0, 'nom')
        
print("pertinent_index: " + str(pertinent_index))
print("how many parameters ? " + str(len(df_train[pertinent_index].columns.values.tolist())))


# In[ ]:


pertinent_index_size = len(pertinent_index)
heatmap_columns = encoded_df_train[pertinent_index]
pd.options.mode.chained_assignment = None
heatmap_columns['ordreArrivee'] = encoded_df_train['ordreArrivee']
pd.options.mode.chained_assignment = 'warn'
matrix = heatmap_columns.corr().round(2)
f, ax = plt.subplots(figsize =(pertinent_index_size, pertinent_index_size/2))
sns.heatmap(matrix, annot=True,linewidths = 0.1,cmap ="YlGnBu")
plt.savefig("./data_test/" + date_query + '/heatmap.png', bbox_inches='tight')


#Lets see the correlation between features in our dataset


# In[ ]:


#plt.show()


# In[ ]:


#print(encoded_df_train[pertinent_index].head())


# In[ ]:


#print(df_train[pertinent_index].head())


# # DATA CLEANING

# In[ ]:


Y = encoded_df_train[['ordreArrivee']]
X = encoded_df_train[pertinent_index]

print(X.shape)


# In[ ]:


#The next step is to standardize our data (changing the values to between 0 and 1)
from sklearn.preprocessing import StandardScaler
from sklearn import preprocessing, model_selection

min_max_scaler = preprocessing.MinMaxScaler()
X = min_max_scaler.fit_transform(X)


# In[ ]:


from sklearn import metrics
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier


# In[ ]:


# Training test split for machine learning algorithm
train_X, test_X, train_Y, test_Y = model_selection.train_test_split(X,Y,test_size = 0.2, random_state = 1, shuffle=False)


# In[ ]:


#Random Forest Classifier
model3 = RandomForestClassifier(max_depth=20)
model3.fit(train_X, train_Y)
y_pred = model3.predict(test_X)
cm3 = confusion_matrix(y_pred, test_Y)
total3=sum(sum(cm3))
Accuracy = (cm3[0,0]+cm3[1,1])/total3
Specificity = cm3[0,0]/(cm3[0,0]+cm3[0,1])
print("Accuracy of  RFC :", Accuracy, "--Specificity of  RFC :", Specificity, "\n--Confusion matrix:", str(cm3))


# In[ ]:


##SVM Classifier
#model4 = SVC(kernel='rbf')
#model4.fit(train_X, train_Y)
#y_pred = model4.predict(test_X)
#cm4 = confusion_matrix(y_pred, test_Y)
#total4=sum(sum(cm4))
#Accuracy = (cm4[0,0]+cm4[1,1])/total4
#Specificity = cm4[0,0]/(cm4[0,0]+cm4[0,1])
#print("Accuracy of  SVM :", Accuracy, "--Specificity of  SVM :", Specificity, "\n--Confusion matrix:", str(cm4))


# In[ ]:


from sklearn.metrics import plot_confusion_matrix
plot_confusion_matrix(model3, test_X, test_Y)
plt.savefig("./data_test/" + date_query + '/confusionmatrix.png', bbox_inches='tight')
#plt.show()


# In[ ]:


for name, size in sorted(((name, sys.getsizeof(value)) for name, value in locals().items()),
                         key= lambda x: -x[1])[:10]:
    print("{:>30}: {:>8}".format(name, sizeof_fmt(size)))


# # INFERENCE

# In[ ]:


class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        else:
            return super(NpEncoder, self).default(obj)


# In[ ]:


## from encoded to scaled
encoded_df_query_scaler = []
try:
    encoded_df_query_scaler = min_max_scaler.transform(encoded_df_query[pertinent_index])
except:
    # if filter let 0 course exeption occured
    # ValueError: Found array with 0 sample(s) (shape=(0, 12)) while a minimum of 1 is required.
    a = 0
    
## query by row ( by horse )
rowite = 0
todump = {}
for row in encoded_df_query_scaler:
    y_query = model3.predict([row])
    y_query_prob = model3.predict_proba([row])
    
    # from scaled to encoded
    inverse_scaler = min_max_scaler.inverse_transform([row])
    df_inverse_scaler = pd.DataFrame(inverse_scaler, index=[0], columns=pertinent_index)
    df_inverse_scaler = df_inverse_scaler.astype(np.int32)

    # from encoded to readable
    df_inverse_encode = {}
    for column_name in df_inverse_scaler.columns.values.tolist():
        df_inverse_encode[column_name] = encoder_list[column_name].inverse_transform(df_inverse_scaler[column_name])[0]

    # retrieve from index name/reunion/circuit
    numReunion = "r" + str(df_query.loc[[rowite]]['numReunion'].values[0])
    numOrdre = "c" + str(df_query.loc[[rowite]]['numOrdre'].values[0])
    nom_verify = str(df_query.loc[[rowite]]['nom'].values[0])
    numPmu_verify = str(df_query.loc[[rowite]]['numPmu'].values[0])
    pmu_commentaire = str(df_query.loc[[rowite]]['commentaire'].values[0])
    pmu_cribles = str(df_query.loc[[rowite]]['cribles'].values[0])
    url = "https://www.pmu.fr/turf/" + date_query + "/" + numReunion + "/" + numOrdre
    
    # apply userfriendly color
    color_dict = {'green': "\033[1;32m", 'orange':"\033[1;33m", 'red':"\033[1;31m"}
    coloredout = 'green' # green
    if y_query_prob[0][0] > y_query_prob[0][1]:
        coloredout = 'orange' # orange
    if y_query_prob[0][0] > y_query_prob[0][1] * 1.15:
        coloredout = 'red' # red

    # print olé olé
    #print(color_dict[coloredout] + "name: " + df_inverse_encode['nom'] + "(verify:" + nom_verify + ") -- prob: " + str(y_query_prob) +\
    #      " -- rXcX: " + numReunion + numOrdre +\
    #      " -- url: " + url)
    

    if not numReunion in todump:
        todump[numReunion] = {}
    if not numOrdre in todump[numReunion]:
        todump[numReunion][numOrdre] = {'url': url, 'commentaire': pmu_commentaire, 'horses':[]}
    todump[numReunion][numOrdre]['horses'].append({\
                                                 'nom': df_inverse_encode['nom'],\
                                                 'nom_query': nom_verify,\
                                                 'numPmu_query': numPmu_verify,\
                                                 'cribles': pmu_cribles,\
                                                 'prob': y_query_prob[0].tolist()\
                                                })
    rowite = rowite + 1
    
    
# by circuit sum
circuit_winrate = {}
for reunion in todump:
    for circuit in todump[reunion]:
        if not reunion in circuit_winrate:
            circuit_winrate[reunion] = {}

        if not circuit in circuit_winrate[reunion]:
            circuit_winrate[reunion][circuit] = [0, 0]

        for selected_horse in todump[reunion][circuit]["horses"]: 
            circuit_winrate[reunion][circuit][0] += selected_horse["prob"][0]
            circuit_winrate[reunion][circuit][1] += selected_horse["prob"][1]


# by horses value
for reunion in todump:
    for circuit in todump[reunion]:
        if not reunion in todump:
            horses_winrate[reunion] = {}

        if not circuit in todump[reunion]:
            horses_winrate[reunion][circuit] = {}

        for selected_horse in todump[reunion][circuit]["horses"]:
            todump[reunion][circuit]['total_prob'] = circuit_winrate[reunion][circuit]
            selected_horse['rel_prob'] = [0, 0]
            selected_horse['rel_prob'][0] = int((selected_horse["prob"][0]/circuit_winrate[reunion][circuit][0]) * 100)
            selected_horse['rel_prob'][1] = int((selected_horse["prob"][1]/circuit_winrate[reunion][circuit][1]) * 100)
    
    
with open('./data_test/' + date_query + '/response.json', 'w', encoding='utf-8') as f:
    json.dump(todump, f, ensure_ascii=False, indent=4)


# In[ ]:




