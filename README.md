# OpsBuddy | DevSecOps + GenAI Portfolio Lab

A small DevOps incident assistant that explains CI/CD and Kubernetes failures.
It combines Python, a working REST API, optional Gemini integration, automated
security and testing gates, containers, Kubernetes and an opt-in GCP deployment.

**Audience:** Freshers preparing for Junior Cloud, DevOps or Cloud Support roles.
Start locally without a cloud account or AI key. Helm is intentionally omitted.

> Learning disclosure: This repository begins with an AI-assisted starter for
> guided practice. Students should implement their own exercises, run the labs and
> record genuine results in their own commits. It is not a claim of employment,
> production experience, completed cloud deployments, or independent authorship.

[![CI status](https://github.com/cchakradhar/github-actions/actions/workflows/devsecops.yml/badge.svg)](https://github.com/cchakradhar/github-actions/actions/workflows/devsecops.yml)

## 1. Real-world use case

An engineer encounters `ImagePullBackOff` or a failed CI test. OpsBuddy takes a
short synthetic or sanitized log and returns a likely cause, troubleshooting
checks and a next step. The browser interface and REST API both demonstrate the
same application. In offline mode, responses come from clear Python rules. In
optional live mode, the application invokes Gemini for generated explanations.

The application does **not** run commands, automatically repair infrastructure,
store incidents, or provide a production-grade security boundary.

## 2. Architecture

```mermaid
flowchart TB
    A[Developer push or PR] --> B[GitHub Actions]
    B --> C[Python unit and API tests]
    C --> D[Bandit SAST + pip-audit SCA]
    D --> E[Docker build + smoke test]
    E --> F[Trivy secret, IaC and vulnerability gates]
    F -->|Pass on main| G[GitHub Container Registry]
    F -->|Fail| H[Stop and fix]
    F -->|Manual main run with GCP configured| I[Workload Identity Federation]
    I --> J[Artifact Registry]
    J --> K[Private Cloud Run service]
    L[Local Docker build] --> M[Kubernetes Deployment and ClusterIP]
    K --> P[FastAPI application]
    M --> P
    U[Authorized user] --> P
    P --> Q{Analysis mode}
    Q -->|Default demo| R[Python rules]
    Q -->|Optional live| S[Gemini API]
```

See [detailed architecture and responsibilities](docs/ARCHITECTURE.md).

## 3. Technology stack

| Area | Technology | What you learn |
|---|---|---|
| App / API | Python, FastAPI, HTML | Request handling, health endpoint, JSON |
| GenAI | Gemini Developer API (optional) | Model inference, prompt and error handling |
| SCM & CI/CD | Git, GitHub, GitHub Actions | Branches, PRs, gates, artifact publishing |
| Security | Bandit, pip-audit, Trivy | SAST, dependencies, secret/IaC/image scanning |
| Containers | Docker, GHCR | Dockerfile, non-root user, tagged image |
| Kubernetes | Plain YAML | Deployment, Service, resource limits, probes |
| IaC | Terraform (optional) | Artifact Registry and runtime service account |
| Cloud | GCP Cloud Run, Artifact Registry, WIF | Keyless authentication and private deployment |
| Operations | App health, platform logs, workflow logs | Troubleshooting and rollout status |

## 4. Run locally (start here)

Prerequisite: Python 3.12 and Git. Docker, Kubernetes and GCP are later labs.

```bash
git clone https://github.com/cchakradhar/github-actions.git
cd github-actions
python -m venv .venv
```

Activate the environment:

- PowerShell: `.\.venv\Scripts\Activate.ps1` (or directly use `.\.venv\Scripts\python.exe`).
- Linux/macOS: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m uvicorn app.main:app --host 127.0.0.1 --port 8080
```

Open **http://127.0.0.1:8080**. Click Load example, then Analyze incident.
The response identifies whether it used offline demo rules or a real model.
Swagger UI is at **http://127.0.0.1:8080/docs**.

Linux/macOS curl example:

```bash
curl http://127.0.0.1:8080/health
curl -X POST http://127.0.0.1:8080/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"log":"ImagePullBackOff: image tag not found"}'
```

PowerShell equivalent:

```powershell
Invoke-RestMethod http://127.0.0.1:8080/health
Invoke-RestMethod http://127.0.0.1:8080/api/analyze -Method Post -ContentType 'application/json' -Body '{"log":"CrashLoopBackOff: process exited"}'
```

Example synthetic logs are in [examples/incident-logs.txt](examples/incident-logs.txt).
No AI key, database or cloud account is required in default demo mode.

## 5. Enable real GenAI (optional)

Obtain an approved Gemini API key and find a supported model ID in
[Google AI Studio](https://aistudio.google.com/) or the
[Gemini model documentation](https://ai.google.dev/gemini-api/docs/models).
Set environment variables locally; do not commit secrets. Use only synthetic logs.
Model APIs may incur costs. The underlying REST request is in [app/assistant.py](app/assistant.py).

Bash (enter your key without echoing it):

```bash
read -rsp "Gemini API key: " GEMINI_API_KEY; echo
export GEMINI_API_KEY
export GEMINI_MODEL="replace-with-supported-model-id"
export AI_MODE=gemini
python -m uvicorn app.main:app --host 127.0.0.1 --port 8080
```

PowerShell:

```powershell
$secret = Read-Host 'Gemini API key' -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', $secret).Password
$env:GEMINI_MODEL = 'replace-with-supported-model-id'
$env:AI_MODE = 'gemini'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8080
```

The request uses the Gemini Developer API only in this mode. If upstream access
fails, the app returns HTTP 503 rather than pretending a model answered.
Automated tests mock the provider; a live API test requires your own configuration.
Common secret patterns are redacted, but this is not comprehensive data-loss
prevention. Do not submit real confidential logs or personal data. Model answers
can be wrong and must be checked before taking action.

## 6. Understand GitHub Actions

Open the repository's **Actions** tab. Workflow: [devsecops.yml](.github/workflows/devsecops.yml).

| Step | Purpose | Failure behavior |
|---|---|---|
| Python unit/API tests | Functional correctness | Stop |
| Bandit | Static Python security analysis | Stop on medium/high severity |
| pip-audit | Python dependency vulnerabilities | Stop on findings |
| Docker build + smoke test | Validate container and HTTP response | Stop |
| Trivy repository scan | High/critical secrets and IaC findings | Stop |
| Trivy image scan | High/critical fixable vulnerabilities | Stop |
| GHCR publish | Push the scanned image tagged by full commit SHA | Main only |
| Optional GCP CD | Keyless push to GAR, deploy private Cloud Run | Manual opt-in, main only |

The image gate ignores vulnerabilities without fixes (not proof of zero risk).
Inspect all findings and revisit as fixes become available. Direct dependency
versions are pinned; transitive dependencies and base images can still change.
Action release tags are readable for the lab; for production, pin reviewed
commits/digests and use a reviewed lock file. Dependabot proposes updates.
GHCR visibility is controlled by GitHub package settings; if the package is
private, use authenticated pulls or the local build below.

## 7. Docker hands-on

```bash
docker build --pull -t opsbuddy:local .
docker run --rm -p 127.0.0.1:8080:8080 --name opsbuddy opsbuddy:local
```

Open http://127.0.0.1:8080. In another terminal:

```bash
docker ps
docker logs opsbuddy
docker exec opsbuddy id
docker stop opsbuddy
```

The process runs as numeric UID 10001, not root. No secrets are baked into the image.
For optional Gemini in Docker, copy `.env.example` to a private `.env`, fill
settings without committing it, and add `--env-file .env` to the docker run command.

## 8. Kubernetes hands-on (no Helm)

Use a local cluster such as kind. Install Docker, kind and kubectl first. Build the
image locally and load it onto cluster nodes. Do not use a production cluster.

```bash
kind create cluster --name opsbuddy
docker build -t opsbuddy:local .
kind load docker-image opsbuddy:local --name opsbuddy
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
kubectl rollout status deployment/opsbuddy -n opsbuddy --timeout=120s
kubectl get pods,svc -n opsbuddy
kubectl port-forward svc/opsbuddy 8080:8080 -n opsbuddy
```

Access the web app at http://127.0.0.1:8080. Use another terminal for operations:

```bash
kubectl scale deployment/opsbuddy --replicas=3 -n opsbuddy
kubectl get pods -n opsbuddy
kubectl logs -l app=opsbuddy -n opsbuddy --tail=20
kubectl scale deployment/opsbuddy --replicas=2 -n opsbuddy
kubectl describe deployment opsbuddy -n opsbuddy
```

The Service is private inside the cluster. A local cluster can use the locally
loaded image; for a managed cluster, use an actual accessible registry image
instead of `opsbuddy:local` and configure its pull permissions. Stop port-forward
before running other servers on port 8080. Cleanup: `kind delete cluster --name opsbuddy`.

## 9. Optional GCP CD and Terraform

The [GCP deployment guide](docs/GCP-DEPLOYMENT.md) explains exactly how to create
a training Artifact Registry, set up the runtime service identity with Terraform
or gcloud, configure GitHub Workload Identity Federation, and run the manually
triggered Cloud Run deployment. Cloud resources are not created by default.
Set a budget, use an authorized training project and clean up after practice.

## 10. Repository structure

```text
.github/workflows/devsecops.yml  CI and optional manual CD
.github/dependabot.yml          Dependency update proposals
app/                           FastAPI, diagnostic provider, web UI
tests/test_app.py              Unit and API tests with mocked Gemini
Dockerfile                     Non-root application image
k8s/                           Namespace, Deployment, ClusterIP Service
terraform/                     Optional Artifact Registry and runtime identity
examples/                      Synthetic example logs
docs/ARCHITECTURE.md            Application and delivery diagrams
docs/GCP-DEPLOYMENT.md          Optional GCP and WIF setup
docs/STUDENT-TASKS.md           Hands-on assignments and interview questions
```

## 11. Student learning tasks

Follow [the student project roadmap](docs/STUDENT-TASKS.md) in order.
Create a branch for each genuine exercise, test it, submit a pull request, and
record results. The starter is AI-assisted; the learner's own work should be
demonstrated with actual CI links, explanations, and their verified changes.

**Definition of done:** run passing local tests, capture a real CI run, demonstrate
Docker and Kubernetes, explain security findings and the architecture, and
complete at least one independent feature or troubleshooting exercise.
Live Gemini and cloud deployment are optional; claim them only if actually tested.
