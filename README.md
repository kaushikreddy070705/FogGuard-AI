# FogGuard AI 🌫️
### ML-Powered Fog Prediction & Road Visibility Risk Intelligence

FogGuard AI is an experimental machine-learning application that estimates visibility risk three hours ahead using atmospheric weather features.

It combines a trained Random Forest classification model, a FastAPI backend, a React dashboard and AWS cloud infrastructure to provide an interactive visibility-risk assessment.

> **Project status:** Deployed experimental prototype. Model predictions are not validated for operational road-safety decisions.

---

## 🚀 Live Application

**Frontend:** http://fogguard-ai-frontend-911805403829.s3-website-ap-southeast-2.amazonaws.com

**Backend API:** https://v58ha1b24m.execute-api.ap-southeast-2.amazonaws.com

**API Health:** https://v58ha1b24m.execute-api.ap-southeast-2.amazonaws.com/health

**Model Information:** https://v58ha1b24m.execute-api.ap-southeast-2.amazonaws.com/model-info

> Note: The frontend currently uses an Amazon S3 static website endpoint over HTTP. CloudFront HTTPS distribution is pending AWS account verification.

---

## 🎯 Project Objectives

- Analyze historical atmospheric weather observations.
- Develop a machine-learning classification model for visibility-risk estimation.
- Estimate visibility risk three hours ahead.
- Integrate weather-model estimates through an external weather API.
- Deploy ML inference using AWS Lambda.
- Provide an interactive dashboard for weather and prediction visualization.

---

## 🧠 Risk Classification

FogGuard AI predicts three project-defined visibility-risk categories.

| Risk level | Visibility threshold |
|---|---|
| HIGH | Below 1 km |
| MODERATE | 1–5 km inclusive |
| LOW | Above 5 km |

These thresholds are experimental project definitions, not universal official road-safety standards.

---

## 🏗️ System Architecture

```text
              USER
                |
                v
        React Dashboard
          (Amazon S3)
                |
                v
          API Gateway
                |
                v
          AWS Lambda
          (FastAPI)
                |
         +------+------+
         |             |
         v             v
   Weather Service   ML Model
   (Open-Meteo)   Random Forest V2
         |             |
         +------+------+
                |
                v
        Risk Classification
                |
                v
        Dashboard Results
```

### Technology Stack

**Frontend**
- React
- Vite
- JavaScript
- CSS
- Recharts
- Lucide React

**Backend**
- Python 3.12
- FastAPI
- Pydantic
- Mangum
- Uvicorn

**Machine Learning**
- Pandas
- NumPy
- Scikit-learn
- Random Forest Classifier
- Joblib

**Cloud and Deployment**
- AWS Lambda
- Amazon ECR
- Amazon API Gateway
- Amazon S3
- Amazon CloudWatch
- Docker

**Weather Data**
- Open-Meteo weather API
- NOAA Global Historical Climatology Network hourly (GHCNh)

---

## 📊 Dataset

Historical weather data was collected from NOAA GHCNh.

Three Indian weather stations were selected:

- Nellore
- Trivandrum
- Ganganagar

**Dataset summary:**

| Property | Value |
|---|---:|
| Observation year | 2021 |
| Weather stations | 3 |
| Original observations | 8,685 |
| Three-hour forecasting pairs | 8,646 |
| Prediction horizon | 3 hours |

### Selected Features

1. Temperature
2. Dew point temperature
3. Temperature–dew point spread
4. Relative humidity
5. Wind speed
6. Wind direction sine
7. Wind direction cosine
8. Temperature change over 3 hours
9. Dew point change over 3 hours
10. Relative humidity change over 3 hours
11. Wind speed change over 3 hours
12. Temperature–dew point spread change over 3 hours

Wind direction is represented using circular encoding to handle its angular nature.

Missing numerical values are handled using median imputation.

The dataset is divided chronologically into training, validation and test sets to avoid future-data leakage.

---

## 🤖 Machine Learning Model

**Selected model:** Random Forest V2

Configuration:

- Estimators: 400
- Class weighting: balanced_subsample
- Minimum samples per leaf: 2
- Random state: 42
- Missing-value handling: Median imputation with missing indicators

### Final Test Results

The model was evaluated on a chronological held-out test set.

| Metric | Result |
|---|---:|
| Accuracy | 79.60% |
| Balanced accuracy | 68.49% |
| Macro F1-score | 0.6242 |

### HIGH Risk Performance

| Metric | Result |
|---|---:|
| Precision | 28.36% |
| Recall | 61.29% |
| F1-score | 0.3878 |
| Support | 31 |

The model identified 19 of 31 HIGH-risk test observations.

