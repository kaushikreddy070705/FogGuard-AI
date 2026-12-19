
FROM public.ecr.aws/lambda/python:3.12

# Install Python dependencies
COPY backend/requirements.txt ${LAMBDA_TASK_ROOT}/requirements.txt

RUN pip install --no-cache-dir -r ${LAMBDA_TASK_ROOT}/requirements.txt

# Copy backend application
COPY backend/ ${LAMBDA_TASK_ROOT}/backend/

# Copy trained ML model
COPY ml/models/random_forest_v2.joblib ${LAMBDA_TASK_ROOT}/ml/models/random_forest_v2.joblib

# Configure Python module imports
ENV PYTHONPATH=${LAMBDA_TASK_ROOT}

# Lambda handler
CMD ["backend.app.main.handler"]
