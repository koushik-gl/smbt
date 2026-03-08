from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

_db = None

def init_db(app):
    global _db
    client = MongoClient(app.config["MONGO_URI"])
    _db = client.get_default_database()
    _create_indexes()
    _ensure_admin()
    app.db = _db
    print("✅ MongoDB Connected!")

def get_db():
    return _db

def _create_indexes():
    _db.users.create_index([("username", ASCENDING)], unique=True)
    _db.emergencies.create_index([("timestamp", DESCENDING)])
    _db.complaints.create_index([("timestamp", DESCENDING)])
    _db.bus_location.create_index([("timestamp", DESCENDING)])

def _ensure_admin():
    from flask_bcrypt import generate_password_hash
    if _db.admins.count_documents({}) == 0:
        _db.admins.insert_one({
            "username": "admin",
            "password": generate_password_hash("admin123").decode("utf-8"),
            "created_at": datetime.utcnow()
        })
        print("✅ Default admin created — username: admin / password: admin123")