These results indicate that the model can identify some high-risk conditions, but its false-positive rate remains substantial.

### Important Model Limitations

- All HIGH-risk observations in the available dataset came from Ganganagar.
- Only three stations and one year of observations were used.
- The model has not been validated on unseen stations or future years.
- Station-based visibility is not equivalent to road-level visibility.
- Open-Meteo supplies weather-model estimates, not direct local ground observations.
- Model probability scores are not calibrated real-world probabilities.

The model is experimental and must not be used as the sole basis for driving or road-safety decisions.

---

## ⚙️ API Endpoints

**Base URL:**

```text
https://v58ha1b24m.execute-api.ap-southeast-2.amazonaws.com
```

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Application health |
| GET | /model-info | Model information |
| POST | /predict | Visibility-risk prediction |
| GET | /weather/observations | Retrieve weather estimates |

### API Availability

The deployed API has been verified for:

- `/health` — HTTP 200
- `/model-info` — HTTP 200

The public API Gateway deployment does not currently expose the Swagger UI route (`/docs`).

For local development, interactive Swagger documentation is available at:

`http://127.0.0.1:8001/docs`

### Prediction Example

**Request:**

```json
{
  "current_weather": {
    "observed_at": "2026-12-19T10:00:00Z",
    "temperature": 12.0,
    "dew_point_temperature": 11.0,
    "relative_humidity": 95.0,
    "wind_speed": 0.5,
    "wind_direction_degrees": 45.0
  },
  "previous_weather": {
    "observed_at": "2026-12-19T07:00:00Z",
    "temperature": 13.0,
    "dew_point_temperature": 10.0,
    "relative_humidity": 85.0,
    "wind_speed": 1.0,
    "wind_direction_degrees": 50.0
  }
}
```

**Example response:**

```json
{
  "predicted_risk": "MODERATE",
  "prediction_horizon": "3 hours",
  "class_probabilities": {
    "HIGH": 0.4371,
    "LOW": 0.0173,
    "MODERATE": 0.5456
  },
  "model": "Random Forest V2",
  "experimental": true
}
```

The values above are an example response, not a guaranteed prediction for current weather conditions.

---

## 💻 Local Development Setup

### Prerequisites

- Python 3.12
- Node.js
- npm
- Git
- Docker (optional for local container testing)

### 1. Clone the repository

```bash
git clone https://github.com/kaushikreddy070705/FogGuard-AI.git
cd FogGuard-AI
```

### 2. Create Python environment

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

From the project root:

```powershell
pip install -r backend/requirements.txt
```

### 4. Start backend

From the project root:

```powershell
uvicorn backend.app.main:app --reload --port 8001
```

Backend:

`http://127.0.0.1:8001`

Swagger documentation:

`http://127.0.0.1:8001/docs`

### 5. Start frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

For local development, configure `frontend/.env` with:

```env
VITE_API_BASE_URL=http://127.0.0.1:8001
```

---

## 🧪 Testing

Run backend tests from the project root:

```powershell
python -m pytest tests/test_api.py -v
```

The current backend test suite contains nine passing tests covering:

- Root endpoint
- Health endpoint
- Model information
- Valid predictions
- Invalid observation intervals
- Timezone validation
- Dew-point validation
- CORS allowed origins
- CORS rejected origins

---

## ☁️ AWS Deployment

The backend is deployed using a Docker container image.

Deployment components:

1. Docker builds the Python Lambda container.
2. Amazon ECR stores the container image.
3. AWS Lambda executes the FastAPI application using Mangum.
4. API Gateway exposes the backend endpoints.
5. Amazon S3 hosts the React production build.
6. CloudWatch captures Lambda execution logs.

CloudFront HTTPS distribution is pending AWS account verification.

---

## 🔮 Future Improvements

- Expand the dataset with additional weather stations and years.
- Improve minority-class detection.
- Evaluate models using station-held-out validation.
- Calibrate class probabilities.
- Introduce additional weather and atmospheric features.
- Explore time-series forecasting architectures.
- Add secure HTTPS delivery through CloudFront when account verification permits.
- Add automated monitoring and model-performance tracking.
- Investigate road-level visibility data for real-world validation.

---

## 👨‍💻 Author

**Kaushik Reddy**

B.Tech – Computer Science and Engineering (AI & ML)

Mohan Babu University

GitHub: https://github.com/kaushikreddy070705

---

## 📜 Disclaimer

FogGuard AI is an educational and experimental machine-learning project.

Predictions are estimates based on historical station observations and weather-model inputs. They are not official weather warnings, guaranteed forecasts, or certified road-safety assessments.

Always follow official weather alerts and local road-safety guidance.