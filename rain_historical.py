import requests #pour demander l'accès aux données du site
from bs4 import BeautifulSoup #interpréter le code HTML en python
import pandas as pd #gestion de tableaux (2D)
import numpy as np

#Fonction pour scrapper une journée 
def fetch_rain_data(station,date):
    #Conversion date en string jour/mois/année pour fabriquer l'url
    t_sta=str(station)
    t_an=str(date.year)
    t_mois=str(date.month-1)
    t_jour=str(date.day)

    url = 'https://www.meteociel.fr/temps-reel/obs_villes.php?code2=' + t_sta+'&jour2=' + t_jour+'&mois2=' + t_mois+'&annee2=' + t_an
    
    #Requete et scrap de l'html de la page
    page = requests.get(url)
    soup = BeautifulSoup(page.text, 'html.parser')
    meteo = soup.find('table', bgcolor='#EBFAF7')
    
    #Liste des colonnes 
    col = meteo.find('tr')
    col_list = col.find_all('td')
    col_name = [c.text for c in col_list]

    #Index de la colonne vitesse du vent 
    #Ces deux colonnes seront suppriméew juste après et refaites à partir du overmouse
    vent_index = col_name.index('Vent (rafales)')
    if 'Temps' in col_list:
        temps_index = col_name.index('Temps')
    col_name.insert(vent_index, 'VentDir')
    
    #Fabrication du header du pandas
    table = pd.DataFrame(columns= col_name)
    
    #Toutes les chaines de caractères encadrants les valeur de vent et description du temps
    loc1VDT = 'Direction : &lt;/i&gt;' #VDT = Vent Direction Texte
    loc2VDT = ' &lt;small&gt;'
    VDT_list= []
    
    loc1VDN = '&lt;small&gt;(' #VDN = Vent Direction Number
    loc2VDN = '°)&lt;/small&gt'
    VDN_list= []
    
    loc1VVM = 'Vent moyen : &lt;/i&gt; ' #VDN = Vent Vitesse Moyen
    loc2VVM = 'km/h &lt;br&gt'
    VVM_list= []
    
    loc1VVR = 'Rafales max :&lt;/i&gt; ' #VDN = Vent Vitesse Max(Raffale)
    loc2VVR = ' km/h&lt;/i&gt;&lt;/font&gt'
    VVR_list=[]
    
    loc1TMP = "('Temps observé','&lt;font size=2&gt; " #VDN = TeMPs
    loc2TMP = ".&lt;/font&gt;','#88ffff'"
    TMP_list = []
    
    for j in meteo.find_all('tr')[1:]:
        #Récupération des lignes du tableau
        row_data = j.find_all('td')
        vent = str(row_data[vent_index])
        if 'Temps' in col_list:
            temps_index = col_name.index('Temps')
            temps = str(row_data[temps_index])
        try:
            VDT = vent[vent.rindex(loc1VDT)+len(loc1VDT):vent.index(loc2VDT)]
            VDT_list.append(VDT)
        except:
            VDT_list.append('')
        try:
            VDN = vent[vent.rindex(loc1VDN)+len(loc1VDN):vent.index(loc2VDN)]
            VDN_list.append(VDN)
        except:
            VDN_list.append('')
        try:
            VVM = vent[vent.rindex(loc1VVM)+len(loc1VVM):vent.index(loc2VVM)]
            VVM_list.append(VVM)
        except: 
            VVM_list.append('')
        try:
            VVR = vent[vent.rindex(loc1VVR)+len(loc1VVR):vent.index(loc2VVR)]
            VVR_list.append(VVR)
        except:
            
            
            
            VVR_list.append('')
        try:
            TMP = temps[temps.rindex(loc1TMP)+len(loc1TMP):temps.index(loc2TMP)]
            TMP_list.append(TMP)
        except:
            TMP_list.append('')
    
        row = [i.text for i in row_data]
        length = len(table)
        table.loc[length] = row
    
    table = table.drop('Vent (rafales)',axis=1)
    table = table.drop('VentDir',axis=1)
    
    table['VentDirectionTXT'],table['VentDirectionNUM'],table['VentVitesseMoy'],table['VentVitesseMax'] = [VDT_list,VDN_list,VVM_list,VVR_list]
    if 'Temps' in col_list:
        table['Temps'] = TMP_list
        
        
    table['Précip. mm/h'] = table['Précip. mm/h'].str.replace("[^0-9.]", '', regex=True)
    table['Précip. mm/h'] = pd.to_numeric(table['Précip. mm/h'], errors='coerce')
    #Conversion des variables si possible
    try:
        table['Température'] = table['Température'].str.replace("[^0-9|.]", '', regex=True).astype('float')
    except:
        pass
    try:
        table['Humi.'] = table['Humi.'].str.replace("[^0-9|.]", '', regex=True).astype('int')
    except:
        pass
    try:
        table['Point de rosée'] = table['Point de rosée'].str.replace("[^0-9|.]", '', regex=True).astype('float')
    except:
        pass
    try:
        table['Humidex'] = table['Humidex'].str.replace("[^0-9|.]", '', regex=True).astype('float')
    except:
        pass
    try:
        table['Windchill'] = table['Windchill'].str.replace("[^0-9|.]", '', regex=True).astype('float')
    except:
        pass
    try:
        table['Heurelocale'] = table['Heurelocale'].str.replace("[^0-9|.]", '', regex=True).astype('int')
    except:
        pass
    try:
        table['Pression'] = table['Pression'].str.replace("[^0-9|.]", '', regex=True).astype('float')
    except:
        pass


    try:
        if 'Visi' in col_name:
            table['Visi'] = table['Visi'].str.replace("[^0-9|.]", '', regex=True).astype('float')
    except:
        pass
    try:
        if 'Néb.' in col_name:
            table['Néb.'] = table['Néb.'].replace(["/8",'\xa0'],['',np.nan], regex=True).astype('float')
    except:
        pass
    try:
        if 'Max rain rate' in col_name:
            table['Max rain rate'] = table['Max rain rate'].str.replace("[^0-9|.]", '', regex=True).astype('float')
    except:
        pass
    
    table['Datetime'] = [pd.to_datetime(t_an+'-'+str(date.month)+'-'+t_jour+' '+str(h)+':00:00',format='%Y-%m-%d %H:%M:%S') for h in table['Heurelocale'].values.tolist()]
    table = table.drop('Heurelocale',axis=1)
    
    pd.set_option('future.no_silent_downcasting', True)
    table = table.replace(['\xa0', ''], np.nan, regex=True)
    
    cols = table.columns.tolist()
    cols = cols[-1:] + cols[:-1]
    table = table[cols]
    tablereverse = table.iloc[::-1]
    reversed_table = tablereverse[["Datetime", 'Précip. mm/h']].fillna(0)

    return reversed_table.rename(columns={'Précip. mm/h': 'Precipitation mm/h'})