from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import get_db
from bson import ObjectId

admin_bp = Blueprint("admin", __name__)

def admin_required(fn):
    from functools import wraps
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        identity = get_jwt_identity()
        if not identity.startswith("admin:"):
            return jsonify({"error": "Admin access required"}), 403
        return fn(*args, **kwargs)
    return wrapper

@admin_bp.route("/students", methods=["GET"])
@admin_required
def get_students():
    db = get_db()
    students = list(db.users.find({}, {"password": 0}))
    for s in students:
        s["_id"] = str(s["_id"])
        if "registered_at" in s:
            s["registered_at"] = s["registered_at"].isoformat()
    return jsonify(students), 200

@admin_bp.route("/students/<student_id>", methods=["DELETE"])
@admin_required
def delete_student(student_id):
    db = get_db()
    db.users.delete_one({"_id": ObjectId(student_id)})
    return jsonify({"message": "Student deleted"}), 200

@admin_bp.route("/stats", methods=["GET"])
@admin_required
def get_stats():
    db = get_db()
    return jsonify({
        "total_students": db.users.count_documents({}),
        "total_emergencies": db.emergencies.count_documents({}),
        "unresolved_emergencies": db.emergencies.count_documents({"resolved": False}),
        "total_complaints": db.complaints.count_documents({}),
        "pending_complaints": db.complaints.count_documents({"status": "pending"}),
    }), 200