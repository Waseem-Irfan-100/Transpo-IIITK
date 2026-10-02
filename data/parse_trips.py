import json
import re
import sys

def normalize_name(name):
    # Generates the stop_id in the exact same way as the previous script
    norm = re.sub(r'[^a-z0-9]', '_', name.lower().split(' / ')[0])
    if norm.startswith('stop_'):
        return norm
    return "stop_" + norm

def find_subsequence(route_directions, origin_name, dest_name):
    origin_id = normalize_name(origin_name)
    dest_id = normalize_name(dest_name)
    
    for direction_name, stops_list in route_directions.items():
        stop_ids = [normalize_name(s) for s in stops_list]
        try:
            start_idx = stop_ids.index(origin_id)
            end_idx = stop_ids.index(dest_id)
            if start_idx <= end_idx:
                return stop_ids[start_idx:end_idx+1]
        except ValueError:
            pass
    return None

def main():
    try:
        with open('gtfs_buses.json', 'r', encoding='utf-8') as f:
            gtfs = json.load(f)
    except Exception as e:
        print(f"Error loading gtfs_buses.json: {e}")
        return

    routes = {r['id']: r for r in gtfs.get('routes', [])}
    
    trips = []
    stop_times = []

    try:
        with open('raw_trips.txt', 'r', encoding='utf-8') as f:
            raw_lines = f.readlines()
    except Exception as e:
        print(f"Error loading raw_trips.txt: {e}")
        return

    for line in raw_lines:
        line = line.strip()
        if not line or not line.startswith('trip_'):
            continue
            
        # Format: trip_001: route_1 | Koothattukulam → Pala | KSRTC | 06:30 [| Note]
        parts = line.split(' | ')
        if len(parts) < 4:
            continue
            
        trip_route_part = parts[0]
        trip_id, route_id = [x.strip() for x in trip_route_part.split(':')]
        
        orig_dest_part = parts[1]
        origin, dest = [x.strip() for x in orig_dest_part.split('→')]
        
        operator = parts[2].strip()
        time_str = parts[3].strip()
        
        note = parts[4].strip() if len(parts) > 4 else ""
        
        # Add to trips
        trips.append({
            "id": trip_id,
            "route_id": route_id,
            "operator": operator,
            "note": note
        })
        
        # Find stop sequence
        route = routes.get(route_id)
        if not route or 'directions' not in route:
            print(f"Warning: route {route_id} not found or no directions")
            continue
            
        seq = find_subsequence(route['directions'], origin, dest)
        if seq:
            for i, stop_id in enumerate(seq):
                if i == 0:
                    arr = time_str
                    dep = time_str
                else:
                    arr = ""
                    dep = ""
                    
                stop_times.append({
                    "trip_id": trip_id,
                    "stop_id": stop_id,
                    "arrival_time": arr,
                    "departure_time": dep
                })
        else:
            print(f"Warning: Could not find valid sequence for {origin} -> {dest} on route {route_id}")

    gtfs['trips'] = trips
    gtfs['stop_times'] = stop_times

    with open('gtfs_buses.json', 'w', encoding='utf-8') as f:
        json.dump(gtfs, f, indent=2)

    print(f"Successfully processed {len(trips)} trips and {len(stop_times)} stop_times.")

if __name__ == "__main__":
    main()
