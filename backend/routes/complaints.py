from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from db import get_db
from bson import ObjectId
import re

complaints_bp = Blueprint("complaints", __name__)

def sanitize(text):
    return re.sub(r'[<>"\']', '', str(text)).strip()

@complaints_bp.route("", methods=["POST"])
@jwt_required()
def submit_complaint():
    db = get_db()
    username = get_jwt_identity()
    data = request.get_json()

    message = sanitize(data.get("message", ""))
    if not message:
        return jsonify({"error": "Message is required"}), 400

    db.complaints.insert_one({
        "username": username,
        "message": message,
        "timestamp": datetime.utcnow(),
        "status": "pending"
    })
    return jsonify({"message": "Complaint submitted"}), 201


@complaints_bp.route("", methods=["GET"])
@jwt_required()
def get_complaints():
    db = get_db()
    items = list(db.complaints.find().sort("timestamp", -1).limit(50))
    for item in items:
        item["_id"] = str(item["_id"])
        item["timestamp"] = item["timestamp"].isoformat()
    return jsonify(items), 200


@complaints_bp.route("/<complaint_id>/status", methods=["PATCH"])
@jwt_required()
def update_status(complaint_id):
    db = get_db()
    data = request.get_json()
    status = data.get("status", "resolved")
    db.complaints.update_one(
        {"_id": ObjectId(complaint_id)},
        {"$set": {"status": status}}
    )
    return jsonify({"message": "Status updated"}), 200