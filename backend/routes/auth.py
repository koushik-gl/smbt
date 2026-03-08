from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from flask_bcrypt import generate_password_hash, check_password_hash
from datetime import datetime
from db import get_db
import re

auth_bp = Blueprint("auth", __name__)

def sanitize(text):
    return re.sub(r'[<>"\']', '', str(text)).strip()

@auth_bp.route("/register", methods=["POST"])
def register():
    db = get_db()
    data = request.get_json()

    username = sanitize(data.get("username", ""))
    password = data.get("password", "")
    stop = sanitize(data.get("stop", ""))
    department = sanitize(data.get("department", ""))
    year = sanitize(data.get("year", ""))
    regno = sanitize(data.get("regno", ""))

    if not all([username, password, stop, department, year]):
        return jsonify({"error": "All fields are required"}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    if db.users.find_one({"username": username}):
        return jsonify({"error": "Username already exists"}), 409

    hashed = generate_password_hash(password).decode("utf-8")
    db.users.insert_one({
        "username": username,
        "password": hashed,
        "stop": stop,
        "department": department,
        "year": year,
        "regno": regno,
        "registered_at": datetime.utcnow()
    })

    return jsonify({"message": "Registration successful"}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    db = get_db()
    data = request.get_json()

    username = sanitize(data.get("username", ""))
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    user = db.users.find_one({"username": username})
    if not user or not check_password_hash(user["password"], password):
        return jsonify({"error": "Invalid username or password"}), 401

    token = create_access_token(identity=username)
    return jsonify({
        "token": token,
        "username": username,
        "stop": user["stop"],
        "department": user["department"],
        "year": user["year"]
    }), 200


@auth_bp.route("/admin-login", methods=["POST"])
def admin_login():
    db = get_db()
    data = request.get_json()

    username = sanitize(data.get("username", ""))
    password = data.get("password", "")

    admin = db.admins.find_one({"username": username})
    if not admin or not check_password_hash(admin["password"], password):
        return jsonify({"error": "Invalid admin credentials"}), 401

    token = create_access_token(identity=f"admin:{username}")
    return jsonify({"token": token, "username": username}), 200