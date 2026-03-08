from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from math import radians, sin, cos, sqrt, atan2
from routes.gps import bus_state

bus_bp = Blueprint("bus", __name__)

BUS_STOPS = {
    "Gandhipuram":  {"lat": 11.0168, "lng": 76.9558},
    "RS Puram":     {"lat": 11.0038, "lng": 76.9629},
    "Peelamedu":    {"lat": 11.0274, "lng": 77.0198},
    "Singanallur":  {"lat": 10.9946, "lng": 77.0238},
    "Hopes College":{"lat": 11.0204, "lng": 76.9756},
    "Ukkadam":      {"lat": 10.9893, "lng": 76.9628},
    "Saibaba Colony":{"lat": 11.0281, "lng": 76.9680},
}

def haversine(lat1, lng1, lat2, lng2):
    R = 6371
    lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlng/2)**2
    return R * 2 * atan2(sqrt(a), sqrt(1-a))

@bus_bp.route("/location", methods=["GET"])
@jwt_required()
def get_location():
    return jsonify(bus_state), 200

@bus_bp.route("/stops", methods=["GET"])
@jwt_required()
def get_stops():
    return jsonify(list(BUS_STOPS.keys())), 200

@bus_bp.route("/eta", methods=["GET"])
@jwt_required()
def get_eta():
    stop_name = request.args.get("stop")
    if not stop_name or stop_name not in BUS_STOPS:
        return jsonify({"error": "Invalid stop"}), 400

    if bus_state["lat"] is None:
        return jsonify({"eta": None, "message": "Bus location not available"}), 200

    stop = BUS_STOPS[stop_name]
    distance = haversine(bus_state["lat"], bus_state["lng"], stop["lat"], stop["lng"])
    speed = bus_state["speed"]

    if speed < 2:
        return jsonify({"eta": None, "message": "Bus is stopped", "distance_km": round(distance, 2)}), 200

    road_distance = distance * 1.2
    eta_minutes = (road_distance / speed) * 60

    return jsonify({
        "eta": round(eta_minutes),
        "distance_km": round(distance, 2),
        "speed": speed,
        "status": bus_state["status"],
        "message": f"Bus arriving in {round(eta_minutes)} minutes"
    }), 200