from flask import Flask, request, jsonify
from db import get_db_connection
from models import create_order_table
from prometheus_client import Counter, generate_latest, Histogram 

app = Flask(__name__)

REQUEST_COUNT = Counter('order_service_requests_total', 'Total requests')

REQUEST_LATENCY = Histogram(
    'order_service_request_latency_seconds',
    'Request latency in seconds'
)

ERROR_COUNT = Counter(
    'user_service_errors_total',
    'Total errors'
)

conn = get_db_connection()
create_order_table(conn)

# Health check
@app.route("/health")
def health():
    return {"status": "ok"}

# Metrics for Prometheus
@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {'Content-Type': 'text/plain'}

# ➕ Create Order
@app.route("/orders", methods=["POST"])
def create_order():
    REQUEST_COUNT.inc()

    data = request.json

    # Basic validation
    if not data or "user_id" not in data or "product_id" not in data or "quantity" not in data:
        return {"error": "Invalid input"}, 400

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO orders (user_id, product_id, quantity) VALUES (%s, %s, %s) RETURNING id",
        (data["user_id"], data["product_id"], data["quantity"])
    )

    order_id = cur.fetchone()[0]
    conn.commit()

    cur.close()
    conn.close()

    return jsonify({"order_id": order_id}), 201


# 📦 Get All Orders
@app.route("/orders", methods=["GET"])
def get_orders():
    REQUEST_COUNT.inc()

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM orders")
    orders = cur.fetchall()

    cur.close()
    conn.close()

    result = []
    for o in orders:
        result.append({
            "id": o[0],
            "user_id": o[1],
            "product_id": o[2],
            "quantity": o[3]
        })

    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
