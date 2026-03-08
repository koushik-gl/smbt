from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from db import get_db
from bson import ObjectId

emergency_bp = Blueprint("emergency", __name__)

@emergency_bp.route("", methods=["POST"])
@jwt_required()
def submit_emergency():
    db = get_db()
    username = get_jwt_identity()
    data = request.get_json()

    emergency_type = data.get("type", "other")
    description = data.get("description", "")

    if emergency_type not in ["accident", "breakdown", "puncture", "other"]:
        return jsonify({"error": "Invalid emergency type"}), 400

    record = {
        "username": username,
        "type": emergency_type,
        "description": description,
        "timestamp": datetime.utcnow(),
        "resolved": False
    }
    db.emergencies.insert_one(record)

    from app import socketio
    socketio.emit("new_emergency", {
        "username": username,
        "type": emergency_type,
        "description": description,
        "timestamp": datetime.utcnow().isoformat()
    })

    return jsonify({"message": "Emergency alert sent"}), 201


@emergency_bp.route("", methods=["GET"])
@jwt_required()
def get_emergencies():
    db = get_db()
    items = list(db.emergencies.find().sort("timestamp", -1).limit(50))
    for item in items:
        item["_id"] = str(item["_id"])
        item["timestamp"] = item["timestamp"].isoformat()
    return jsonify(items), 200


@emergency_bp.route("/<emergency_id>/resolve", methods=["PATCH"])
@jwt_required()
def resolve_emergency(emergency_id):
    db = get_db()
    db.emergencies.update_one(
        {"_id": ObjectId(emergency_id)},
        {"$set": {"resolved": True, "resolved_at": datetime.utcnow()}}
    )
    return jsonify({"message": "Marked as resolved"}), 200