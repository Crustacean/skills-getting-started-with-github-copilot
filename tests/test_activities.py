from fastapi.testclient import TestClient
from src.app import app, activities

client = TestClient(app)


def test_get_activities_contains_known_activity():
    resp = client.get("/activities")
    assert resp.status_code == 200
    data = resp.json()
    assert "Basketball" in data
    assert isinstance(data["Basketball"].get("participants"), list)


def test_signup_and_unregister_cycle():
    activity_name = "Chess Club"
    email = "tester@example.com"

    # ensure not already present
    if email in activities[activity_name]["participants"]:
        activities[activity_name]["participants"].remove(email)

    # sign up
    resp = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert resp.status_code == 200
    assert resp.json()["message"] == f"Signed up {email} for {activity_name}"
    assert email in activities[activity_name]["participants"]

    # unregister
    resp = client.delete(f"/activities/{activity_name}/participants/{email}")
    assert resp.status_code == 200
    assert resp.json()["message"] == f"Unregistered {email} from {activity_name}"
    assert email not in activities[activity_name]["participants"]


def test_signup_duplicate_fails():
    activity_name = "Tennis Club"
    email = "duplicate@example.com"

    # make sure email is in another activity to trigger the duplicate check
    # The app currently prevents a student from signing up for more than one activity
    # Add the email to Basketball to simulate already-signed-up state
    if email not in activities["Basketball"]["participants"]:
        activities["Basketball"]["participants"].append(email)

    resp = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert resp.status_code == 400
    assert "already signed up" in resp.json()["detail"]

    # cleanup
    activities["Basketball"]["participants"].remove(email)
