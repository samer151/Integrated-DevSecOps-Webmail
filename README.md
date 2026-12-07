# Integrated DevSecOps Webmail Platform

## Project Overview

An integrated platform combining application security,
continuous integration and deployment, and application observability.

## Architecture

- Webmail: Python Flask
- Containerization: Docker
- Orchestration: Docker Compose
- SAST: Semgrep
- SCA: Trivy
- Secret Scanning: Gitleaks
- DAST: OWASP ZAP
- Metrics: Prometheus
- Dashboards: Grafana
- Logs: Loki
- Alerting: Alertmanager
- Load Testing: k6

## Current Implementation

- Flask Webmail application
- Authentication
- Demonstration inbox
- Health endpoint
- Prometheus application metrics
- Docker container deployment

## Launch

    sudo docker compose up --build -d

## Access

    http://localhost:8080

## Health Check

    curl http://localhost:8080/health

## Project Environment

Ubuntu 22.04 LTS
Docker Engine
Docker Compose
