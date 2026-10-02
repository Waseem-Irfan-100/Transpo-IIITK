import pandas as pd
df = pd.read_excel('data/db_export/transpo_database.xlsx', sheet_name='Trips_Full (Readable)')
df.columns = ['trip_id', 'route', 'operator', 'class', 'direction', 'stop', 'arrival_time', 'confidence', 'note']
df.to_json('backend/app/trips_full.json', orient='records')
print('Created trips_full.json!')
