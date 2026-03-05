import json
import math
from datetime import datetime, timedelta

# Function to calculate distance using Haversine formula
def haversine(coord1, coord2):
    R = 6371  # Earth radius in kilometers
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# Waypoints
waypoints = [(45.3225, -75.6692), (44.245, -76.508611), (43.677223, -79.630556)]
waypoint_data = []
average_speed_kts = 100  # Average speed in knots
average_speed_kph = average_speed_kts * 1.852  # Convert to km/h

# Calculate main waypoints and high-resolution data
for i in range(len(waypoints)-1):
    start = waypoints[i]
    end = waypoints[i+1]
    distance = haversine(start, end)
    time_seconds = (distance / average_speed_kph) * 3600  # time to cover distance at average speed
    main_waypoint = {
        'id': i,
        'start_location': start,
        'end_location': end,
        'distance_km': distance,
        'time_hours': time_seconds / 3600,
        'high_res_coordinates': []
    }
    # Generate main waypoints every minute (1 minute = 60 seconds)
    num_intervals = max(1, int(time_seconds // 60))
    for n in range(num_intervals + 1):
        waypoint_time = n * 60  # in seconds
        fraction = waypoint_time / time_seconds
        lat = start[0] + (end[0] - start[0]) * fraction
        lon = start[1] + (end[1] - start[1]) * fraction
        high_res_data = []
        for t in range(int(waypoint_time), int(waypoint_time + 60)):  # 1 minute at 1 second intervals
            sec_fraction = (t - waypoint_time) / 60
            inner_lat = lat + (end[0] - start[0]) * sec_fraction
            inner_lon = lon + (end[1] - start[1]) * sec_fraction
            high_res_data.append({'time': (datetime.utcnow() + timedelta(seconds=t)).isoformat() + 'Z', 'location': (inner_lat, inner_lon)})
        main_waypoint['high_res_coordinates'].append({
            'time': (datetime.utcnow() + timedelta(seconds=waypoint_time)).isoformat() + 'Z',
            'location': (lat, lon),
            'high_res_data': high_res_data
        })
    waypoint_data.append(main_waypoint)

# Save the data to GeoJSON format
geojson_output = {
    'type': 'FeatureCollection',
    'features': []
}

for waypoint in waypoint_data:
    feature = {
        'type': 'Feature',
        'properties': {
            'id': waypoint['id'],
            'start_location': waypoint['start_location'],
            'end_location': waypoint['end_location'],
            'distance_km': waypoint['distance_km'],
            'time_hours': waypoint['time_hours'],
            'number_of_high_res_points': len(waypoint['high_res_coordinates'])
        },
        'geometry': {
            'type': 'Point',
            'coordinates': waypoint['start_location']
        },
        'high_res_coordinates': waypoint['high_res_coordinates']
    }
    geojson_output['features'].append(feature)

# Write GeoJSON data to a file
with open('flight_route.geojson', 'w') as geojson_file:
    json.dump(geojson_output, geojson_file, indent=4)