import requests
import time
import math

SERVER = "http://localhost:5000"
API_KEY = "gps-secret-key-bus001"

# Bus route coordinates — Coimbatore area
# Edit these to match your actual bus route stops
ROUTE = [
    {"lat": 11.0168, "lng": 76.9558},  # Gandhipuram
    {"lat": 11.0150, "lng": 76.9580},
    {"lat": 11.0130, "lng": 76.9610},
    {"lat": 11.0100, "lng": 76.9629},  # RS Puram
    {"lat": 11.0120, "lng": 76.9680},
    {"lat": 11.0160, "lng": 76.9700},
    {"lat": 11.0204, "lng": 76.9756},  # Hopes College
    {"lat": 11.0230, "lng": 76.9850},
    {"lat": 11.0260, "lng": 76.9980},
    {"lat": 11.0274, "lng": 77.0198},  # Peelamedu
    {"lat": 11.0240, "lng": 77.0150},
    {"lat": 11.0200, "lng": 77.0100},
    {"lat": 11.0100, "lng": 77.0150},
    {"lat": 10.9946, "lng": 77.0238},  # Singanallur
    {"lat": 10.9980, "lng": 77.0100},
    {"lat": 11.0020, "lng": 76.9900},
    {"lat": 11.0050, "lng": 76.9700},
    {"lat": 11.0168, "lng": 76.9558},  # Back to start
]

def calculate_speed(p1, p2, time_sec=5):
    # Simple distance calculation
    dlat = (p2["lat"] - p1["lat"]) * 111000
    dlng = (p2["lng"] - p1["lng"]) * 111000 * math.cos(math.radians(p1["lat"]))
    distance_m = math.sqrt(dlat**2 + dlng**2)
    speed_ms = distance_m / time_sec
    speed_kmh = speed_ms * 3.6
    return round(min(speed_kmh, 60), 1)  # cap at 60 km/h

def send_gps(lat, lng, speed):
    try:
        res = requests.post(
            f"{SERVER}/api/gps/update",
            json={"lat": lat, "lng": lng, "speed": speed},
            headers={
                "Content-Type": "application/json",
                "X-GPS-Key": API_KEY
            }
        )
        print(f"GPS sent → lat:{lat:.4f} lng:{lng:.4f} speed:{speed} km/h | {res.status_code}")
    except Exception as e:
        print(f"Error: {e}")

print("Bus GPS Simulator Started!")
print("Open student app and watch the bus move on the map")
print("Press Ctrl+C to stop\n")

step = 0
while True:
    current = ROUTE[step % len(ROUTE)]
    next_point = ROUTE[(step + 1) % len(ROUTE)]
    speed = calculate_speed(current, next_point)

    # Interpolate 5 points between each stop for smooth movement
    for i in range(5):
        t = i / 5
        lat = current["lat"] + (next_point["lat"] - current["lat"]) * t
        lng = current["lng"] + (next_point["lng"] - current["lng"]) * t
        send_gps(lat, lng, speed)
        time.sleep(2)

    step += 1
