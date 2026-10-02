import sqlite3

conn = sqlite3.connect('transpo.db', timeout=10.0)
c = conn.cursor()

travellers = [
    ('Robin', '+91 94473 74537', 'Traveller', 'Pala', 0, 1),
    ('Sharon Jacob', '+91 97476 47407', 'Traveller', 'Pala', 0, 1),
    ('Roshan Ettan', '+91 75618 31673', 'Traveller (College)', 'IIITK', 0, 1),
    ('Renju Balakrishnan', '+91 94470 24537', 'Traveller', 'Pala', 0, 1),
    ('Vishnu (Pala)', '+91 81578 84590', 'Traveller', 'Pala', 0, 1),
    ('Vijith Kumar', '+91 79070 68106', 'Traveller', 'Pala', 0, 0),
    ('Renju Balakrishnan (Daffodils)', '+91 94469 96363', 'Traveller', 'Pala', 'Also: 94472 63075, 86069 01747', 1),
    ('Akhil M M', '+91 62384 77399', 'Traveller', 'Pala', 0, 1),
    ('Daniel Dani', '+91 85907 27156', 'Traveller', 'Pala', 0, 1),
    ('Spicehut Manakulam', '+91 94470 24537', 'Traveller', 'Manakulam', 0, 1)
]

for t in travellers:
    note = t[4] if isinstance(t[4], str) else ''
    c.execute('INSERT INTO cab_drivers (name, phone, vehicle_type, base_location, notes, has_whatsapp) VALUES (?, ?, ?, ?, ?, ?)', (t[0], t[1], t[2], t[3], note, t[5]))

conn.commit()
conn.close()
print('Added travellers!')
