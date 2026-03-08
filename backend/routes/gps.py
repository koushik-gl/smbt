from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
from db import get_db
import os

gps_bp = Blueprint("gps", __name__)

bus_state = {
    "lat": None,
    "lng": None,
    "speed": 0,
    "heading": 0,
    "status": "Stopped",
    "last_update": None
}

@gps_bp.route("/update", methods=["POST"])
def update_gps():
    api_key = request.headers.get("X-GPS-Key")
    if api_key != os.getenv("GPS_API_KEY"):
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json()
    lat = data.get("lat")
    lng = data.get("lng")
    speed = data.get("speed", 0)
    heading = data.get("heading", 0)

    if lat is None or lng is None:
        return jsonify({"error": "lat and lng required"}), 400

    if speed > 5:
        status = "Moving"
    elif speed > 1:
        status = "Slow"
    else:
        status = "Stopped"

    bus_state.update({
        "lat": lat, "lng": lng,
        "speed": round(speed, 1),
        "heading": heading,
        "status": status,
        "last_update": datetime.utcnow().isoformat()
    })

    db = get_db()
    db.bus_location.insert_one({
        "lat": lat, "lng": lng,
        "speed": speed, "heading": heading,
        "status": status,
        "timestamp": datetime.utcnow()
    })

    from app import socketio
    socketio.emit("bus_location", bus_state)

    return jsonify({"message": "GPS updated"}), 200


@gps_bp.route("/current", methods=["GET"])
def get_current():
    return jsonify(bus_state), 200