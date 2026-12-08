from flask import Flask, jsonify, request

import database
from logic import record

app = Flask(__name__) 


@app.route("/api/learners", methods=["GET"])
def get_learners():
    return jsonify(database.get_all_learners()), 200


@app.route("/api/learners", methods=["POST"])
def create_learner():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    try:
        learner = record(data)
        if database.find_learner(learner.learner_id) is not None:
            return jsonify({"error": "Learner ID already exists"}), 400
        database.add_learner(learner)
        return jsonify(database.find_learner(learner.learner_id)), 201
    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"error": str(error)}), 400


@app.route("/api/learners/<learner_id>", methods=["GET"])
def get_learner(learner_id):
    learner = database.find_learner(learner_id)
    if learner is None:
        return jsonify({"error": "Learner not found"}), 404
    return jsonify(learner), 200


@app.route("/api/learners/<learner_id>", methods=["PUT", "PATCH"])
def update_learner(learner_id):
    data = request.get_json(silent=True)
    if not data or "quiz_mark" not in data:
        return jsonify({"error": "quiz_mark is required"}), 400

    try:
        mark = int(data["quiz_mark"])
    except (TypeError, ValueError):
        return jsonify({"error": "Quiz mark must be a whole number from 0 to 100"}), 400

    if mark < 0 or mark > 100:
        return jsonify({"error": "Quiz mark must be a whole number from 0 to 100"}), 400

    updated = database.update_quiz_mark(learner_id, mark)
    if updated == 0:
        return jsonify({"error": "Learner not found"}), 404
    return jsonify(database.find_learner(learner_id)), 200


@app.route("/api/learners/<learner_id>", methods=["DELETE"])
def delete_learner(learner_id):
    deleted = database.delete_learner(learner_id)
    if deleted == 0:
        return jsonify({"error": "Learner not found"}), 404
    return jsonify({"message": "Learner deleted"}), 200


if __name__ == "__main__":
    database.initialise_database()
    app.run(host="127.0.0.1", port=5000, debug=False)