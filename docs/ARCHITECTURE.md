# Architecture

## Application request path

```mermaid
flowchart LR
    User[Student browser or API client] -->|POST /api/analyze| API[FastAPI container]
    API --> Validate[Validate length and redact common secrets]
    Validate --> Mode{AI_MODE}
    Mode -->|demo default| Rules[Deterministic diagnostic rules]
    Mode -->|gemini optional| Gemini[Gemini Developer API]
    Gemini -->|Text suggestions| Result[JSON with mode and diagnosis]
    Rules --> Result
    Result --> User
    Probe[Kubernetes or Cloud Run] -->|GET /health| API
```

There is no database, shell execution, cloud mutation or persistent incident storage.
The AI-generated reply is advisory. Offline mode is rule-based, not GenAI. The
application has no built-in authentication: use locally or behind authenticated Cloud Run.
Do not provide real production logs, credentials or personal data even though some
common secret patterns are redacted. The live provider may charge for requests.

## Delivery path

```mermaid
flowchart TD
    G[GitHub branch or PR] --> T[Unit and API tests]
    T --> S[Bandit and pip-audit]
    S --> B[Docker build and runtime smoke test]
    B --> V[Trivy secret, IaC and image scans]
    V -->|any gate fails| F[Stop and investigate]
    V -->|main passes| R[GHCR commit-tagged image]
    V -->|manual main run + cloud config| A[Save exact scanned Docker image]
    A --> W[GitHub OIDC and GCP Workload Identity Federation]
    W --> GAR[Artifact Registry]
    GAR --> CR[Authenticated Cloud Run service]
    Local[Local Docker image or approved registry image] --> K[Plain Kubernetes Deployment]
    K --> Service[ClusterIP Service and port-forward]
    K --> Probe[Resource limits and HTTP probes]
```

- CI starts on a pull request or main branch push. It validates source and the running container.
- After all checks pass, the main-branch build publishes a SHA-tagged image to GHCR.
- Cloud Run is a **manual**, opt-in CD action. It transfers the same scanned image, uses keyless WIF, and deploys demo mode to a private service. It does not run during a normal commit.
- Kubernetes is a separate beginner lab using plain YAML. No Helm, service mesh or external load balancer is required.
- Terraform is optional and creates only the Artifact Registry and a runtime identity; the WIF and Cloud Run IAM setup is documented separately.
- Logging: inspect GitHub Actions logs, container stdout/stderr, Kubernetes events and Cloud Run platform logs. No Prometheus installation is necessary for this beginner version.
