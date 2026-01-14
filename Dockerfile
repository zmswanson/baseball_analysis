# Filename: Dockerfile
# Author: Zach Swanson
# Date: 2026-01-13
#
# Description:
#   Builds a reproducible Docker image containing all dependencies and
#   analysis scripts required to run the MLB questionnaire solutions.
#
# Notes:
#   - Uses a slim Python base image.
#   - Installs required Python libraries in an isolated virtual environment.

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    MPLBACKEND=Agg

# System deps (matplotlib needs a few libs; this is the minimal common set)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Create venv and install python deps
RUN python -m venv /opt/venv
COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt

WORKDIR /app
COPY walk_off_enumeration.py /app/
COPY playoff_enumeration.py /app/
COPY contracts.py /app/
COPY run_all.sh /app/run_all.sh

ENTRYPOINT ["/app/run_all.sh"]
