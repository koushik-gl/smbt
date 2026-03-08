from flask import Flask, jsonify
from flask_socketio import SocketIO
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from datetime import timedelta
import os
from dotenv import load_dotenv
from db import init_db

load_dotenv()

app = Flask(__name__)

# ── Config ──────────────────────────────────────────────
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=12)
app.config["MONGO_URI"] = os.getenv("MONGO_URI")

# ── Extensions ───────────────────────────────────────────
CORS(app, resources={r"/api/*": {"origins": "*"}})
bcrypt = Bcrypt(app)
jwt = JWTManager(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")
limiter = Limiter(get_remote_address, app=app, default_limits=["200 per day"])

# ── Database ─────────────────────────────────────────────
init_db(app)

# ── Blueprints ───────────────────────────────────────────
from routes.auth import auth_bp
from routes.bus import bus_bp
from routes.emergency import emergency_bp
from routes.complaints import complaints_bp
from routes.admin import admin_bp
from routes.gps import gps_bp

app.register_blueprint(auth_bp,       url_prefix="/api/auth")
app.register_blueprint(bus_bp,        url_prefix="/api/bus")
app.register_blueprint(emergency_bp,  url_prefix="/api/emergency")
app.register_blueprint(complaints_bp, url_prefix="/api/complaints")
app.register_blueprint(admin_bp,      url_prefix="/api/admin")
app.register_blueprint(gps_bp,        url_prefix="/api/gps")

# ── WebSockets ───────────────────────────────────────────
from sockets import register_socket_events
register_socket_events(socketio)

# ── Health Check ─────────────────────────────────────────
@app.route("/")
def index():
    return jsonify({"status": "Smart Bus Server Running ✅"})

if __name__ == "__main__":
    print("🚌 Smart Bus Server Starting...")
    print("📡 WebSocket enabled")
    print("🌐 Open http://localhost:5000")
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)