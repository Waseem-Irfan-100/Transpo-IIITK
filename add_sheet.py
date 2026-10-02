import pandas as pd
import os

file_path = r'd:\Projects\transpo\data\db_export\transpo_database.xlsx'

# Data for the new sheet
df = pd.DataFrame(columns=['trip_id', 'route_number', 'stop_name', 'relative_fare'])

try:
    with pd.ExcelWriter(file_path, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
        df.to_excel(writer, sheet_name='trip_fares', index=False)
    print("Successfully added 'trip_fares' sheet to transpo_database.xlsx")
except Exception as e:
    print(f"Error: {e}")
