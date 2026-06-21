# Multi-stage build for Molecular
# ==================================
# Stage 1: Build TailwindCSS
FROM node:20-alpine AS tailwind
WORKDIR /app
COPY package.json tailwind.config.js ./
RUN npm install
COPY molecular/app/static/css/input.css ./molecular/app/static/css/input.css
RUN mkdir -p molecular/app/static/css && \
    npx tailwindcss -i ./molecular/app/static/css/input.css \
    -o ./molecular/app/static/css/output.css --minify

# Stage 2: Python runtime
FROM python:3.12-slim
WORKDIR /app

# Install build tools for Python packages with native extensions
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc && \
    rm -rf /var/lib/apt/lists/*

# Copy Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY molecular/ ./molecular/
COPY run.py ./

# Copy compiled TailwindCSS from stage 1
COPY --from=tailwind /app/molecular/app/static/css/output.css ./molecular/app/static/css/output.css

# Create instance directory
RUN mkdir -p /app/instance

# Expose port
EXPOSE 5000

# Run with gunicorn (install in requirements.txt)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "molecular:create_app()"]
