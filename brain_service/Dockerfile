# 1. Base Image: Start with a lightweight Linux with Python pre-installed
FROM python:3.9-slim

# 2. Work Directory: Create a folder inside the container
WORKDIR /app

# 3. Dependencies: Copy the list first (for caching speed)
COPY requirements.txt .

# 4. Install: Run pip inside the container
# We install logic specifically for CPU-only PyTorch to keep it small
RUN pip install --no-cache-dir -r requirements.txt

# 5. Code: Copy your actual python file into the container
COPY brain.py .

# 6. Command: What to run when the container starts?
# host 0.0.0.0 is crucial! It lets the container talk to the outside world.
CMD ["uvicorn", "brain:app", "--host", "0.0.0.0", "--port", "8000"]