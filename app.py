from flask import Flask, jsonify
import db

app = Flask(__name__)


@app.get("/")
def home():
    return jsonify({
        "message": "Welcome to the Community Issue Reporter API"
    })


@app.get("/health")
def health():
    return jsonify({
        "data": {"status": "ok"},
        "message": "Server is running"
    }), 200


if __name__ == "__main__":
    db.init_db()
    app.run(debug=True)
