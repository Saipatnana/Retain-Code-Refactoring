from flask import Blueprint, request, jsonify
from .db import get_db
from .utils import hash_password, verify_password
from flask_jwt_extended import create_access_token

user_routes = Blueprint('user_routes', __name__)

@user_routes.route("/")
def home():
    return jsonify({"message": "User Management System"})

@user_routes.route("/users", methods=["GET"])
def get_all_users():
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, name, email FROM users")
        users = cursor.fetchall()
        return jsonify([dict(row) for row in users])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@user_routes.route("/user/<int:user_id>", methods=["GET"])
def get_user(user_id):
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        if user:
            return jsonify(dict(user))
        return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@user_routes.route("/users", methods=["POST"])
def create_user():
    try:
        data = request.get_json()
        name = data.get("name")
        email = data.get("email")
        password = data.get("password")

        if not all([name, email, password]):
            return jsonify({"error": "Missing required fields"}), 400

        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        existing_user = cursor.fetchone()
        if existing_user:
            return jsonify({"error": "User already registered with this email"}), 409

        hashed = hash_password(password)
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed)
        )
        db.commit()

        user_id = cursor.lastrowid
        access_token = create_access_token(identity={"id": user_id, "name": name})

        return jsonify({
            "message": "User created",
            "access_token": access_token,
            "user_id": user_id,
            "name": name
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@user_routes.route("/user/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    try:
        data = request.get_json()
        name = data.get("name")
        email = data.get("email")

        if not all([name, email]):
            return jsonify({"error": "Missing required fields"}), 400

        db = get_db()
        cursor = db.cursor()
        cursor.execute("UPDATE users SET name = ?, email = ? WHERE id = ?", (name, email, user_id))
        db.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "User not found"}), 404

        return jsonify({"message": "User updated"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@user_routes.route("/user/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        db.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "User not found"}), 404

        return jsonify({"message": "User deleted"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@user_routes.route("/search", methods=["GET"])
def search_users():
    try:
        name = request.args.get("name")
        if not name:
            return jsonify({"error": "Please provide a name to search"}), 400

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, name, email FROM users WHERE name LIKE ?", ('%' + name + '%',))
        users = cursor.fetchall()
        return jsonify([dict(row) for row in users])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@user_routes.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        if not all([email, password]):
            return jsonify({"error": "Missing required fields"}), 400

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, name, password FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()

        if user and verify_password(password, user["password"]):
            access_token = create_access_token(identity={"id": user["id"], "name": user["name"]})
            return jsonify({
                "status": "success",
                "access_token": access_token,
                "user_id": user["id"],
                "name": user["name"]
            })

        return jsonify({"status": "failed", "error": "Invalid email or password"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500
