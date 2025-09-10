import pandas as pd
from settings import *

def populate_precipitations_csv(output_file):
    station_points = create_station_points()

    for station in station_points:
        station.fetch_historical_data()
        print(f"done - requested historical data from {station.name}")

    data = []

    for station in station_points:
        station_name = station.name  

        for _, row in station.historical_data.iterrows():
            datetime_value = row["Datetime"]
            precipitation_value = row["Precipitation mm/h"]

            data.append({
                "station_name": station_name,
                "datetime": datetime_value,
                "precipitation_mm_h": precipitation_value
            })

    df = pd.DataFrame(data)

    df.to_csv(output_file, index=False)

    print(f"Tabela de precipitações salva no arquivo '{output_file}' com sucesso.")

def main():
    output_file = "precipitation_data/historical_precipitations.csv"

    populate_precipitations_csv(output_file)

if __name__ == "__main__":
    main()
