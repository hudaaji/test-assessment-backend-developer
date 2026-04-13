import os
import json
from flask import Flask, jsonify, request

app = Flask(__name__)

data_customers = os.path.join(
        os.path.dirname(__file__), "data", "customers.json"
    )
HOST_APP = os.getenv("HOST_APP")
PORT_APP = os.getenv("PORT_APP")


def load_customers():
    with open(data_customers, "r") as f:
        return json.load(f)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})


@app.route("/customers", methods=["GET"])
def get_customers():
    customers = load_customers()
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except ValueError:
        return jsonify({"error": "Invalid page or limit parameter"}), 400

    if page < 1:
        page = 1
    if limit < 1:
        limit = 10
    
    total = len(customers)
    start = (page - 1) * limit
    end = start + limit
    paginated_data = customers[start:end]
    return jsonify({
        "total": total,
        "page": page,
        "limit": limit,
        "customers": paginated_data
    })


@app.route("/customers/<customer_id>", methods=["GET"])
def get_customer(customer_id):
    customers = load_customers()
    customer = next(
            (c for c in customers if c["customer_id"] == customer_id),
            None
        )

    if not customer:
        return jsonify({"error": "Customer not found"}), 404

    return jsonify(customer)


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": str(error.description)}), 404


if __name__ == "__main__":
    app.run(host=HOST_APP, port=PORT_APP, debug=True)
