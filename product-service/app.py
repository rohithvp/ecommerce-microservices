from flask import Flask, request, jsonify
from db import get_db_connection
from models import create_product_table
from prometheus_client import Counter, generate_latest, Histogram

app = Flask(__name__)

REQUEST_COUNT = Counter('product_service_requests_total', 'Total requests')

REQUEST_LATENCY = Histogram(
    'product_service_request_latency_seconds',
    'Request latency in seconds'
)
ERROR_COUNT = Counter(
    'user_service_errors_total',
    'Total errors'
)

# Initialize DB
conn = get_db_connection()
create_product_table(conn)

@app.route("/health")
def health():
    return {"status": "ok"}

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {'Content-Type': 'text/plain'}

@app.route("/products", methods=["POST"])
def create_product():
    REQUEST_COUNT.inc()
    data = request.json

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO products (name, price) VALUES (%s, %s) RETURNING id",
        (data["name"], data["price"])
    )
    product_id = cur.fetchone()[0]
    conn.commit()

    cur.close()
    conn.close()

    return jsonify({"id": product_id}), 201


@app.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    REQUEST_COUNT.inc()

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM products WHERE id=%s", (product_id,))
    user = cur.fetchone()

    cur.close()
    conn.close()

    if product:
        return jsonify({
            "id": product[0],
            "name": product[1],
            "price": product[2]
        })

    return {"error": "product not found"}, 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
