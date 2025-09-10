from scipy.stats import shapiro, kurtosis, skew
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pandas as pd

def transform_correlated_df_list(correlated_accumulated_nozeros_list, station_points, transformation_type):
    transformed_df_list = transform_precipitation_in_correlated_list(correlated_accumulated_nozeros_list, station_points, transformation_type)
    new_transformed_df_list = transform_each_contamination_col(transformed_df_list, transformation_type)

    return new_transformed_df_list


def transform_each_contamination_col(transformed_df_list, transformation_type):
    new_transformed_df_list = []
    for transformed_df in transformed_df_list:
        transformed_df, sorted_results = transform_and_evaluate_normality(transformed_df, col_y='E. Coli', transformation_selected=transformation_type)
        new_transformed_df_list.append(transformed_df)
    
    print(f"E. Coli transfomations results:\n{sorted_results}")
    plot_dual_distribution(transformed_df_list[0], new_transformed_df_list[0], "E. Coli", transformation_type)

    return new_transformed_df_list

def transform_precipitation_in_correlated_list(data_list, station_points, transformation_type):
    transformed_correlated_list = []
    for i in range(0, len(data_list)):
        correlated_df = data_list[i]
        transformed_correlated_df = correlated_df.copy()
        original_skwewness_sum = 0
        transformed_skwewness_sum = 0
        for station in station_points:
            col_y = f"accumulated precipitation mm/{i+1}days {station.name}"
            transformed_correlated_df, sorted_results = transform_and_evaluate_normality(transformed_correlated_df, col_y=col_y, transformation_selected=transformation_type)
            print(f"{col_y} transfomations results:\n{sorted_results}")
            plot_dual_distribution(correlated_df, transformed_correlated_df, col_y, transformation_type)
            original_row = sorted_results[sorted_results['Transformation'] == 'Original']
            transformed_row = sorted_results[sorted_results['Transformation'] == f'{transformation_type}']
            original_skwewness_sum += original_row['Skewness'].values[0]
            transformed_skwewness_sum += transformed_row['Skewness'].values[0]

        original_skwewness_avg = original_skwewness_sum/len(station_points)
        transformed_skwewness_avg = transformed_skwewness_sum/len(station_points)

        print(f"The average skewness for {i+1} day(s) of precipitation without transformation is: {original_skwewness_avg}")
        print(f"The average skewness for {i+1} day(s) of precipitation with {transformation_type} transformation is: {transformed_skwewness_avg}\n")

        transformed_correlated_df.to_excel(f"processed_data/correlated_data_{i}_days_transformed.xlsx")
        transformed_correlated_list.append(transformed_correlated_df)

    return transformed_correlated_list

# Function to plot the distribution
def plot_dual_distribution(original_df, transformed_df, col_y, transformation_type):

    # Extract and clean the data
    original_data = original_df[col_y]
    transformed_data = transformed_df[col_y]

    clean_original_data = original_data[~np.isnan(original_data) & np.isfinite(original_data)]
    clean_transformed_data = transformed_data[~np.isnan(transformed_data) & np.isfinite(transformed_data)]

    # Create the figure with two subplots
    fig, axes = plt.subplots(2, 1, figsize=(8, 12), sharex=False)

    # Add a main title to the figure
    fig.suptitle(f'{col_y}', fontsize=16, y=1.05)

    # Plot the original distribution
    axes[0].hist(clean_original_data, bins=20, color='blue', alpha=0.7, density=True, label='Original')
    axes[0].set_ylabel('Density', fontsize=10)
    axes[0].legend()
    axes[0].grid(True, linestyle='--', alpha=0.6)

    # Plot the transformed distribution
    axes[1].hist(clean_transformed_data, bins=20, color='orange', alpha=0.7, density=True, label=transformation_type)
    axes[1].set_ylabel('Density', fontsize=10)
    axes[1].legend()
    axes[1].grid(True, linestyle='--', alpha=0.6)

    # Adjust layout and show the plot
    plt.tight_layout()
    plt.show()


# Function to evaluate normality and plot the transformations
def transform_and_evaluate_normality(df, col_y, transformation_selected):
    original_data = df[col_y]
    
    # Transformations (both positive and negative)
    transformations = {
        'Original': original_data,
        'Sqrt Positive': np.sqrt(original_data),
        'Sqrt Negative': np.sqrt((original_data + 1).max() - original_data),
        'Log Positive': np.log10(original_data),
        'Log Negative': np.log10((original_data + 1).max() - original_data),
        'Inverse Positive': 1 / original_data,
        'Inverse Negative': 1 / ((original_data + 1).max() - original_data),
        'IHS Transformation': np.arcsinh(original_data),
        'Cubic Sqrt': original_data ** (1/3)
    }
    
    # Evaluations
    results = []
    for name, transformed_data in transformations.items():
        # Remove NaNs and infinite values caused by transformation
        clean_data = transformed_data[~np.isnan(transformed_data) & np.isfinite(transformed_data)]
        
        # Shapiro-Wilk test
        stat, p_value = shapiro(clean_data)
        
        # Skewness and kurtosis
        skewness = skew(clean_data)
        kurt = kurtosis(clean_data)
        
        results.append({
            'Transformation': name,
            'Shapiro-Wilk p-value': p_value,
            'Skewness': skewness,
            'Kurtosis': kurt
        })
    
    sorted_results = pd.DataFrame(results).sort_values(by='Shapiro-Wilk p-value', ascending=False)
    
    transformation_result_df = df.copy()
    
    # Get the transformed data corresponding to the transformation
    transformed_data = transformations[transformation_selected]

    # Return only the transformed data from the transformation
    transformation_result_df[col_y] = transformed_data

    return transformation_result_df, sorted_results