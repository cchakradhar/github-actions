variable "project_id" {
  type        = string
  description = "An existing disposable GCP training project with billing enabled"
}

variable "region" {
  type        = string
  description = "Region for Artifact Registry"
  default     = "us-central1"
}

variable "repository_id" {
  type        = string
  description = "Docker repository name"
  default     = "opsbuddy"
}
