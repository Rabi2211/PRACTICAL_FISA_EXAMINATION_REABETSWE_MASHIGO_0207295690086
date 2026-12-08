# Source-only offline REST API examples. Do not call these functions from the application.
import requests

BASE_URL = "https://example.invalid"
BEARER_TOKEN = "OPTIONAL_PLACEHOLDER_TOKEN"
TIMEOUT_SECONDS = 10


def _headers():
    return {
        "Authorization": f"Bearer {BEARER_TOKEN}",
        "Content-Type": "application/json",
    }


def get_learner(learner_id):
    try:
        response = requests.get(
            f"{BASE_URL}/api/learner/{learner_id}",
            headers=_headers(), timeout=TIMEOUT_SECONDS
        )
        response.raise_for_status()
        return response.status_code, response.json()
    except requests.RequestException as error:
        return None, {"error": str(error)}


def post_learner(payload):
    try:
        response = requests.post(
            f"{BASE_URL}/api/learner",
            json=payload, headers=_headers(), timeout=TIMEOUT_SECONDS
        )
        response.raise_for_status()
        return response.status_code, response.json()
    except requests.RequestException as error:
        return None, {"error": str(error)}


def put_learner(learner_id, payload):
    try:
        response = requests.put(
            f"{BASE_URL}/api/learner/{learner_id}",
            json=payload, headers=_headers(), timeout=TIMEOUT_SECONDS
        )
        response.raise_for_status()
        return response.status_code, response.json()
    except requests.RequestException as error:
        return None, {"error": str(error)}


def delete_learner_api(learner_id):
    try:
        response = requests.delete(
            f"{BASE_URL}/api/learner/{learner_id}",
            headers=_headers(), timeout=TIMEOUT_SECONDS
        )
        response.raise_for_status()
        return response.status_code, {"status": "deleted"}
    except requests.RequestException as error:
        return None, {"error": str(error)}
