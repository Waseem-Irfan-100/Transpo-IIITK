import pandas as pd
import json

# Load updated JSON data
with open('backend/app/trips_full.json', 'r') as f:
    data = json.load(f)

# Convert to DataFrame and rename columns to match the Excel sheet
df = pd.DataFrame(data)
df.rename(columns={
    'trip_id': 'Trip ID',
    'route': 'Route',
    'operator': 'Operator',
    'class': 'Class',
    'direction': 'Direction',
    'stop': 'Stop',
    'arrival_time': 'Arrival Time',
    'confidence': 'Confidence',
    'note': 'Note'
}, inplace=True)

# Path to the excel file
file_path = 'data/db_export/transpo_database.xlsx'

# Write back replacing ONLY the specific sheet
with pd.ExcelWriter(file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
    df.to_excel(writer, sheet_name='Trips_Full (Readable)', index=False)

print("Successfully updated 'Trips_Full (Readable)' sheet in transpo_database.xlsx")
