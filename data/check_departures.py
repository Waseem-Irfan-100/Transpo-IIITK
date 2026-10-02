import sqlite3

conn = sqlite3.connect('backend/transpo.db')

print("=== Nechiphuzhoor departures (by time) ===")
rows = conn.execute("""
    SELECT stop_id, time, operator, destination 
    FROM bus_departures 
    WHERE stop_id LIKE '%nechi%' 
    ORDER BY time
""").fetchall()
print(f"Total: {len(rows)}")
for r in rows:
    print(r)

print()
print("=== Ramapuram departures (by time) ===")
rows2 = conn.execute("""
    SELECT stop_id, time, operator, destination 
    FROM bus_departures 
    WHERE stop_id = 'ramapuram' 
    ORDER BY time
""").fetchall()
print(f"Total: {len(rows2)}")
for r in rows2[:20]:
    print(r)

print()
print("=== Check for duplicates in nechiphuzhoor ===")
dups = conn.execute("""
    SELECT stop_id, time, operator, destination, COUNT(*) as cnt
    FROM bus_departures
    WHERE stop_id LIKE '%nechi%'
    GROUP BY stop_id, time, operator, destination
    HAVING cnt > 1
    ORDER BY cnt DESC
    LIMIT 10
""").fetchall()
for r in dups:
    print(r)

print()
print("=== Total departures by stop_id ===")
counts = conn.execute("""
    SELECT stop_id, COUNT(*) as cnt
    FROM bus_departures
    WHERE stop_id LIKE '%nechi%' OR stop_id = 'ramapuram' OR stop_id = 'pala'
    GROUP BY stop_id
""").fetchall()
for r in counts:
    print(r)
    
conn.close()
