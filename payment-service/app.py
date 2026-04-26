from flask import Flask, request
from prometheus_client import Counter, Histogram, generate_latest

app = Flask(__name__)

REQUEST_COUNT = Counter(
    'user_service_requests_total',
    'Total requests to user service'
)

REQUEST_LATENCY = Histogram(
    'user_service_request_latency_seconds',
    'Request latency in seconds'
)

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {'Content-Type': 'text/plain'}

@app.route("/pay", methods=["POST"])
def pay():
    return {"status": "success", "message": "Payment processed"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
