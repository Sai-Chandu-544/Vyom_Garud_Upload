# backend/app.py
from flask import Flask, jsonify, Response, request
from flask_cors import CORS
from flask_socketio import SocketIO
from pymavlink import mavutil
import eventlet
import time
import cv2
import numpy as np
import jwt
import bcrypt
from functools import wraps
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, select



SECRET_KEY = "SUPER_SECRET_KEY"   # CHANGE THIS

DB_URL = "mysql+pymysql://root:Mysql%401234@192.168.0.142:3306/drone_app"


engine = create_engine(DB_URL, echo=False)
meta = MetaData()

users_table = Table(
    "users", meta,
    Column("id", Integer, primary_key=True),
    Column("username", String(100), unique=True),
    Column("password_hash", String(255)),
    Column("role", String(20)),
)

conn = engine.connect()




def create_token(username, role):
    payload = {
        "username": username,
        "role": role,
        "exp": time.time() + 3600  # expires in 1 hour
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def verify_token(token):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except Exception:
        return None
    
def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization")
        if not header:
            return jsonify({"error": "No token"}), 401

        token = header.replace("Bearer ", "")
        user = verify_token(token)

        if not user:
            return jsonify({"error": "Invalid token"}), 401

        request.user = user
        return f(*args, **kwargs)
    return wrapper

# ---------------- CONFIG ----------------
MAVLINK_ADDR = "udp:127.0.0.1:14550"

VIDEO_SOURCE = "rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mov"

# ---------------- APP + SOCKET ----------------
app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")

# -------------------------------------------------------------------
# Connect to PX4 (pymavlink) and wait for heartbeat
# -------------------------------------------------------------------
print("Connecting to MAVLINK at", MAVLINK_ADDR)
master = mavutil.mavlink_connection(MAVLINK_ADDR)
print("Waiting for PX4 heartbeat...")
master.wait_heartbeat(timeout=30)
print("PX4 Connection OK. target_system=%s component=%s" % (master.target_system, master.target_component))
# If SITL reports 0, set defaults
if not getattr(master, "target_system", None):
    master.target_system = 1
if not getattr(master, "target_component", None):
    master.target_component = 1
    
    



# ---------------- MAVLINK COMMANDS (safe send + ACK) ----------------
def send_command_and_wait(cmd, params=None, timeout=5):
    if params is None:
        params = [0] * 7
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        cmd,
        0,
        float(params[0]), float(params[1]), float(params[2]),
        float(params[3]), float(params[4]), float(params[5]), float(params[6])
    )
    end = time.time() + timeout
    while time.time() < end:
        msg = master.recv_match(type='COMMAND_ACK', blocking=True, timeout=1)
        if msg and msg.command == cmd:
            ok = (msg.result == mavutil.mavlink.MAV_RESULT_ACCEPTED)
            return ok, msg.to_dict()
    return False, None

def arm_disarm(arm=True):
    return send_command_and_wait(mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, params=[1 if arm else 0, 0,0,0,0,0,0], timeout=6)

def do_takeoff(altitude=5):
    return send_command_and_wait(mavutil.mavlink.MAV_CMD_NAV_TAKEOFF, params=[0,0,0,0,0,0,float(altitude)], timeout=8)

def do_land():
    return send_command_and_wait(mavutil.mavlink.MAV_CMD_NAV_LAND, params=[0,0,0,0,0,0,0], timeout=8)

def do_rtl():
    return send_command_and_wait(mavutil.mavlink.MAV_CMD_NAV_RETURN_TO_LAUNCH, params=[0,0,0,0,0,0,0], timeout=8)

def goto_location(lat, lon, alt=10):
    time_boot_ms = int(time.time() * 1000) & 0xFFFFFFFF
    master.mav.set_position_target_global_int_send(
        time_boot_ms,
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
        0b0000111111111000,   # position only
        int(lat * 1e7),
        int(lon * 1e7),
        float(alt),
        0,0,0,0,0,0,0,0
    )
    # No COMMAND_ACK is available for this message; return sent=True
    return True, None

#

# ---------------- REST ENDPOINTS (control) ----------------
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    print("JSON Received:", data)

    if not data:
        return jsonify({"error": "Missing JSON"}), 400

    username = data.get("username")
    password = data.get("password")

    print("Username:", username)
    print("Password:", password)

    if not username or not password:
        return jsonify({"error": "Empty username or password"}), 400

    exists = conn.execute(
        select(users_table).where(users_table.c.username == username)
    ).fetchone()

    print("Exists?:", exists)

    if exists:
        return jsonify({"error": "User already exists"}), 409

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    conn.execute(
        users_table.insert().values(
            username=username,
            password_hash=hashed,
            role="user"
        )
    )

    return jsonify({"message": "Registered"}), 200




@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Invalid JSON body"}), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Missing username or password"}), 400

    user = conn.execute(
        select(users_table).where(users_table.c.username == username)
    ).fetchone()

    if not user:
        return jsonify({"error": "User not found"}), 404

    if not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
        return jsonify({"error": "Wrong password"}), 401

    token = create_token(username, user.role)
    return jsonify({
        "message": "Login successful",
        "token": token,
        "role": user.role
    }), 200


@app.route("/arm", methods=["POST"])
def arm_endpoint():
    # send command, DO NOT wait for ack
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        1, 0,0,0,0,0,0
    )
    return jsonify({"status": "arm_sent"}), 200


