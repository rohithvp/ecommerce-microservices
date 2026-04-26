from flask import Flask, request, jsonify
from db import get_db_connection
from models import create_user_table
from prometheus_client import Counter, generate_latest, Histogram

app = Flask(__name__)

REQUEST_COUNT = Counter('user_service_requests_total', 'Total requests')

REQUEST_LATENCY = Histogram(
    'user_service_request_latency_seconds',
    'Request latency in seconds'
)
ERROR_COUNT = Counter(
    'user_service_errors_total',
    'Total errors'
)
# Initialize DB
conn = get_db_connection()
create_user_table(conn)

@app.route("/health")
def health():
    return {"status": "ok"}

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {'Content-Type': 'text/plain'}

@app.route("/users", methods=["POST"])
def create_user():
    REQUEST_COUNT.inc()
    data = request.json

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO users (name, email) VALUES (%s, %s) RETURNING id",
        (data["name"], data["email"])
    )
    user_id = cur.fetchone()[0]
    conn.commit()

    cur.close()
    conn.close()

    return jsonify({"id": user_id}), 201


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    REQUEST_COUNT.inc()

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE id=%s", (user_id,))
    user = cur.fetchone()

    cur.close()
    conn.close()

    if user:
        return jsonify({
            "id": user[0],
            "name": user[1],
            "email": user[2]
        })

    return {"error": "User not found"}, 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
