import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def activity_data(monkeypatch):
    activities = {
        "Chess Club": {
            "description": "Learn chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["student@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", activities)
    return activities


@pytest.fixture
def client(activity_data):
    return TestClient(app_module.app)


def test_get_activities_returns_activity_data(client, activity_data):
    # Arrange
    expected_activities = activity_data

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant(client, activity_data):
    # Arrange
    activity_name = "Chess Club"
    email = "new-student@example.com"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity_name}"}
    assert email in activity_data[activity_name]["participants"]


def test_signup_returns_not_found_for_unknown_activity(client, activity_data):
    # Arrange
    activity_name = "Unknown Club"
    email = "new-student@example.com"
    original_participants = activity_data["Chess Club"]["participants"].copy()

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activity_data["Chess Club"]["participants"] == original_participants


def test_signup_rejects_duplicate_participant(client, activity_data):
    # Arrange
    activity_name = "Chess Club"
    email = "student@example.com"
    original_participants = activity_data[activity_name]["participants"].copy()

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is already signed up for this activity"
    }
    assert activity_data[activity_name]["participants"] == original_participants


def test_unregister_removes_participant(client, activity_data):
    # Arrange
    activity_name = "Chess Club"
    email = "student@example.com"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {activity_name}"}
    assert email not in activity_data[activity_name]["participants"]


def test_unregister_returns_not_found_for_unknown_activity(client, activity_data):
    # Arrange
    activity_name = "Unknown Club"
    email = "student@example.com"
    original_participants = activity_data["Chess Club"]["participants"].copy()

    # Act
    response = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activity_data["Chess Club"]["participants"] == original_participants


def test_unregister_returns_not_found_for_unregistered_participant(
    client, activity_data
):
    # Arrange
    activity_name = "Chess Club"
    email = "not-registered@example.com"
    original_participants = activity_data[activity_name]["participants"].copy()

    # Act
    response = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }
    assert activity_data[activity_name]["participants"] == original_participants