@app.route("/disarm", methods=["POST"])
def disarm_endpoint():
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
        0,
        0, 0,0,0,0,0,0
    )
    return jsonify({"status": "disarm_sent"}), 200


@app.route("/takeoff", methods=["POST"])
def takeoff_endpoint():
    data = request.json or {}
    alt = float(data.get("altitude", 5))
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
        0,
        0,0,0,0,0,0, alt
    )
    return jsonify({"status": "takeoff_sent", "altitude": alt}), 200


@app.route("/land", methods=["POST"])
def land_endpoint():
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_NAV_LAND,
        0,
        0,0,0,0,0,0,0
    )
    return jsonify({"status": "land_sent"}), 200


@app.route("/rtl", methods=["POST"])
def rtl_endpoint():
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_CMD_NAV_RETURN_TO_LAUNCH,
        0,
        0,0,0,0,0,0,0
    )
    return jsonify({"status": "rtl_sent"}), 200


@app.route("/goto", methods=["POST"])
def goto_endpoint():
    data = request.json or {}
    lat = float(data["lat"])
    lon = float(data["lon"])
    alt = float(data.get("alt", 10))

    print(f"GOTO → lat={lat}, lon={lon}, alt={alt}")

    time_boot_ms = int(time.time() * 1000) & 0xFFFFFFFF

    # Send PX4 goto command
    master.mav.set_position_target_global_int_send(
        time_boot_ms,
        master.target_system,
        master.target_component,
        mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
        0b0000111111111000,   # Ignore velocities & accel, use position only
        int(lat * 1e7),       # Latitude
        int(lon * 1e7),       # Longitude
        float(alt),           # Altitude (meters)
        0, 0, 0,              # vx, vy, vz
        0, 0, 0,              # accel
        0, 0                  # yaw/yaw rate
    )

    return jsonify({
        "status": "goto_sent",
        "lat": lat,
        "lon": lon,
        "alt": alt
    }), 200

# ---------------- REAL-TIME TELEMETRY LOOP ----------------
def telemetry_loop():
    print("Telemetry loop started")
    # maintain a state dict to send only updated fields (optional)
    while True:
        # receive any MAVLink message (timeout so we can sleep)
        msg = master.recv_match(blocking=True, timeout=1)
        if msg is None:
            socketio.sleep(0.02)
            continue

        data = {}  # telemetry partial update

        typ = msg.get_type()
        # position
        if typ == "GLOBAL_POSITION_INT":
            data["lat"] = msg.lat / 1e7
            data["lon"] = msg.lon / 1e7
            data["alt"] = msg.relative_alt / 1000.0

        # local velocity (mm/s in some builds) -> treat as m/s if units are m/s
        elif typ == "LOCAL_POSITION_NED":
            vx, vy, vz = getattr(msg, "vx", 0), getattr(msg, "vy", 0), getattr(msg, "vz", 0)
            try:
                data["speed"] = float((vx**2 + vy**2 + vz**2)**0.5)
            except:
                # fallback if values absent
                data["speed"] = 0.0

        # attitude
        elif typ == "ATTITUDE":
            data["roll"] = msg.roll * 57.2958
            data["pitch"] = msg.pitch * 57.2958
            yaw_deg = msg.yaw * 57.2958
            data["yaw"] = yaw_deg
            data["heading"] = yaw_deg % 360.0

        # system status -> battery percent (PX4 SITL often sets this)
        elif typ == "SYS_STATUS":
            # msg.battery_remaining sometimes exists
            if hasattr(msg, "battery_remaining"):
                data["battery"] = getattr(msg, "battery_remaining", None)

        # battery raw voltages
        elif typ == "BATTERY_STATUS":
            v0 = 0
            try:
                v0 = msg.voltages[0]
            except:
                v0 = 0
            if v0 and v0 > 0:
                data["voltage"] = v0 / 1000.0

        # heartbeat -> mode
        elif typ == "HEARTBEAT":
            mode_id = getattr(msg, "custom_mode", 0)
            px4_modes = {1:"MANUAL",2:"ALTCTL",3:"POSCTL",4:"AUTO_MISSION",5:"AUTO_LOITER",6:"AUTO_RTL",7:"AUTO_LAND",8:"OFFBOARD",9:"STABILIZED"}
            data["mode"] = px4_modes.get(mode_id, f"MODE_{mode_id}")

        # GPS info
        elif typ == "GPS_RAW_INT":
            data["gps_fix"] = getattr(msg, "fix_type", None)
            data["satellites"] = getattr(msg, "satellites_visible", None)

        # emit if any data was collected
        if data:
            # debug print (comment out if too chatty)
            # print("EMIT:", data)
            socketio.emit("telemetry", data)

        socketio.sleep(0.02)
        
        
@app.route("/arm", methods=["POST"])
@require_auth
def arm_route():
    # Only logged-in users can arm
    return jsonify({"status": "ARM sent"})





# ---------------- SOCKET.IO connect handlers ----------------
@socketio.on('connect')
def handle_connect():
    print("Client connected")
    socketio.emit('connected', {'status':'ok'})

@socketio.on('disconnect')
def handle_disconnect():
    print("Client disconnected")

# ---------------- START ----------------
if __name__ == "__main__":
    socketio.start_background_task(telemetry_loop)
    socketio.run(app, host="0.0.0.0", port=5000)
