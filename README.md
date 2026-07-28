# Enterprise DevOps Platform — Employee Portal

A portfolio-ready DevOps project demonstrating application delivery from source code to containers, CI, Kubernetes, Helm, Terraform, monitoring, and security validation.

## Architecture

```text
Developer → GitHub → GitHub Actions → Tests/Security → Docker Image
                                             ↓
                                   Kubernetes / Helm
                                             ↓
                           Prometheus → Grafana Monitoring
```

## Included

- Flask REST API and visual dashboard
- SQLite for local development and PostgreSQL with Docker Compose
- Unit tests, Ruff linting, Bandit security checks
- Dockerfile with non-root user, Gunicorn, and health check
- GitHub Actions CI with Trivy scanning
- Kubernetes Deployment, Service, probes, resources, and HPA
- Helm chart
- Terraform Kubernetes namespace example
- Prometheus metrics and Grafana datasource provisioning
- Resume-ready project bullets

## Local Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
PORT=5001 python -m app.main
```

Open `http://localhost:5001`.

## Tests and Security

```bash
pytest -v
ruff check app tests
bandit -r app -x tests
```

## Docker Compose

```bash
docker compose up --build
```

Services:

- Application: `http://localhost:5001`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (`admin` / `admin` on first login)

## Kubernetes

```bash
docker build -t employee-portal:local .
kind load docker-image employee-portal:local
kubectl apply -f k8s/all.yaml
kubectl port-forward service/employee-portal 8080:80 -n employee-portal
```

## Helm

```bash
helm install employee-portal ./helm/employee-portal
```

## Terraform

```bash
cd terraform
terraform init
terraform plan
terraform apply
```

## GitHub Repository Suggestions

Repository name: `enterprise-devops-platform`

Recommended topics: `devops`, `kubernetes`, `docker`, `terraform`, `helm`, `github-actions`, `prometheus`, `grafana`, `python`, `flask`, `devsecops`

## Resume

See `docs/resume-bullets.md`.
