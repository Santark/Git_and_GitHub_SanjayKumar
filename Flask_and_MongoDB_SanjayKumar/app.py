
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)

# MongoDB configuration
MONGO_URI = os.getenv("MONGO_URI", "")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "flask_assignment")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "submissions")


@app.route("/")
def index():
    return render_template("index.html")


# To-Do frontend page
@app.route("/todo")
def todo():
    return render_template("todo.html")


@app.route("/api", methods=["GET"])
def api():
    """Read the JSON list from data.json and return it as JSON."""
    data_file = BASE_DIR / "data.json"

    try:
        with data_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            return jsonify({"error": "Backend data must be a JSON list"}), 500

        return jsonify(data)

    except FileNotFoundError:
        return jsonify({"error": "data.json was not found"}), 500
    except json.JSONDecodeError:
        return jsonify({"error": "data.json contains invalid JSON"}), 500
    except OSError:
        app.logger.exception("Could not read data.json")
        return jsonify({"error": "Unable to read backend data"}), 500


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    message = request.form.get("message", "").strip()

    if not name or not email or not message:
        return render_template(
            "index.html",
            error="Please fill in all fields.",
            name=name,
            email=email,
            message=message,
        ), 400

    if not MONGO_URI:
        return render_template(
            "index.html",
            error="MongoDB is not configured. Check your .env file.",
            name=name,
            email=email,
            message=message,
        ), 500

    try:
        # Connect only when the form is submitted
        with MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=5000
        ) as mongo_client:

            collection = mongo_client[MONGO_DB_NAME][MONGO_COLLECTION]

            collection.insert_one({
                "name": name,
                "email": email,
                "message": message,
            })

        return redirect(url_for("success"))

    except PyMongoError:
        app.logger.exception("MongoDB submission failed")
        return render_template(
            "index.html",
            error="Could not save your data. Check the database connection and try again.",
            name=name,
            email=email,
            message=message,
        ), 500


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=True)
