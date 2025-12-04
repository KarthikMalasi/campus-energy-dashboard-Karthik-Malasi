# ======================================================
# CAPSTONE PROJECT: ENERGY DATA ANALYSIS
# ======================================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime

# ------------------------------
# TASK 1: DATA INGESTION & PREPROCESSING
# ------------------------------
def load_energy_data(data_folder="data"):
    data_folder = Path(data_folder)
    all_files = list(data_folder.glob("*.csv"))

    combined = []
    log = []

    for file in all_files:
        try:
            df = pd.read_csv(file, on_bad_lines='skip')

            # Handle RealTimeConsumption.csv
            if "Consumption (MWh)" in df.columns and "Date" in df.columns and "Hour" in df.columns:
                df['timestamp'] = pd.to_datetime(df['Date'] + ' ' + df['Hour'].astype(str) + ':00:00')
                df['kwh'] = df['Consumption (MWh)'] * 1000  # convert MWh -> kWh
                df['building'] = 'building1'  # assign building name
                df = df[['timestamp', 'kwh', 'building']]

            # Handle AEP_hourly.csv
            elif "Datetime" in df.columns and "AEP_MW" in df.columns:
                df['timestamp'] = pd.to_datetime(df['Datetime'])
                df['kwh'] = df['AEP_MW'] * 1000  # convert MW to kWh
                df['building'] = 'building2'
                df = df[['timestamp', 'kwh', 'building']]

            else:
                log.append(f"Skipped {file.name}: unknown format")
                continue

            combined.append(df)

        except Exception as e:
            log.append(f"Error in {file.name}: {str(e)}")

    if not combined:
        raise ValueError("No valid CSV files loaded! Check your data folder and CSV contents.")

    df_combined = pd.concat(combined, ignore_index=True)
    return df_combined, log

# ------------------------------
# TASK 2: AGGREGATION LOGIC
# ------------------------------
def calculate_daily_totals(df):
    df = df.set_index('timestamp')
    return df.resample('D')['kwh'].sum().reset_index()

def calculate_weekly_aggregates(df):
    df = df.set_index('timestamp')
    return df.resample('W')['kwh'].sum().reset_index()

def building_wise_summary(df):
    summary = df.groupby('building')['kwh'].agg(
        total='sum',
        mean='mean',
        min='min',
        max='max'
    )
    return summary

# ------------------------------
# TASK 3: OBJECT ORIENTED MODELING
# ------------------------------
class MeterReading:
    def __init__(self, timestamp, kwh):
        self.timestamp = timestamp
        self.kwh = kwh

class Building:
    def __init__(self, name):
        self.name = name
        self.meter_readings = []

    def add_reading(self, timestamp, kwh):
        self.meter_readings.append(MeterReading(timestamp, kwh))

    def calculate_total_consumption(self):
        return sum(r.kwh for r in self.meter_readings)

    def generate_report(self):
        total = self.calculate_total_consumption()
        return f"Building: {self.name}, Total Consumption: {total:.2f} kWh"

class BuildingManager:
    def __init__(self):
        self.buildings = {}

    def load_from_dataframe(self, df):
        for _, row in df.iterrows():
            name = row['building']
            if name not in self.buildings:
                self.buildings[name] = Building(name)
            self.buildings[name].add_reading(row['timestamp'], row['kwh'])

    def summary(self):
        return {name: b.calculate_total_consumption() for name, b in self.buildings.items()}

# ------------------------------
# TASK 4: VISUAL OUTPUT
# ------------------------------
def generate_dashboard(df):
    fig, ax = plt.subplots(3, 1, figsize=(12, 14))

    # Trend Line – daily consumption
    for b in df['building'].unique():
        temp = df[df['building'] == b].set_index('timestamp')
        ax[0].plot(temp.resample('D')['kwh'].sum(), label=b)
    ax[0].set_title("Daily Consumption Trend")
    ax[0].legend()
    ax[0].set_ylabel("kWh")

    # Bar Chart – average weekly usage per building
    weekly_avg = df.groupby('building')['kwh'].mean()
    ax[1].bar(weekly_avg.index, weekly_avg.values, color=['skyblue', 'salmon'])
    ax[1].set_title("Average Weekly Usage")
    ax[1].set_ylabel("kWh")

    # Scatter Plot – hourly consumption
    ax[2].scatter(df['timestamp'], df['kwh'], alpha=0.6)
    ax[2].set_title("Hourly Consumption Scatter")
    ax[2].set_ylabel("kWh")

    plt.tight_layout()
    plt.savefig("dashboard.png")
    plt.close()

# ------------------------------
# TASK 5: EXPORT & SUMMARY
# ------------------------------
def write_summary(df, summary_df):
    total_consumption = df['kwh'].sum()
    top_building = summary_df['total'].idxmax()
    peak_row = df.loc[df['kwh'].idxmax()]
    peak_time = peak_row['timestamp']

    text = (
        f"Campus Total Consumption: {total_consumption:.2f} kWh\n"
        f"Highest Consuming Building: {top_building}\n"
        f"Peak Load Time: {peak_time}\n"
        f"Dashboard saved as dashboard.png\n"
    )

    with open("summary.txt", "w") as f:
        f.write(text)

# ------------------------------
# MAIN EXECUTION
# ------------------------------
if __name__ == "__main__":
    print("Loading data from current folder...")
    df, log = load_energy_data(data_folder=".")  

    print("Merging complete. Logs:", log)
    print("Columns:", df.columns)
    print("Number of rows:", len(df))

    print("Calculating aggregates...")
    df_daily = calculate_daily_totals(df)
    df_weekly = calculate_weekly_aggregates(df)
    df_summary = building_wise_summary(df)

    print("Saving CSV files...")
    df.to_csv("cleaned_energy_data.csv", index=False)
    df_summary.to_csv("building_summary.csv")

    print("Running OOP model...")
    manager = BuildingManager()
    manager.load_from_dataframe(df)
    print("Building summaries:", manager.summary())

    print("Generating dashboard...")
    generate_dashboard(df)

    print("Writing summary file...")
    write_summary(df, df_summary)

    print("All tasks completed successfully!")




import os
print(os.getcwd())







