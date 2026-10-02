import sqlite3

conn = sqlite3.connect('d:/Projects/transpo/backend/transpo.db')
c = conn.cursor()

# Trip 1: KSRTC LS (Pala -> Valavoor -> IIITK -> Ramapuram)
c.execute("""INSERT INTO bus_departures (stop_id, time, operator, type, bus_class, destination, note)
VALUES 
('pala', '08:40', 'KSRTC', 'ksrtc', 'LS', 'Ramapuram', 'via Valavoor, IIIT Kottayam Gate'),
('valavoor', '08:55', 'KSRTC', 'ksrtc', 'LS', 'Ramapuram', 'via IIIT Kottayam Gate'),
('iiit_kottayam_gate', '09:00', 'KSRTC', 'ksrtc', 'LS', 'Ramapuram', NULL)""")

# Trip 2: St Thomas (Pala -> Nechiphuzhoor -> Ramapuram)
c.execute("""INSERT INTO bus_departures (stop_id, time, operator, type, bus_class, destination, note)
VALUES 
('pala', '20:15', 'St Thomas', 'private', NULL, 'Ramapuram', 'via Nechiphuzhoor'),
('nechiphuzhoor', '20:30', 'St Thomas', 'private', NULL, 'Ramapuram', NULL)""")

conn.commit()
conn.close()
print('Inserted successfully')
