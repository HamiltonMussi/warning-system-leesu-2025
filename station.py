from rain_forecast import *
from rain_historical import *
from datetime import datetime, timedelta

import json

with open("config.json", "r") as file:
    config = json.load(file)
date = config["date_parameters"]

class Station:
    def __init__(self, name, historical_code, forecast_code) -> None:
        self.name = name
        self.historical_code = historical_code
        self.forecast_code = forecast_code
        self.historical_data = None
        self.transformed_correlated_accumulated_list = None
        self.precipitation_threshold = None
        self.f1_score = None
        self.best_time_window = None
        self.recent_and_forecast_precipitation = None
        self.provisory_accumulated_precipitation = None
    
    def fetch_historical_data(self):
        frames = []
        
        for year in range(int(date["start_year"]), int(date["end_year"]) + 1):
            datelist = pd.date_range(str(year) + "/" + date["start_month_day"] , str(year) + "/" +  date["end_month_day"])

            for dateloop in datelist:
                frames.append(fetch_rain_data(self.historical_code, dateloop))

        self.historical_data = pd.concat(frames)
        self.historical_data.to_excel(f"processed_data/precipitation_{self.name}.xlsx")

        return pd.concat(frames)
    
    def fetch_forecast_data(self):
        meteo_response = arpege_request(self.forecast_code)
        station_forecast = parse_response(meteo_response)
        station_forecast.to_excel(f"processed_data/forecast_{self.name}.xlsx")
        
        # returns a dataframe with the next 3 days forecast 
        return station_forecast

    def fetch_recent_data(self):
        end_time = datetime.now()
        start_time = end_time - timedelta(days=7)
        datelist = pd.date_range(start=start_time, end=end_time, freq='h')

        frames = []

        for dateloop in datelist:
            frames.append(fetch_rain_data(self.historical_code, dateloop))

        recent_data = pd.concat(frames)

        recent_data.to_excel(f"processed_data/recent_precipitation_{self.name}.xlsx")

        return recent_data
    
    def get_recent_and_forecast_precipitation(self):
        recent_data = self.fetch_recent_data()
        forecast_data = self.fetch_forecast_data()

        combined_data = pd.concat([recent_data, forecast_data])
        combined_data = combined_data.drop_duplicates(subset="Datetime", keep="first")
        combined_data = combined_data.sort_values(by="Datetime").reset_index(drop=True)
        combined_data.to_excel(f"processed_data/recent_and_forecast_precipitation_{self.name}.xlsx")

        self.recent_and_forecast_precipitation = combined_data

        return combined_data
        