# Optional Google Cloud deployment

Use a disposable training project, never a company or production project. Billing
and API quotas apply. CI runs without GCP; do this only after the local and CI labs
work. Commands below are for Bash in Cloud Shell. You need permission to enable
APIs, create identities, configure their IAM and create a registry. Do not download
service account keys or commit credentials.

## 1. Set up the training project

```bash
export PROJECT_ID="your-training-project-id"
export REGION="us-central1"
export GAR_REPOSITORY="opsbuddy"
export CLOUD_RUN_SERVICE="opsbuddy"
gcloud config set project "$PROJECT_ID"
gcloud services enable run.googleapis.com artifactregistry.googleapis.com iam.googleapis.com iamcredentials.googleapis.com sts.googleapis.com
export PROJECT_NUMBER="$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')"
```

Choose **one** registry/runtime provision method (Terraform or gcloud), not both.
For Terraform, use Application Default Credentials available in your authorized
environment (locally: `gcloud auth application-default login`).

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with the actual project ID, region and repository name.
terraform init
terraform fmt -check
terraform validate
terraform plan -out=training.tfplan
# Review plan with the trainer before creating billable resources.
terraform apply training.tfplan
cd ..
```

Alternatively, skip Terraform and create the same resources with:

```bash
gcloud artifacts repositories create "$GAR_REPOSITORY" --repository-format=docker --location="$REGION"
gcloud iam service-accounts create opsbuddy-runtime --display-name="OpsBuddy training runtime"
```

The runtime service account needs no extra project roles for demo mode.

## 2. Configure keyless GitHub authentication

Create a dedicated deployment identity, then grant the minimum required scope.
Only the intended repository's immutable ID (1507296852) and main branch are allowed
by this provider. This is for the original cchakradhar/github-actions repository;
if you fork it, use the fork's actual repository ID and update the principal.

```bash
export POOL="opsbuddy-github"
export PROVIDER="github-main"
export DEPLOY_SA="opsbuddy-deployer@$PROJECT_ID.iam.gserviceaccount.com"
export RUNTIME_SA="opsbuddy-runtime@$PROJECT_ID.iam.gserviceaccount.com"
export REPOSITORY_ID="1507296852"

gcloud iam service-accounts create opsbuddy-deployer --display-name="OpsBuddy GitHub deployment"

gcloud iam workload-identity-pools create "$POOL" --location=global --display-name="OpsBuddy training GitHub pool"
gcloud iam workload-identity-pools providers create-oidc "$PROVIDER" \
  --location=global --workload-identity-pool="$POOL" \
  --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository_id=assertion.repository_id" \
  --attribute-condition="assertion.repository_id=='$REPOSITORY_ID' && assertion.ref=='refs/heads/main'"

export WIF_PROVIDER="projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/$POOL/providers/$PROVIDER"

gcloud iam service-accounts add-iam-policy-binding "$DEPLOY_SA" \
  --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/projects/$PROJECT_NUMBER/locations/global/workloadIdentityPools/$POOL/attribute.repository_id/$REPOSITORY_ID"

gcloud artifacts repositories add-iam-policy-binding "$GAR_REPOSITORY" \
  --location="$REGION" --role=roles/artifactregistry.writer --member="serviceAccount:$DEPLOY_SA"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --role=roles/run.developer --member="serviceAccount:$DEPLOY_SA"

gcloud iam service-accounts add-iam-policy-binding "$RUNTIME_SA" \
  --role=roles/iam.serviceAccountUser --member="serviceAccount:$DEPLOY_SA"
```

The Cloud Run Developer project-level grant is convenient for initial service creation
in this dedicated training project. In shared environments use narrower service-scoped
access after the service is created. Do not grant Owner/Editor. The administrator
must ensure the Cloud Run service has no public invoker grant. If setting the
service's authentication policy requires a separate permission, have the administrator
configure it instead of broadening the student's deployment role.

## 3. Configure GitHub environment variables

Go to repository **Settings > Environments > New environment**, name it
`training`. Restrict deployment to main and require approval if your plan supports it.
Under the training environment's variables (or repository Settings > Secrets
and variables > Actions > Variables), add:

| Variable | Value |
|---|---|
| GCP_PROJECT_ID | Your project ID |
| GCP_REGION | us-central1 (or your region) |
| GAR_REPOSITORY | opsbuddy |
| CLOUD_RUN_SERVICE | opsbuddy |
| GCP_RUNTIME_SA | The RUNTIME_SA variable printed above |
| GCP_DEPLOY_SA | The DEPLOY_SA variable printed above |
| GCP_WIF_PROVIDER | The full WIF_PROVIDER resource name |

Print the three non-secret identity identifiers with `printf '%s\n' "$RUNTIME_SA" "$DEPLOY_SA" "$WIF_PROVIDER"`.
No service account key or Gemini API key is needed for CD. This deploys offline demo mode.
Wait for IAM changes to propagate if the first run fails.

## 4. Run CI/CD

In GitHub: **Actions > DevSecOps CI and optional Cloud Run CD > Run workflow**.
Choose main, check **Deploy to a configured GCP training project**, and start.
Wait for every quality and scan stage to pass. The last job pushes the scanned image
to Artifact Registry and deploys it to Cloud Run.

Never enable deployment or set real cloud secrets until you have reviewed the code.
The deploy identity should not have access outside the training project.

## 5. Test and troubleshoot

Authorize a specific tester with Cloud Run Invoker (an administrator must run this):
```bash
gcloud run services add-iam-policy-binding "$CLOUD_RUN_SERVICE" --region="$REGION" \
  --member="user:your-authorized-email@example.com" --role=roles/run.invoker
```

As that authorized tester, use:
```bash
URL="$(gcloud run services describe "$CLOUD_RUN_SERVICE" --region="$REGION" --format='value(status.url)')"
curl --fail -H "Authorization: Bearer $(gcloud auth print-identity-token)" "$URL/health"
gcloud run services logs read "$CLOUD_RUN_SERVICE" --region="$REGION" --limit=20
```

If a workflow fails:
- Tests / scans: inspect the named job; fix the finding rather than bypassing the gate.
- WIF: verify issuer, repo ID, main-branch assertion, pool resource and binding.
- Registry 403: confirm the writer grant on the exact Artifact Registry repository.
- Deploy permission: confirm Cloud Run Developer and Service Account User on the runtime identity.
- Cloud Run health: verify container port 8080, startup logs and revision status.

## 6. Cleanup (after saving genuine, redacted evidence)

Delete the deployed test Cloud Run service:
```bash
gcloud run services delete "$CLOUD_RUN_SERVICE" --region="$REGION"
```

If Terraform created the registry and runtime SA, review `terraform plan -destroy` and
then run `terraform destroy` from the terraform directory when ready. If created
manually, delete only that training repository/runtime service account. Remove the
deployment identity, WIF pool and its IAM grants when no longer needed. Never delete
a shared project's unrelated resources. Check remaining costs and billing after cleanup.

Official references:
- https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines
- https://github.com/google-github-actions/auth
- https://docs.cloud.google.com/run/docs/deploying
