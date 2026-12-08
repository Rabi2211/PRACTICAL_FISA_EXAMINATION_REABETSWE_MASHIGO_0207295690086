# Source-only REST API examples.
# This module does not require a running application server.

import requests

BASE_URL = "http://127.0.0.1:5000"

HEADERS = {
    "Content-Type": "application/json"
}


def get_learners():
    response = requests.get(
        f"{BASE_URL}/api/learners",
        headers=HEADERS,
        timeout=10
    )
    response.raise_for_status()
    return response.status_code, response.json()


def get_learner(learner_id):
    response = requests.get(
        f"{BASE_URL}/api/learners/{learner_id}",
        headers=HEADERS,
        timeout=10,
    )
    response.raise_for_status()
    return response.status_code, response.json()


def post_learner(payload):
    response = requests.post(
        f"{BASE_URL}/api/learners",
        json=payload,
        headers=HEADERS,
        timeout=10,
    )
    response.raise_for_status()
    return response.status_code, response.json()


def put_learner(learner_id, payload):
    response = requests.patch(
        f"{BASE_URL}/api/learners/{learner_id}",
        json=payload,
        headers=HEADERS,
        timeout=10,
    )
    response.raise_for_status()
    return response.status_code, response.json()


def delete_learner_api(learner_id):
    response = requests.delete(
        f"{BASE_URL}/api/learners/{learner_id}",
        headers=HEADERS,
        timeout=10,
    )
    response.raise_for_status()
    return response.status_code, response.json()