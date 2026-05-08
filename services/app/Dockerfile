# syntax=docker/dockerfile:1.2
FROM pytorch/pytorch:2.9.1-cuda12.8-cudnn9-devel 
# For smaller production images, consider using runtime instead of devel:
# e.g., pytorch/pytorch:2.9.1-cuda12.8-cudnn9-runtime

WORKDIR /workspace

# Allows python to stream logs rather than buffer them for output.
ENV PYTHONUNBUFFERED=1

# The official Debian/Ubuntu Docker Image automatically removes the cache by default!
# Removing the docker-clean file manages that issue.
RUN rm -rf /etc/apt/apt.conf.d/docker-clean

RUN --mount=type=cache,mode=0777,target=/var/cache/apt apt-get update \
    && apt-get install -y git gcc python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Install pip packages
COPY services/app/requirements.txt  .
RUN --mount=type=cache,mode=0777,target=/root/.cache pip install --upgrade pip \
    && pip install -r requirements.txt

# Copy base files
COPY . .

# Switch to non-root user with host UID/GID so bind mounts are writable.
ARG USER_ID=1000
ARG GROUP_ID=1000
RUN groupadd --gid ${GROUP_ID} appuser 2>/dev/null || true && \
    useradd --uid ${USER_ID} --gid ${GROUP_ID} -m -s /bin/bash appuser 2>/dev/null || true && \
    chown -R appuser:appuser /workspace
USER appuser
