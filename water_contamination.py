import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from matplotlib.dates import DateFormatter

def fetch_contamination_data():
    # Get raw data
    contamination_data = get_raw_data()

    # Create Location_Method column
    contamination_data['Location_Method'] = contamination_data['Location'] + ' - ' + contamination_data['Method']

    # Modify datetime
    contamination_time_modified = modify_datetime(contamination_data)
    contamination_time_modified.to_excel("processed_data/contamination_timemodified.xlsx")

    # Calculate the contamination aproximation (approx. everyday at 8am)
    contamination_approximation = approximate_contamination_8am(contamination_time_modified)
    contamination_approximation.to_excel("processed_data/contamiantion_aproximation.xlsx")

    # Plot graphs
    plot_contamination_graph(contamination_data, 'E. Coli concentration', hue='Location_Method', legend='Location and Method')
    plot_contamination_graph(contamination_time_modified, 'E. Coli concentration time modified (bathing site D, fluidion D+1, 8h )', hue='Location_Method', legend='Location and Method')
    plot_contamination_graph(contamination_approximation, "E. Coli concentration approximation")
    plt.tight_layout()

    return contamination_approximation

def approximate_contamination_8am(contamination_time_modified):
    is_all_8am = contamination_time_modified['Datetime'].dt.time.eq(pd.Timestamp('08:00:00').time()).all()
    contamination_approximation = pd.DataFrame()

    if is_all_8am:
        contamination_approximation = contamination_time_modified.groupby('Datetime')['E. Coli'].mean().reset_index()
        contamination_approximation.columns = ['Datetime', 'E. Coli']
    else:
        print("Not all 'Datetime' entries are at 8 am.")

    return contamination_approximation
    

def modify_datetime(contamination_data):
    # Iniatially datetime on day D 00:00:00
    # If Location = Fluidion Local -> datetime should be 8h on day D + 1 (+32H)
    # Else -> datetime should be 8h on day D (+8H)
    contamination_data['Datetime'] = np.where(
    contamination_data['Location'] == 'Fluidion Local',
    contamination_data['Datetime'] + pd.Timedelta(hours=32),
    contamination_data['Datetime'] + pd.Timedelta(hours=8)
    )

    return contamination_data
    

def get_raw_data():
    file_path = 'contamination_data/LaVillette_EColi.xlsx' 
    contamination_data = pd.read_excel(file_path)

    contamination_data['Date'] = pd.to_datetime(contamination_data['Date']).dt.normalize()
    contamination_data = contamination_data.rename(columns={"Date": "Datetime"})
    
    return contamination_data

def plot_contamination_graph(data, title, hue=None, legend=None):
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.lineplot(data=data, x='Datetime', y='E. Coli', hue=hue, marker='o', ax=ax, linestyle=':', markersize=3.5, linewidth=0.6)

    ax.set_title(f'{title}')
    ax.set_ylabel('E. Coli (CFU/100ml)')
    ax.set_xlabel('')

    ax.tick_params(axis='x', rotation=45)

    date_format = DateFormatter('%b %Y')
    ax.xaxis.set_major_formatter(date_format)

    if legend is not None:
        ax.legend(title=f'{legend}')

    plt.tight_layout()
    plt.show()

