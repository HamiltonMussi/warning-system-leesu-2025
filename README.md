# Development of an early warning system for water quality of an urban river

## General Information

### About this project

This project was developed as part of an internship at LEESU under the collaboration between IME and ENPC. The aim of this project is to develop an early warning system for water quality of La Villette.

### Author

* Author: Hamilton Mussi Corrêa Filho
* Role: undergraduate student in Computer Engineering at Instituto Militar de Engenharia (IME).
* Cell phone: +55 41 99222-4646
* E-mail: hamiltonmussi.cf@gmail.com

### Advisors

* Brigitte Vinçon - Leite (ENPC-LEESU)
* Arthur Guillot - Le Goff
* Igor da Silva Rocha Paz (IME)

## Intro

The main goal of this code is to predict the bathing availability in the La Villette River. Although it was developed for this specific case, this documentation provides information not only to successfully run and understand the code's structure but also to adapt the created methodology to other bathing sites. For more detailed information about the methodology, it is recommended to refer to the paper derived from this project.

## Contents

*   [How to run](#how-to-run)
    *   [Requirements](#requirements)
    *   [Install](#install-dependencies)
    *   [Usage](#usage)
*   [Adapting to new cases](#adapting-to-new-cases)
    *   [config file](#config-file)
    *   [create_csv script](#create_csv-script)
    *   [contamination_data folder](#contamination_data-folder)
    *   [fetch_contamination_data() function](#fetch_contamination_data-function)

## How to run

### Requirements
To run this code, ensure you have the following installed on your computer:

* [Anaconda][install-anaconda]: Required for managing environments and dependencies efficiently.
* Integrated Development Environment (IDE): While any IDE can be used, this documentation includes instructions referencing [VSCode][install-vscode].
* Extensions: It is recommended to have Jupyter extension for VSCode

### Install dependencies

Create the conda environment with the dependencies.
If you are using MacOS, use:

```bash
conda env create -f environment_mac.yml
```
If you are using Windows, use:

```bash
conda env create -f environment_win.yml
```

### Usage

To active the conda environment:

```bash
conda activate lavillette-env
```
* Go to the jupyter_main.ipynb file.
* Select the python interpreter: using the VSCode, you can do this pressing SHIFT + COMMAND/CTRL + P, then search for "Python: Selected Interpreter".
* Select the interpreter. If you're using MacOS it will be Python 3.12.8 ('lavillette-env') /opt/anaconda3/envs/venv/bin/python. If you're using Windows it will be Python 3.11.11 ('lavillette-env') c:\anaconda3\envs\lavillette-env\python.exe .
* Click in Run All.
* Choose the kernel source clicking in "Python Environments..." and then again the same name of the interpreter.

[install-python]: https://docs.python.org/3/using/index.html
[install-anaconda]: https://docs.anaconda.com/anaconda/install/
[install-vscode]: https://code.visualstudio.com/download

## Adapting to new cases

### config file

The config.json file contains the information that is used to collect the historical precipitation data.
* stations: each station has a historical_code and a forecast_code, which are determined by the specefic URL in the meteociel.fr website to, respectively access the historical precipitation data and the precipitation forecast data.
* date_parameters: the data will be collected in each year in the set [start_year, end_year]. In each year, the period considered to collecting data is [start_month_day, end_month_day].

### create_csv script

This python script should be run after reconfiguring the config.json file. It will recreate the historical_precipitations file inside the precipitation_data folder.

### contamination_data folder

This folder should be updated with the .xlsx file that contains contamination data for the specific case.

### fetch_contamination_data() function

If the contamination_data folder was updated with a new .xlsx, you should adapt the fetch_contamination_data() that is defined in the water_contamination.py file.

Since the .xlsx file will have another name, the table structure will be different and the logic itself of the table will differ, the fetch_contamination_data() will have to be studied the specific case. 

Despite that, the fetch_contamination_data() still should return a dataframe with the following columns:

* Datetime: which will have the date and time of the measured contamination in the datetime format
* E. Coli: which will have the E. Coli concentration in CFU/100 ml




