import json
import re

markdown_data = """
|  1 | **Koothattukulam**           |   9.8500 |   76.5833 | Town / major origin                     |
|  2 | **Piravom**                  |   9.8667 |   76.5000 | Town                                    |
|  3 | **Elanji**                   |   9.8350 |   76.5381 | Village                                 |
|  4 | **Monippally**               |   9.8064 |   76.5753 | Locality                                |
|  5 | **Uzhavoor**                 |   9.7992 |   76.5993 | Town / locality                         |
|  6 | **Valavoor**                 |   9.7493 |   76.6440 | Village                                 |
|  7 | **IIIT Kottayam**            |   9.7548 |   76.6501 | Campus / bus stop area                  |
|  8 | **Nechiphuzhoor**             |   9.7525 |   76.6613 | Village / bus point                     |
|  9 | **Ramapuram**                |   9.7964 |   76.6600 | Town                                    |
| 10 | **Pala**                     |   9.7000 |   76.7000 | Town                                    |
| 11 | **Bharananganam**            |   9.7000 |   76.7278 | Village                                 |
| 12 | **Erattupetta**              |   9.6880 |   76.7798 | Town                                    |
| 13 | **Kanjirappally**            |   9.5500 |   76.7833 | Town                                    |
| 14 | **Erumeli**                  |   9.4711 |   76.7650 | Town                                    |
| 15 | **Ranni**                    |   9.3800 |   76.8100 | Town                                    |
| 16 | **Thulappally / Thulapally** |   9.4137 |   76.9612 | Village                                 |
| 17 | **Mundakayam**               |   9.5343 |   76.8894 | Town                                    |
| 18 | **Ponkunnam**                |   9.5600 |   76.7500 | Town                                    |
| 19 | **Vagamon**                  |   9.6862 |   76.9052 | Hill station                            |
| 20 | **Kattappana**               |   9.7542 |   77.1158 | Town                                    |
| 21 | **Kumily**                   |   9.6068 |   77.1671 | Town                                    |
| 22 | **Thekkady**                 |   9.5805 |   77.1811 | Tourist locality                        |
| 23 | **Thodupuzha**               |   9.8977 |   76.7134 | Town                                    |
| 24 | **Adimali**                  |  10.0144 |   76.9555 | Town                                    |
| 25 | **Kallar (Munnar area)**     |  10.033 |   76.967 | Locality                                |
| 26 | **Munnar**                   |  10.0892 |   77.0597 | Town                                    |
| 27 | **Ettumanoor**               |   9.6700 |   76.5700 | Town                                    |
| 28 | **Kottayam**                 |   9.5917 |   76.5222 | City                                    |
| 29 | **Vaikom**                   |   9.7498 |   76.3926 | Town                                    |
| 30 | **Ernakulam**                |  9.9816 |  76.2999 | City                                    |
| 31 | **Vyttila**                  |  9.9677 |  76.3180 | Major junction                          |
| 32 | **Thrissur**                 |  10.5271 |   76.2144 | City                                    |
| 33 | **Guruvayur**                |  10.5950 |   76.0364 | Town                                    |
| 34 | **Palakkad**                 |  10.7652 |   76.6550 | City                                    |
| 35 | **Kozhikode**                |  11.2480 |   75.7804 | City                                    |
| 36 | **Kannur**                   |  11.8700 |   75.3700 | City                                    |
| 37 | **Pathanamthitta**           |   9.2647 |   76.7864 | Town                                    |
| 38 | **Seethathode**              |    9.38 |    77.00 | Village                                 |
| 39 | **DC Road**                  |        9.7378345 |      76.8747993    | Route/road reference, not a single town |
"""

stops = []
for line in markdown_data.strip().split('\n'):
    if not line.startswith('|') or 'Latitude' in line: continue
    parts = [p.strip() for p in line.split('|')]
    if len(parts) >= 5:
        idx = parts[1]
        name = parts[2].replace('**', '')
        lat = parts[3].replace('~', '')
        lon = parts[4].replace('~', '')
        # Generate ID from name
        stop_id = "stop_" + re.sub(r'[^a-z0-9]', '_', name.lower().split(' / ')[0])
        
        stops.append({
            "id": stop_id,
            "name": name,
            "lat": float(lat),
            "lon": float(lon)
        })

with open('gtfs_buses.json', 'r', encoding='utf-8-sig') as f:
    data = json.load(f)

data['stops'] = stops

with open('gtfs_buses.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2)

print("Added stops to gtfs_buses.json!")
