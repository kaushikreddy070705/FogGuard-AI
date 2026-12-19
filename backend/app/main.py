
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum
from backend.app.schemas import PredictionRequest
from backend.app.services.feature_engineering import FEATURE_NAMES
from backend.app.services.prediction_service import (
    model,
    predict_weather_risk,
)
from backend.app.services.weather_service import fetch_weather_observations


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="FogGuard AI API",
    description=(
        "Experimental three-hour-ahead visibility-risk "
        "classification using historical weather observations "
        "and live weather data."
    ),
    version="1.0.0",
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "project": "FogGuard AI",
        "message": "Visibility Risk Prediction API",
        "status": "running",
        "documentation": "/docs",
        "experimental": True,
    }


# --------------------------------------------------
# HEALTH CHECK ENDPOINT
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
    }


# --------------------------------------------------
# MODEL INFORMATION ENDPOINT
# --------------------------------------------------

@app.get("/model-info")
def model_info():
    return {
        "model_name": "Random Forest V2",
        "algorithm": "Random Forest Classifier",
        "prediction_horizon": "3 hours",
        "input_feature_count": len(FEATURE_NAMES),
        "input_features": FEATURE_NAMES,
        "classes": [
            str(class_name) for class_name in model.classes_
        ],
        "experimental": True,
        "production_validated": False,
    }


# --------------------------------------------------
# PREDICTION ENDPOINT
# --------------------------------------------------

@app.post("/predict")
def predict(request: PredictionRequest):
    try:
        result = predict_weather_risk(request)
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Prediction failed. Check backend logs.",
        ) from error


# --------------------------------------------------
# LIVE WEATHER OBSERVATIONS ENDPOINT
# --------------------------------------------------

@app.get("/weather/observations")
async def get_weather_observations(
    latitude: float = Query(
        ...,
        ge=-90,
        le=90,
        description="Location latitude",
    ),
    longitude: float = Query(
        ...,
        ge=-180,
        le=180,
        description="Location longitude",
    ),
):
    try:
        weather_data = await fetch_weather_observations(
            latitude=latitude,
            longitude=longitude,
        )

        return weather_data

    except ValueError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve weather observations. Check backend logs.",
        ) from error

        
# AWS Lambda handler
handler = Mangum(app)