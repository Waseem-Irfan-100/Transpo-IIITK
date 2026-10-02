import sqlite3

def add_dep(c, stop_id, time, operator, type_, bus_class, dest, note=""):
    c.execute("""
        INSERT INTO bus_departures (stop_id, time, operator, type, bus_class, destination, note)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (stop_id, time, operator, type_, bus_class, dest, note))

def main():
    conn = sqlite3.connect('transpo_edit.db', timeout=10.0)
    c = conn.cursor()

    # 1. 07:05 AM Private St Thomas (via Pala -> Kottayam)
    add_dep(c, 'koothattukulam', '06:30', 'St Thomas', 'private', None, 'Kottayam', 'via Ramapuram, Nechiphuzhoor, Pala')
    add_dep(c, 'ramapuram', '06:50', 'St Thomas', 'private', None, 'Kottayam', 'via Nechiphuzhoor, Pala')
    add_dep(c, 'nechiphuzhoor', '07:05', 'St Thomas', 'private', None, 'Kottayam', 'via Pala')
    add_dep(c, 'pala', '07:20', 'St Thomas', 'private', None, 'Kottayam', '')

    # 2. 5:10 am KSRTC FP Thrissur, Aanakkatti
    add_dep(c, 'pala', '05:00', 'KSRTC', 'ksrtc', 'FP', 'Aanakkatti', 'via Thrissur, Palakkad, Mannarkkad')
    add_dep(c, 'nechiphuzhoor', '05:10', 'KSRTC', 'ksrtc', 'FP', 'Aanakkatti', 'via Thrissur, Palakkad, Mannarkkad')
    add_dep(c, 'ramapuram', '05:20', 'KSRTC', 'ksrtc', 'FP', 'Aanakkatti', 'via Thrissur, Palakkad, Mannarkkad')
    add_dep(c, 'koothattukulam', '05:40', 'KSRTC', 'ksrtc', 'FP', 'Aanakkatti', 'via Muvattupuzha, Thrissur')

    # 3. 5:50 am KSRTC FP Thrissur, Kozhikode
    add_dep(c, 'ponkunnam', '05:15', 'KSRTC', 'ksrtc', 'FP', 'Kozhikode', 'via Pala, Thrissur')
    add_dep(c, 'pala', '05:40', 'KSRTC', 'ksrtc', 'FP', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'nechiphuzhoor', '05:50', 'KSRTC', 'ksrtc', 'FP', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'ramapuram', '06:00', 'KSRTC', 'ksrtc', 'FP', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'koothattukulam', '06:25', 'KSRTC', 'ksrtc', 'FP', 'Kozhikode', 'via Muvattupuzha, Thrissur')

    # 4. 7:20 am KSRTC SF Thrissur, Kozhikode, Sultan Bathery
    add_dep(c, 'ponkunnam', '06:45', 'KSRTC', 'ksrtc', 'SF', 'Sultan Bathery', 'via Pala, Thrissur, Kozhikode')
    add_dep(c, 'pala', '07:10', 'KSRTC', 'ksrtc', 'SF', 'Sultan Bathery', 'via Thrissur, Kozhikode')
    add_dep(c, 'nechiphuzhoor', '07:20', 'KSRTC', 'ksrtc', 'SF', 'Sultan Bathery', 'via Thrissur, Kozhikode')
    add_dep(c, 'ramapuram', '07:30', 'KSRTC', 'ksrtc', 'SF', 'Sultan Bathery', 'via Thrissur, Kozhikode')
    add_dep(c, 'koothattukulam', '07:55', 'KSRTC', 'ksrtc', 'SF', 'Sultan Bathery', 'via Muvattupuzha, Thrissur')

    # 5. 8:10 am KSRTC SF Thrissur, Kozhikode
    add_dep(c, 'ponkunnam', '07:35', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Pala, Thrissur')
    add_dep(c, 'pala', '08:00', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'nechiphuzhoor', '08:10', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'ramapuram', '08:20', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'koothattukulam', '08:45', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Muvattupuzha, Thrissur')

    # 6. 3:55 pm KSRTC FP Thrissur, Palakkad, Mannarkkad (15:55 at Nechi)
    add_dep(c, 'pala', '15:45', 'KSRTC', 'ksrtc', 'FP', 'Mannarkkad', 'via Thrissur, Palakkad')
    add_dep(c, 'nechiphuzhoor', '15:55', 'KSRTC', 'ksrtc', 'FP', 'Mannarkkad', 'via Thrissur, Palakkad')
    add_dep(c, 'ramapuram', '16:05', 'KSRTC', 'ksrtc', 'FP', 'Mannarkkad', 'via Thrissur, Palakkad')
    add_dep(c, 'koothattukulam', '16:25', 'KSRTC', 'ksrtc', 'FP', 'Mannarkkad', 'via Muvattupuzha, Thrissur')

    # 7. 4:20 pm KSRTC SF Kozhikode, Perikkalloor (16:20 at Nechi)
    add_dep(c, 'ponkunnam', '15:40', 'KSRTC', 'ksrtc', 'SF', 'Perikkalloor', 'via Pala, Thrissur, Kozhikode')
    add_dep(c, 'pala', '16:10', 'KSRTC', 'ksrtc', 'SF', 'Perikkalloor', 'via Thrissur, Kozhikode, Sultan Bathery')
    add_dep(c, 'nechiphuzhoor', '16:20', 'KSRTC', 'ksrtc', 'SF', 'Perikkalloor', 'via Thrissur, Kozhikode, Sultan Bathery')
    add_dep(c, 'ramapuram', '16:30', 'KSRTC', 'ksrtc', 'SF', 'Perikkalloor', 'via Thrissur, Kozhikode')
    add_dep(c, 'koothattukulam', '16:45', 'KSRTC', 'ksrtc', 'SF', 'Perikkalloor', 'via Muvattupuzha, Thrissur')

    # 8. 6:35 pm KSRTC SF Thrissur, Kozhikode (18:35 at Nechi)
    add_dep(c, 'ponkunnam', '17:55', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Pala, Thrissur')
    add_dep(c, 'pala', '18:25', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'nechiphuzhoor', '18:35', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'ramapuram', '18:45', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Thrissur')
    add_dep(c, 'koothattukulam', '19:00', 'KSRTC', 'ksrtc', 'SF', 'Kozhikode', 'via Muvattupuzha, Thrissur')

    # 9. 3:55pm bus via Thodupuzha (Pala at 15:30)
    add_dep(c, 'pala', '15:30', 'KSRTC', 'ksrtc', 'FP', 'Kozhikode', 'via Thodupuzha, Thrissur')
    
    conn.commit()
    conn.close()
    print("Done")

if __name__ == '__main__':
    main()
