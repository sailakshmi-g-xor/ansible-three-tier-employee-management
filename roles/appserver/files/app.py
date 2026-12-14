import os
import re
import math

from datetime import datetime, timezone, date

from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient, ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024

# Database configuration
client = MongoClient(
    host=os.environ["MONGO_HOST"],
    port=int(os.environ.get("MONGO_PORT", "27017")),
    username=os.environ["MONGO_USER"],
    password=os.environ["MONGO_PASSWORD"],
    authSource=os.environ["MONGO_DATABASE"],
    serverSelectionTimeoutMS=5000
)

db = client[os.environ["MONGO_DATABASE"]]

employees = db[os.environ.get(
    "MONGO_COLLECTION", "employees"
)]

# Unique indexes
employees.create_index(
    [("employee_id", ASCENDING)],
    unique=True
)

employees.create_index(
    [("email", ASCENDING)],
    unique=True
)


def serialize_employee(employee):
    employee["_id"] = str(employee["_id"])
    return employee


def validate_employee(data):

    required_fields = [
        "employee_id",
        "name",
        "email",
        "department",
        "designation",
        "salary",
        "joining_date",
        "status"
    ]

    if not isinstance(data, dict):
        return "Invalid request body"

    for field in required_fields:
        if field not in data or data[field] is None:
            return f"{field} is required"

        if isinstance(data[field], str):
            if not data[field].strip():
                return f"{field} cannot be empty"

    text_fields = [
        "employee_id", "name", "email",
        "department", "designation",
        "joining_date", "status"
    ]

    for field in text_fields:
        if not isinstance(data[field], str):
            return f"{field} must be a string"

        data[field] = data[field].strip()

        if len(data[field]) > 150:
            return f"{field} is too long"

    if not re.fullmatch(
        r"[A-Za-z0-9_-]{1,30}",
        data["employee_id"]
    ):
        return "Invalid employee ID"

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        data["email"]
    ):
        return "Invalid email address"

    try:
        if isinstance(data["salary"], bool):
            return "Invalid salary"

        salary = float(data["salary"])

        if not math.isfinite(salary) or salary <= 0:
            return "Salary must be a positive number"

    except (ValueError, TypeError, OverflowError):
        return "Invalid salary"

    try:
        date.fromisoformat(data["joining_date"])
    except ValueError:
        return "Invalid joining date"

    if data["status"] not in [
        "Active", "Inactive", "On Leave"
    ]:
        return "Invalid employment status"

    return None


def employee_document(data):
    return {
        "employee_id": data["employee_id"].upper(),
        "name": data["name"],
        "email": data["email"].lower(),
        "department": data["department"],
        "designation": data["designation"],
        "salary": float(data["salary"]),
        "joining_date": data["joining_date"],
        "status": data["status"],
        "updated_at": datetime.now(timezone.utc)
    }


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Retrieve all employees
@app.route("/api/employees", methods=["GET"])
def get_employees():

    search = request.args.get("search", "").strip()
    department = request.args.get("department", "")
    status = request.args.get("status", "")

    query = {}

    if search:
        safe_search = re.escape(search[:150])

        query["$or"] = [
            {
                "name": {
                    "$regex": safe_search,
                    "$options": "i"
                }
            },
            {
                "employee_id": {
                    "$regex": safe_search,
                    "$options": "i"
                }
            }
        ]

    if department:
        query["department"] = department

    if status:
        query["status"] = status

    result = employees.find(query).sort(
        "employee_id", ASCENDING
    )

    return jsonify([
        serialize_employee(employee)
        for employee in result
    ])


# Retrieve a specific employee
@app.route("/api/employees/<employee_id>", methods=["GET"])
def get_employee(employee_id):

    employee = employees.find_one({
        "employee_id": employee_id.upper()
    })

    if not employee:
        return jsonify({
            "error": "Employee not found"
        }), 404

    return jsonify(serialize_employee(employee))


# Create employee
@app.route("/api/employees", methods=["POST"])
def create_employee():

    data = request.get_json(silent=True)

    error = validate_employee(data)

    if error:
        return jsonify({"error": error}), 400

    employee = employee_document(data)

    employee["created_at"] = datetime.now(timezone.utc)

    try:
        employees.insert_one(employee)

        return jsonify({
            "message": "Employee created successfully"
        }), 201

    except DuplicateKeyError:
        return jsonify({
            "error": "Employee ID or email already exists"
        }), 409


# Update employee
@app.route(
    "/api/employees/<employee_id>",
    methods=["PUT"]
)
def update_employee(employee_id):

    data = request.get_json(silent=True)

    error = validate_employee(data)

    if error:
        return jsonify({"error": error}), 400

    if data["employee_id"].upper() != employee_id.upper():
        return jsonify({
            "error": "Employee ID cannot be changed"
        }), 400

    updated_employee = employee_document(data)

    try:
        result = employees.update_one(
            {"employee_id": employee_id.upper()},
            {"$set": updated_employee}
        )

        if result.matched_count == 0:
            return jsonify({
                "error": "Employee not found"
            }), 404

        return jsonify({
            "message": "Employee updated successfully"
        })

    except DuplicateKeyError:
        return jsonify({
            "error": "Email already exists"
        }), 409


# Delete employee
@app.route(
    "/api/employees/<employee_id>",
    methods=["DELETE"]
)
def delete_employee(employee_id):

    result = employees.delete_one({
        "employee_id": employee_id.upper()
    })

    if result.deleted_count == 0:
        return jsonify({
            "error": "Employee not found"
        }), 404

    return jsonify({
        "message": "Employee deleted successfully"
    })


# Dashboard statistics
@app.route("/api/dashboard")
def dashboard():

    return jsonify({
        "total_employees": employees.count_documents({}),
        "active_employees": employees.count_documents({
            "status": "Active"
        }),
        "inactive_employees": employees.count_documents({
            "status": "Inactive"
        }),
        "on_leave": employees.count_documents({
            "status": "On Leave"
        }),
        "total_departments": len(
            employees.distinct("department")
        )
    })


# Department information
@app.route("/api/departments")
def departments():

    return jsonify(
        sorted(employees.distinct("department"))
    )


# Health check
@app.route("/health")
def health():

    try:
        client.admin.command("ping")

        return jsonify({
            "application": "healthy",
            "database": "connected",
            "status": "UP"
        }), 200

    except PyMongoError:

        return jsonify({
            "application": "healthy",
            "database": "disconnected",
            "status": "DOWN"
        }), 503


@app.errorhandler(PyMongoError)
def handle_database_error(error):

    app.logger.error("Database operation failed")

    return jsonify({
        "error": "Database temporarily unavailable"
    }), 503


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
