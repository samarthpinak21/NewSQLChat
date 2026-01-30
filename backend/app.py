from flask import Flask, request, jsonify, send_from_directory
from .retry_handler import process_query
from .config import Config
import os

app = Flask(__name__, static_folder="../frontend", static_url_path="")

@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/query", methods=["POST"])
def query():
    data = request.get_json()
    question = data.get("question")
    
    if not question:
        return jsonify({"error": "No question provided"}), 400
        
    result = process_query(question)
    
    if result["status"] == "error":
        return jsonify(result), 500
        
    return jsonify(result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
