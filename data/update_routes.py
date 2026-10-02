import json

routes_json = """
[
  {
    "id": "route_1",
    "name": "Koothattukulam ↔ Pala via Ramapuram",
    "bidirectional": true,
    "directions": {
      "koothattukulam_to_pala": [
        "Koothattukulam",
        "Ramapuram",
        "Nechiphuzhoor",
        "Pala"
      ],
      "pala_to_koothattukulam": [
        "Pala",
        "Nechiphuzhoor",
        "Ramapuram",
        "Koothattukulam"
      ]
    }
  },
  {
    "id": "route_2",
    "name": "Koothattukulam ↔ Pala via Uzhavoor",
    "bidirectional": true,
    "directions": {
      "koothattukulam_to_pala": [
        "Koothattukulam",
        "Uzhavoor",
        "Valavoor",
        "Pala"
      ],
      "pala_to_koothattukulam": [
        "Pala",
        "Valavoor",
        "Uzhavoor",
        "Koothattukulam"
      ]
    }
  },
  {
    "id": "route_3",
    "name": "Ernakulam ↔ Erumeli via Nechiphuzhoor",
    "bidirectional": true,
    "directions": {
      "ernakulam_to_erumeli": [
        "Ernakulam",
        "Piravom",
        "Koothattukulam",
        "Ramapuram",
        "Nechiphuzhoor",
        "Pala",
        "Bharananganam",
        "Erattupetta",
        "Kanjirapally",
        "Erumeli"
      ],
      "erumeli_to_ernakulam": [
        "Erumeli",
        "Kanjirapally",
        "Erattupetta",
        "Bharananganam",
        "Pala",
        "Nechiphuzhoor",
        "Ramapuram",
        "Koothattukulam",
        "Piravom",
        "Ernakulam"
      ]
    }
  },
  {
    "id": "route_4",
    "name": "Ernakulam ↔ Pala via Uzhavoor",
    "bidirectional": true,
    "directions": {
      "ernakulam_to_pala": [
        "Ernakulam",
        "Piravom",
        "Elanji",
        "Monippally",
        "Uzhavoor",
        "Valavoor",
        "Pala"
      ],
      "pala_to_ernakulam": [
        "Pala",
        "Valavoor",
        "Uzhavoor",
        "Monippally",
        "Elanji",
        "Piravom",
        "Ernakulam"
      ]
    }
  },
  {
    "id": "route_5",
    "name": "Pala ↔ Vagamon",
    "bidirectional": true,
    "directions": {
      "pala_to_vagamon": [
        "Pala",
        "Bharananganam",
        "Erattupetta",
        "Vagamon"
      ],
      "vagamon_to_pala": [
        "Vagamon",
        "Erattupetta",
        "Bharananganam",
        "Pala"
      ]
    }
  },
  {
    "id": "route_6",
    "name": "Pala ↔ Ranni via Erumeli",
    "bidirectional": true,
    "directions": {
      "pala_to_ranni": [
        "Pala",
        "Bharananganam",
        "Erattupetta",
        "Kanjirapally",
        "Erumeli",
        "Ranni"
      ],
      "ranni_to_pala": [
        "Ranni",
        "Erumeli",
        "Kanjirapally",
        "Erattupetta",
        "Bharananganam",
        "Pala"
      ]
    }
  },
  {
    "id": "route_7",
    "name": "Pala ↔ Munnar",
    "bidirectional": true,
    "directions": {
      "pala_to_munnar": [
        "Pala",
        "Thodupuzha",
        "Adimali",
        "Kallar",
        "Munnar"
      ],
      "munnar_to_pala": [
        "Munnar",
        "Kallar",
        "Adimali",
        "Thodupuzha",
        "Pala"
      ]
    }
  },
  {
    "id": "route_8",
    "name": "Pala ↔ Kottayam",
    "bidirectional": true,
    "directions": {
      "pala_to_kottayam": [
        "Pala",
        "Ettumanoor",
        "Kottayam"
      ],
      "kottayam_to_pala": [
        "Kottayam",
        "Ettumanoor",
        "Pala"
      ]
    }
  },
  {
    "id": "route_9",
    "name": "Pala → DC Road via Vagamon",
    "bidirectional": false,
    "operator": "KSRTC",
    "directions": {
      "pala_to_dc_road": [
        "Pala",
        "Erattupetta",
        "Vagamon",
        "DC Road"
      ]
    }
  }
]
"""
routes_data = json.loads(routes_json)

with open('gtfs_buses.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

data['routes'] = routes_data

with open('gtfs_buses.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2)

print("Added routes to gtfs_buses.json!")
