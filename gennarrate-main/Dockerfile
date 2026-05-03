# Use official Python image
FROM python:3.11

# Set working directory inside the container
WORKDIR /app

# Set PYTHONPATH to include /app so Python can find src
ENV PYTHONPATH=/app

# Copy dependencies first to leverage Docker's layer caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the actual source code
COPY ./src /app/src

# Expose the FastAPI port
EXPOSE 8000

# Start the FastAPI app
CMD ["uvicorn", "src.backend.fast_api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
