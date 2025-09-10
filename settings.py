from station import *

import json

with open("config.json", "r") as file:
    config = json.load(file)

def create_station_points():
    station_points = []
    
    for station_point in config["stations"]:
        station_points.append(Station(station_point["name"], station_point["historical_code"], station_point["forecast_code"]))

    return station_points

def load_historical_data(csv_file="precipitation_data/historical_precipitations.csv"):
    station_points = create_station_points()

    try:
        data = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Erro: O arquivo '{csv_file}' não foi encontrado.")
        return station_points

    expected_columns = {"station_name", "datetime", "precipitation_mm_h"}
    if not expected_columns.issubset(data.columns):
        print(f"Erro: O arquivo '{csv_file}' não contém as colunas esperadas: {expected_columns}")
        return station_points

    data.rename(columns={"datetime": "Datetime", "precipitation_mm_h": "Precipitation mm/h"}, inplace=True)

    data["Datetime"] = pd.to_datetime(data["Datetime"], errors='coerce')

    for station in station_points:
        station_data = data[data["station_name"] == station.name]

        if not station_data.empty:
            df = station_data[["Datetime", "Precipitation mm/h"]].copy()
            df.sort_values(by="Datetime", inplace=True)  
            station.historical_data = df
        else:
            station.historical_data = pd.DataFrame(columns=["Datetime", "Precipitation mm/h"])

    print("Historical data was loaded for all stations from the CSV file.")

    return station_points


def fetch_recent_and_forecast_precipitation(station_points):
    for station in station_points:
        station.get_recent_and_forecast_precipitation()