import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import f1_score, classification_report
from datetime import datetime, timedelta

# this function attributes to each station a list with the accumulated precipitation
# for each time window
# the accumulated time window is the list index + 1
def attribute_transformed_correlated_stations(correlated_accumulated_list, station_points):
    # correlated_accumulated_list: each element of the list is a dataframe with a column
    # with the accumulated precipitation for each station
    # the accumulated time window is the list index + 1

    for station in station_points:
        station_name = station.name
        station_results = []

        for i, df in enumerate(correlated_accumulated_list):
            relevant_column = " "
            for col in df.columns:
                if station_name in col:
                    relevant_column = col

            new_df = pd.DataFrame({"E. Coli": df["E. Coli"], f"{relevant_column}": df[f"{relevant_column}"]})
            new_df_without_nan = new_df.dropna(subset=[relevant_column])

            station_results.append(new_df_without_nan)

        station.transformed_correlated_accumulated_list = station_results

# this function creates the table with the precipitation threshold values for each time window
def create_precipitation_threshold_table(results, station):
    # Create the results table as a DataFrame
    results_df = pd.DataFrame(results)

    # Plot the table
    fig, ax = plt.subplots(figsize=(10, len(results) * 0.6))
    ax.axis('tight')
    ax.axis('off')
    table = ax.table(
        cellText=results_df.values,
        colLabels=results_df.columns,
        loc='center',
        cellLoc='center'
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.auto_set_column_width(col=list(range(len(results_df.columns))))

    plt.title(f"Results for Station {station.name}", fontsize=12)
    plt.show()

# this function plots the scatter plot with contamination and precipitation thresholds
def plot_station_data_with_thresholds(station):
    best_window = station.best_time_window
    low_precip_threshold = np.log10(station.low_precipitation_threshold)
    high_precip_threshold = np.log10(station.high_precipitation_threshold)
    low_contam_threshold = np.log10(500)
    high_contam_threshold = np.log10(900)

    # Extract the best dataframe
    df = station.transformed_correlated_accumulated_list[best_window - 1]

    # Extract data
    precipitation = df[f"accumulated precipitation mm/{best_window}days {station.name}"].values
    contamination = df["E. Coli"].values

    # Plot the data
    plt.figure(figsize=(8, 6))
    plt.scatter(precipitation, contamination, alpha=0.7)

    # Add contamination threshold lines
    plt.axhline(y=low_contam_threshold, color="orange", linestyle="--", label="log10(500)")
    plt.axhline(y=high_contam_threshold, color="red", linestyle="--", label="log10(900)")

    # Add precipitation threshold lines
    plt.axvline(x=low_precip_threshold, color="cyan", linestyle="--", label=rf"$t_{{\text{{low}}}}$")
    plt.axvline(x=high_precip_threshold, color="blue", linestyle="--", label=rf"$t_{{\text{{high}}}}$")

    # Configure plot
    plt.title(fr'$C_{{\text{{trans}}}}(t)$ x $P_{{\text{{agg, trans}}}}^{{{best_window}}}(t)$ for {station.name}')
    plt.xlabel(f"log10(Precipitation [mm/{best_window} days])")
    plt.ylabel("log10(E. Coli [CFU/100ml])")
    plt.legend(
        loc='upper left',  
        bbox_to_anchor=(1.05, 1),  
        borderaxespad=0
    )
    plt.grid(alpha=0.3)
    plt.show()

# Function to create a table for class-specific F1-scores
def create_class_f1_table(f1_scores_per_class, station):
    """
    Creates and displays a table with class-specific F1-scores.
    """
    # Prepare data for the table
    class_names = ["Low Contamination", "Moderate Contamination", "High Contamination"]
    results_df = pd.DataFrame({
        "Class": class_names,
        "F1 Score": [round(score, 3) for score in f1_scores_per_class]
    })

    # Plot the table
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.axis('tight')
    ax.axis('off')
    table = ax.table(
        cellText=results_df.values,
        colLabels=results_df.columns,
        loc='center',
        cellLoc='center'
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.auto_set_column_width(col=list(range(len(results_df.columns))))

    plt.title(f"Class-Specific F1 Scores for Station {station.name}", fontsize=12)
    plt.show()

# Main function for finding thresholds and calculating F1 scores
def find_transformed_precipitation_thresholds(station):
    transformed_correlated_accumulated_list = station.transformed_correlated_accumulated_list

    best_f1_score = 0
    best_time_window = None
    low_precip_threshold_transformed = None
    high_precip_threshold_transformed = None
    best_f1_scores_per_class = None

    low_contam_threshold = np.log10(400)  # Low contamination threshold
    high_contam_threshold = np.log10(900)  # High contamination threshold

    results = []  # List to store results for the table

    # Iterate over each dataframe (each time window) in the list
    for i, df in enumerate(transformed_correlated_accumulated_list):
        window_days = i + 1
        # Extract precipitation and contamination columns
        precipitation = df[f"accumulated precipitation mm/{window_days}days {station.name}"].values
        contamination = df["E. Coli"].values

        # Generate possible thresholds for precipitation
        min_precip = precipitation.min()
        max_precip = precipitation.max()
        low_precip_thresholds = np.linspace(min_precip, max_precip, 100)
        high_precip_thresholds = np.linspace(min_precip, max_precip, 100)

        local_best_f1 = 0
        local_low_threshold = None
        local_high_threshold = None
        local_f1_scores_per_class = None

        for low_threshold in low_precip_thresholds:
            for high_threshold in high_precip_thresholds:
                if high_threshold <= low_threshold:
                    continue

                # Classify data into regions based on thresholds
                predicted_classes = np.zeros_like(precipitation)
                predicted_classes[(precipitation > low_threshold) & (precipitation <= high_threshold)] = 1
                predicted_classes[precipitation > high_threshold] = 2

                # True contamination classes
                actual_classes = np.zeros_like(contamination)
                actual_classes[(contamination > low_contam_threshold) & (contamination <= high_contam_threshold)] = 1
                actual_classes[contamination > high_contam_threshold] = 2

                # Calculate the F1-score for each class
                f1_scores_per_class = f1_score(actual_classes, predicted_classes, average=None, labels=[0, 1, 2])
                current_f1_macro = f1_score(actual_classes, predicted_classes, average='macro')

                # Update the best thresholds if the current F1 macro-score is better
                if current_f1_macro > local_best_f1:
                    local_best_f1 = current_f1_macro
                    local_low_threshold = low_threshold
                    local_high_threshold = high_threshold
                    local_f1_scores_per_class = f1_scores_per_class

        # Store results for the table
        results.append({
            "Time Window (days)": window_days,
            "Best F1 Score": round(local_best_f1, 3),
            "Low Precipitation Threshold (Transformed)": round(local_low_threshold, 3),
            "High Precipitation Threshold (Transformed)": round(local_high_threshold, 3),
            "Low Precipitation Threshold (mm)": round(10 ** local_low_threshold, 3),
            "High Precipitation Threshold (mm)": round(10 ** local_high_threshold, 3),
        })

        # Update global best results
        if local_best_f1 > best_f1_score:
            best_f1_score = local_best_f1
            low_precip_threshold_transformed = local_low_threshold
            high_precip_threshold_transformed = local_high_threshold
            best_time_window = window_days
            best_f1_scores_per_class = local_f1_scores_per_class

    # Save results to the station object
    station.best_time_window = best_time_window
    station.low_precipitation_threshold = 10 ** low_precip_threshold_transformed
    station.high_precipitation_threshold = 10 ** high_precip_threshold_transformed
    station.f1_score = best_f1_score

    # Create the table and plot the scatter plot
    create_precipitation_threshold_table(results, station)
    plot_station_data_with_thresholds(station)

    # Plot the class-specific F1-score table
    if best_f1_scores_per_class is not None:
        create_class_f1_table(best_f1_scores_per_class, station)

    print(f"The station {station.name} has the best transformed precipitation thresholds:")
    print(f"  Low: {low_precip_threshold_transformed}, High: {high_precip_threshold_transformed}")
    print(f"The precipitation thresholds are:")
    print(f"  Low: {10 ** low_precip_threshold_transformed} mm, High: {10 ** high_precip_threshold_transformed} mm")
    print(f"The F1 macro score is {best_f1_score} in the window of {best_time_window} days")


# this function will attribute for each station the best transformed precipitation threshold
# and the best time window dataframe that maximizes the f1 score
def find_transformed_precipitation_threshold_foreach_station(correlated_accumulated_list, station_points):
    attribute_transformed_correlated_stations(correlated_accumulated_list, station_points)

    for station in station_points:
        find_transformed_precipitation_thresholds(station)

# this function calculates the global normalized high threshold
def calculate_global_normalized_high_precipitation_threshold(station_points):
    f1_score_sum = 0
    weighted_normalized_threshold_sum = 0

    for station in station_points:
        weighted_normalized_threshold = (station.high_precipitation_threshold * station.f1_score) / station.best_time_window
        weighted_normalized_threshold_sum += weighted_normalized_threshold
        f1_score_sum += station.f1_score

    global_normalized_high_precipitation_threshold = weighted_normalized_threshold_sum / f1_score_sum

    print(f"The global normalized high precipitation threshold is {global_normalized_high_precipitation_threshold}")

    return global_normalized_high_precipitation_threshold

# this function calculates the global normalized high threshold
def calculate_global_normalized_low_precipitation_threshold(station_points):
    f1_score_sum = 0
    weighted_normalized_threshold_sum = 0

    for station in station_points:
        weighted_normalized_threshold = (station.low_precipitation_threshold * station.f1_score) / station.best_time_window
        weighted_normalized_threshold_sum += weighted_normalized_threshold
        f1_score_sum += station.f1_score

    global_normalized_low_precipitation_threshold = weighted_normalized_threshold_sum / f1_score_sum

    print(f"The global normalized low precipitation threshold is {global_normalized_low_precipitation_threshold}")

    return global_normalized_low_precipitation_threshold

# this function calculates the global normalized precipitation 
def calculate_global_normalized_precipitation(station_points):
    f1_score_sum = 0
    weighted_normalized_precipitation_sum = 0

    for station in station_points:
        weighted_normalized_precipitation = (station.provisory_accumulated_precipitation * station.f1_score) / station.best_time_window
        weighted_normalized_precipitation_sum += weighted_normalized_precipitation
        f1_score_sum += station.f1_score

    global_normalized_precipitation = weighted_normalized_precipitation_sum / f1_score_sum

    return global_normalized_precipitation

def plot_contamination_heatmap(dataframe):
    """
    Plot a heatmap where the x-axis represents days, the y-axis represents hours,
    and the cell colors represent the contamination probability (High, Medium, Low).

    Parameters:
        dataframe (pd.DataFrame): A dataframe with columns "Contamination Probability" and "Datetime".

    Returns:
        None: Displays the heatmap.
    """
    # Ensure the input dataframe contains the required columns
    if not {'Contamination Probability', 'Datetime'}.issubset(dataframe.columns):
        raise ValueError("Dataframe must contain 'Contamination Probability' and 'Datetime' columns.")

    # Convert the 'Datetime' column to a pandas datetime type
    dataframe['Datetime'] = pd.to_datetime(dataframe['Datetime'])

    # Extract day and hour from the 'Datetime' column
    dataframe['Day'] = dataframe['Datetime'].dt.date
    dataframe['Hour'] = dataframe['Datetime'].dt.hour

    # Map contamination levels to numeric values for heatmap plotting
    level_to_color = {'High': 2, 'Medium': 1, 'Low': 0}
    dataframe['Contamination_Level'] = dataframe['Contamination Probability'].map(level_to_color)

    # Pivot the dataframe to create a matrix of hours vs days
    heatmap_data = dataframe.pivot_table(
        index='Hour', columns='Day', values='Contamination_Level', aggfunc='first'
    )

    # Create a custom color map
    cmap = sns.color_palette(["green", "yellow", "red"], as_cmap=True)

    # Plot the heatmap
    plt.figure(figsize=(12, 8))
    sns.heatmap(heatmap_data, cmap=cmap, cbar=False, linewidths=0.5, linecolor='gray', vmin=0, vmax=2)

    # Add labels and title
    plt.title("Contamination Probability Heatmap", fontsize=16)
    plt.xlabel("Day", fontsize=12)
    plt.ylabel("Hour", fontsize=12)
    plt.xticks(rotation=45)
    plt.yticks(rotation=0)

    # Add a legend
    legend_labels = ['Low', 'Medium', 'High']
    legend_colors = ["green", "yellow", "red"]
    handles = [plt.Line2D([0], [0], color=color, lw=4) for color in legend_colors]
    plt.legend(handles, legend_labels, title="Contamination Levels", loc="upper right", bbox_to_anchor=(1.15, 1))

    # Show the plot
    plt.tight_layout()
    plt.show()

def classify_contamination_probability(station_points, high_precipitation_threshold, low_precipitation_threshold):
    current_time = datetime.now()

    first_station = station_points[0]
    future_datetimes = first_station.recent_and_forecast_precipitation[
        first_station.recent_and_forecast_precipitation['Datetime'] > current_time
    ]['Datetime']

    result_rows = []

    for future_datetime in future_datetimes:
        for station in station_points:
            df = station.recent_and_forecast_precipitation
            start_time = future_datetime - timedelta(days=station.best_time_window)
            time_window_data = df[(df['Datetime'] >= start_time) & (df['Datetime'] <= future_datetime)]
            precipitation_accumulation = time_window_data['Precipitation mm/h'].sum()
            station.provisory_accumulated_precipitation = precipitation_accumulation

        global_normalized_precipitation = calculate_global_normalized_precipitation(station_points)
        if global_normalized_precipitation > high_precipitation_threshold:
            contamination_probability = "High"
        elif global_normalized_precipitation > low_precipitation_threshold and global_normalized_precipitation < high_precipitation_threshold:
            contamination_probability = "Medium"
        else:
            contamination_probability = "Low"

        result_rows.append({
            "Datetime": future_datetime,
            "Global Normalized Precipitation": global_normalized_precipitation,
            "Contamination Probability": contamination_probability
        })

    results_df = pd.DataFrame(result_rows)
    results_df.to_excel(f"processed_data/contamination_forecast.xlsx")
    plot_contamination_heatmap(results_df)

    return results_df