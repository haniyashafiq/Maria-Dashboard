import os
from datetime import datetime
from flask import Flask, render_template
from flask_pymongo import PyMongo
from pymongo.uri_parser import parse_uri

app = Flask(__name__)

# --- CONFIGURATION ---
mongo_uri = os.environ.get("MONGO_URI", "mongodb+srv://taha_admin:hospital123@cluster0.ukoxtzf.mongodb.net/fsms_db?retryWrites=true&w=majority&appName=Cluster0&authSource=admin")
app.config["MONGO_URI"] = mongo_uri

mongo = PyMongo(app)

# Startup diagnostics (safe: does not print credentials)
try:
    _parsed = parse_uri(mongo_uri)
    print(f"[FSMS] Connected MongoDB database: {mongo.db.name}")
    print(f"[FSMS] Connected MongoDB hosts: {_parsed.get('nodelist')}")
except Exception:
    print(f"[FSMS] Connected MongoDB database: {mongo.db.name}")

# --- ROUTES ---

@app.route('/')
def index():
    safety_count = mongo.db.incidents.count_documents({"status": "Open"})
    maint_count = mongo.db.maintenance.count_documents({"status": "Pending"})
    
    # Simple score logic
    total = mongo.db.incidents.count_documents({})
    resolved = mongo.db.incidents.count_documents({"status": "Resolved"})
    score = int((resolved / total * 100)) if total > 0 else 100

    incidents = mongo.db.incidents.find().sort("date", -1).limit(5)
    maintenance = mongo.db.maintenance.find().sort("date", -1).limit(5)

    return render_template('dashboard.html', 
                           safety_count=safety_count,
                           maint_count=maint_count,
                           score=score,
                           incidents=incidents,
                           maintenance=maintenance)

if __name__ == "__main__":
    app.run(debug=True)
