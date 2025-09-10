import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

from matplotlib.dates import DateFormatter

def replace_zeros_with_nan(correlated_list):
    for i, df in enumerate(correlated_list):
        days = i + 1
        pattern = f" precipitation mm/{days}days"

        columns_to_modify = [col for col in df.columns if pattern in col]

        for col in columns_to_modify:
            df[col] = df[col].replace(0, np.nan)
        

    return correlated_list

def correlate_data(station_points, contamination_data):
    correlated_data_list = []
    for days in range(1, 8):
        correlated_data = pd.DataFrame()
        correlated_data = correlate_contamination_accumulated_precipitation(station_points, contamination_data, days)
        correlated_data_list.append(correlated_data)

    return correlated_data_list

def plot_each_correlated_graph(correlated_data_list, processed):
    for i in range(0, len(correlated_data_list)):
        plot_correlated_data_graph(correlated_data_list[i], i+1, processed)

def plot_correlated_data_graph(correlated_data, days, processed):
    """
    Plots a scatter plot with "E. Coli" on the x-axis and precipitation values on the y-axis.
    Each station's precipitation data is plotted with a distinct color.
    
    Args:
        correlated_data (DataFrame): A DataFrame containing the columns "E. Coli" and one or more
                                    precipitation columns in the format "Accumulated precipitation mm/h {station_name}".
    """
    # Identify precipitation columns
    precipitation_columns = [col for col in correlated_data.columns if col.startswith(f"accumulated precipitation mm/{days}days")]
    
    # Prepare the data in long format
    long_data = correlated_data.melt(
        id_vars=["E. Coli"],
        value_vars=precipitation_columns,
        var_name="Station",
        value_name="Precipitation"
    )

    # Extract station name
    long_data["Station"] = long_data["Station"].str.replace(f"accumulated precipitation mm/{days}days ", "")
    
    # Create the plot
    plt.figure(figsize=(10, 6))

    # Use seaborn's scatterplot to create an easily customizable scatter plot
    sns.scatterplot(data=long_data, x="Precipitation", y="E. Coli", hue="Station", palette="deep", s=20)

    if processed == "original":
        x_label = fr'$P_{{\text{{agg}}}}^{{{days}}}(t)$ [mm/{days}days]'
        y_label = fr'$C(t)$ [CFU/100ml]'
    else:
        x_label = fr'$P_{{\text{{agg, trans}}}}^{{{days}}}(t)$'
        y_label = fr'$C_{{trans}}(t)$'

    # Customize the plot
    plt.title(f"E. Coli vs Precipitation (time window: {days} days)", fontsize=16)
    plt.ylabel(y_label, fontsize=14)
    plt.xlabel(x_label, fontsize=14)
    plt.legend(
        title="Station",
        fontsize=12,
        loc='upper left',  
        bbox_to_anchor=(1.05, 1),  
        borderaxespad=0
    )

    # Show the plot
    plt.tight_layout()
    plt.show()

def correlate_contamination_accumulated_precipitation(station_points, contamination_data, window_days):
    contamination_data['Datetime'] = pd.to_datetime(contamination_data['Datetime'])

    contamination_data = contamination_data.sort_values('Datetime').reset_index(drop=True)

    result = pd.DataFrame({'Datetime': contamination_data['Datetime'], 'E. Coli': contamination_data['E. Coli']})

    for station in station_points:
        station.historical_data['Datetime'] = pd.to_datetime(station.historical_data['Datetime'])
        station.historical_data = station.historical_data.sort_values('Datetime').reset_index(drop=True)

        accumulated_precipitation = []

        for dt in contamination_data['Datetime']:
            start_date = dt - pd.Timedelta(days=window_days)
            mask = (station.historical_data['Datetime'] > start_date) & (station.historical_data['Datetime'] <= dt)
            total_precipitation = station.historical_data.loc[mask, 'Precipitation mm/h'].sum()
            accumulated_precipitation.append(total_precipitation)

        column_name = f"accumulated precipitation mm/{window_days}days {station.name}"
        result[column_name] = accumulated_precipitation
    
    result.to_excel(f"processed_data/correlated_data_accumulated_{window_days}_days.xlsx")

    return result

def plot_combined_station_graphs(station_points, contamination_data):
    for station in station_points:
        historical_data = station.historical_data
        station_name = station.name
        
        historical_data['Datetime'] = pd.to_datetime(historical_data['Datetime'])
        contamination_data['Datetime'] = pd.to_datetime(contamination_data['Datetime'])
        
        historical_data = historical_data.sort_values(by='Datetime')
        station_contamination_data = contamination_data.sort_values(by='Datetime')
        
        valid_dates = pd.concat([historical_data['Datetime'], station_contamination_data['Datetime']]).drop_duplicates().sort_values()
        date_to_index = {date: i for i, date in enumerate(valid_dates)}
        
        historical_data['CompactIndex'] = historical_data['Datetime'].map(date_to_index)
        station_contamination_data['CompactIndex'] = station_contamination_data['Datetime'].map(date_to_index)
        
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        ax1.plot(
            station_contamination_data['CompactIndex'],
            station_contamination_data['E. Coli'],
            color='red',
            label='E. Coli',
            linestyle=':',  
            marker="o",
            markersize=1.5,
            linewidth=0.5
        )
        ax1.axhline(y=900, color='red', linestyle='--', linewidth=1, label='Threshold (900 CFU/100ml)')
        
        ax1.set_ylabel("E. Coli (CFU/100ml)", color='red')
        ax1.tick_params(axis='y', labelcolor='red')
        ax1.set_xlabel("")
        ax1.set_title(f"Station: {station_name}")
        
        ax2 = ax1.twinx() 
        ax2.plot(
            historical_data['CompactIndex'],
            historical_data['Precipitation mm/h'],
            color='blue',
            label='Precipitation (mm/h)',
            linestyle='-',  
        )
        ax2.invert_yaxis() 
        ax2.set_ylabel("Precipitation (mm/h)", color='blue')
        ax2.tick_params(axis='y', labelcolor='blue')
        
        tick_positions = list(date_to_index.values())
        tick_labels = [date.strftime('%Y-%m-%d') for date in date_to_index.keys()]

        step = max(1, len(tick_positions) // 10)  
        reduced_tick_positions = tick_positions[::step]
        reduced_tick_labels = tick_labels[::step]
        
        ax1.set_xticks(reduced_tick_positions)
        ax1.set_xticklabels(reduced_tick_labels, rotation=45, ha='right')
        
        lines_1, labels_1 = ax1.get_legend_handles_labels()
        lines_2, labels_2 = ax2.get_legend_handles_labels()
        
        ax1.legend(
            lines_1 + lines_2,
            labels_1 + labels_2,
            loc='upper left',  
            bbox_to_anchor=(1.05, 1),  
            borderaxespad=0,  
        )
        
        fig.tight_layout()
