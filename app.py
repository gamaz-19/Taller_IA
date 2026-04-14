from flask import Flask, request, jsonify, render_template
import json
from datetime import datetime
import os
import uuid

app = Flask(__name__)

# -------------------------
# UTILIDADES JSON
# -------------------------
def read_json(path):
    if not os.path.exists(path):
        return []
    with open(path, 'r') as f:
        return json.load(f)

def write_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)

# -------------------------
# AUTH
# -------------------------
def get_user(user_id):
    users = read_json("data/users.json")
    return next((u for u in users if u["id"] == user_id), None)
    
def get_user(identifier):
    users = read_json("data/users.json")
    return next(
        (u for u in users if u["id"] == identifier or u["nombre"].lower() == identifier.lower()),
        None
    )

    
def get_permissions(role):
    roles = read_json("data/permissions.json")
    role_data = next((r for r in roles if r["rol"] == role), None)
    return role_data["permisos"] if role_data else []

def check_permission(user_id, action):
    user = get_user(user_id)
    if not user:
        return False, "Usuario no existe"

    if action not in get_permissions(user["rol"]):
        return False, "No autorizado"

    return True, user

# -------------------------
# VISTA
# -------------------------
@app.route("/")
def home():
    return render_template("index.html")

# -------------------------
# LOGIN
# -------------------------
@app.route("/login", methods=["POST"])
def login():
    user_id = request.json.get("user_id")
    user = get_user(user_id)

    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    return jsonify({"user": user})

# -------------------------
# CREAR SESIÓN
# -------------------------
@app.route("/sessions", methods=["POST"])
def create_session():
    data = request.json
    user_id = data.get("user_id")
    computer_id = data.get("computer_id")

    ok, result = check_permission(user_id, "crear_sesion")
    if not ok:
        return jsonify({"error": result}), 403

    sessions = read_json("data/sessions.json")

    # evitar duplicados
    if any(s["user_id"] == user_id and s["estado"] == "activa" for s in sessions):
        return jsonify({"error": "Ya tiene sesión activa"}), 400

    new_session = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "computer_id": computer_id,
        "hora_inicio": datetime.now().isoformat(),
        "hora_fin": None,
        "duracion_minutos": None,
        "estado": "activa"
    }

    sessions.append(new_session)
    write_json("data/sessions.json", sessions)

    return jsonify(new_session), 201

# -------------------------
# FINALIZAR SESIÓN
# -------------------------
@app.route("/sessions/<session_id>/end", methods=["PUT"])
def end_session(session_id):
    user_id = request.json.get("user_id")

    ok, result = check_permission(user_id, "finalizar_sesion")
    if not ok:
        return jsonify({"error": result}), 403

    sessions = read_json("data/sessions.json")
    session = next((s for s in sessions if s["id"] == session_id), None)

    if not session:
        return jsonify({"error": "Sesión no encontrada"}), 404

    if session["estado"] == "finalizada":
        return jsonify({"error": "Ya finalizada"}), 400

    end = datetime.now()
    start = datetime.fromisoformat(session["hora_inicio"])
    duration = int((end - start).total_seconds() / 60)

    session["hora_fin"] = end.isoformat()
    session["duracion_minutos"] = duration
    session["estado"] = "finalizada"

    write_json("data/sessions.json", sessions)

    return jsonify(session)

# -------------------------
# LISTAR SESIONES
# -------------------------
@app.route("/sessions", methods=["GET"])
def list_sessions():
    user_id = request.args.get("user_id")

    ok, result = check_permission(user_id, "ver_sesiones")
    if not ok:
        return jsonify({"error": result}), 403

    sessions = read_json("data/sessions.json")
    return jsonify(sessions)

if __name__ == "__main__":
    app.run(debug=True)