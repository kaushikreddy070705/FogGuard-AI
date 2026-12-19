
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def valid_prediction_payload():
    return {
        "current_weather": {
            "observed_at": "2021-12-17T09:00:00+05:30",
            "temperature": 12.5,
            "dew_point_temperature": 11.0,
            "relative_humidity": 92.0,
            "wind_speed": 0.5,
            "wind_direction_degrees": 45.0,
        },
        "previous_weather": {
            "observed_at": "2021-12-17T06:00:00+05:30",
            "temperature": 14.0,
            "dew_point_temperature": 10.5,
            "relative_humidity": 85.0,
            "wind_speed": 1.2,
        },
    }


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "FogGuard AI"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["model_loaded"] is True


def test_model_info_endpoint():
    response = client.get("/model-info")

    assert response.status_code == 200

    data = response.json()

    assert data["model_name"] == "Random Forest V2"
    assert data["input_feature_count"] == 12
    assert len(data["input_features"]) == 12
    assert set(data["classes"]) == {"HIGH", "LOW", "MODERATE"}


def test_valid_prediction():
    response = client.post(
        "/predict",
        json=valid_prediction_payload(),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["predicted_risk"] in {
        "HIGH", "MODERATE", "LOW"
    }

    assert data["prediction_horizon"] == "3 hours"

    probabilities = data["class_probabilities"]

    assert set(probabilities) == {"HIGH", "LOW", "MODERATE"}
    assert abs(sum(probabilities.values()) - 1.0) < 0.001


def test_invalid_four_hour_interval():
    payload = valid_prediction_payload()

    payload["previous_weather"]["observed_at"] = (
        "2021-12-17T05:00:00+05:30"
    )

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_timestamp_without_timezone():
    payload = valid_prediction_payload()

    payload["current_weather"]["observed_at"] = (
        "2021-12-17T09:00:00"
    )

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_invalid_dew_point():
    payload = valid_prediction_payload()

    payload["current_weather"]["dew_point_temperature"] = 15.0

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_cors_allows_react_origin():
    response = client.get(
        "/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:5173"
    )


def test_cors_rejects_unapproved_origin():
    response = client.get(
        "/health",
        headers={"Origin": "http://example.com"},
    )

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
