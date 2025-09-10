import datetime as dt
import pandas as pd
import requests
from bs4 import BeautifulSoup

def arpege_request(station):
    url = "https://www.meteociel.fr/previsions-arpege-1h/%s.htm"%station
    response = requests.get(url)

    return response

def parse_response(response):
    meteo_soup = BeautifulSoup(response.text, "html.parser")
    table = meteo_soup.find_all("table")
    day = dt.date.today() - dt.timedelta(1)
    labels = ["Datetime", "Precipitation mm/h"]
    all_data = []
    line_table = table[5].find_all("tr")
    
    for i_line in range(3, len(line_table)):
        a = line_table[i_line].find_all("td")
        data_line = []
        if len(a) == 11:
            day = day + dt.timedelta(1)
            a = a[1:]
        if len(a) == 10:
            data_line = []
            for j_row in range(len(a)):
                if j_row == 0: # time
                    time_string = a[j_row].text
                    combined_datetime = dt.datetime.combine(day, dt.datetime.strptime(time_string, "%H:%M").time())
                    data_line.append(combined_datetime)                
                elif j_row == 6: # precipitation
                    precipitation = (a[j_row].text).replace("--", "0").replace(" mm", "")
                    data_line.append(float(precipitation))
                    all_data.append(data_line)
    df_final = pd.DataFrame(data = all_data, columns = labels)

    return df_final