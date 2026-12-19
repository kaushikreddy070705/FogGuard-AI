
# FogGuard AI - System Architecture

```mermaid
flowchart TD
    U["User"] --> FE["React Dashboard"]

    FE -->|"Loads website"| S3["Amazon S3"]
    FE -->|"Sends API requests"| API["Amazon API Gateway"]

    API --> L["AWS Lambda - FastAPI"]

    L --> WS["Weather Service"]
    WS --> OM["Open-Meteo Weather API"]

    L --> F["Feature Engineering"]
    F --> ML["Random Forest V2"]
    ML --> R["Visibility Risk Prediction"]

    R --> L
    WS --> L
    L --> API
    API --> FE

    NOAA["NOAA Historical Dataset"] --> P["Data Preparation"]
    P --> T["Model Training"]
    T --> M["Trained ML Model"]
    M --> ECR["Amazon ECR"]
    ECR -.-> L

    L -.-> CW["Amazon CloudWatch"]
```
