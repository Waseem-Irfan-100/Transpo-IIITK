import pandas as pd, sqlite3
conn = sqlite3.connect('backend/transpo.db')
df = pd.read_excel('data/db_export/transpo_database.xlsx', sheet_name='Trips_Full (Readable)')
df.columns = ['trip_id', 'route', 'operator', 'class', 'direction', 'stop', 'arrival_time', 'confidence', 'note']
df.to_sql('trips_full', conn, if_exists='replace', index=False)
print('Created trips_full table!')
