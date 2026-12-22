# Student learning journal and interview practice

This is an AI-assisted starter created for guided learning. It is not evidence of
professional experience or of tasks independently completed by a student.
Only mark a task complete after you have run it, explained the output and recorded
your own changes. Do not fabricate commit history, screenshots or deployment evidence.

| Milestone | Practical assignment | Evidence to add yourself |
|---|---|---|
| 1 | Clone, create a branch, run the UI and API, add a new rule for a DNS error | Your PR, test output and explanation |
| 2 | Break a test on a feature branch, inspect the failed CI job, fix and rerun | Failed then passing workflow links |
| 3 | Explain Bandit, pip-audit and Trivy; inspect results and fix a finding if one exists | Scan output and reasoning (no invented findings) |
| 4 | Build and run Docker; compare image and container; inspect logs and non-root UID | Commands and actual outputs |
| 5 | Deploy kind/local Kubernetes, scale to 3 then back to 2 Pods, and debug a bad image tag in a local test cluster | Pod events, rollout and rollback evidence |
| 6 | With a trainer-approved training project, provision the registry with Terraform and configure keyless CD | Redacted plan and actual deploy workflow URL |
| 7 | Run a Gemini request with a synthetic log (optional); contrast offline and model output | Real mode/result and limitations |
| 8 | Write a brief incident report and explain the architecture | Your own README update and demo |

## Interview questions

1. What is CI compared to CD? Why does the Cloud Run deployment require manual opt-in?
2. What happens on a pull request that fails a unit test?
3. What is the difference between source code scanning, dependency scanning and container image scanning?
4. Why do we use a SHA-tagged image and scan before publishing?
5. What does the non-root Docker user protect against?
6. Why are liveness and readiness probes different? What does ClusterIP do?
7. How does workload identity federation avoid long-lived service account keys?
8. Why should production logs not be passed to an LLM without approved controls?
9. How does demo mode differ from Gemini mode? What happens when Gemini is unavailable?
10. How would you diagnose an ImagePullBackOff or a failing deployment?

## Track your work

Use one section per activity: date, objective, exact command or PR link, observation,
what went wrong, fix and learning. Add real evidence only. Redact credentials and personal information.
