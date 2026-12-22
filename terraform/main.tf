terraform {
  required_version = ">= 1.6"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = ">= 6.0, < 9.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_artifact_registry_repository" "opsbuddy" {
  location      = var.region
  repository_id = var.repository_id
  description   = "OpsBuddy training container images"
  format        = "DOCKER"
}

resource "google_service_account" "runtime" {
  account_id   = "opsbuddy-runtime"
  display_name = "OpsBuddy Cloud Run runtime (no project roles)"
}

output "registry" {
  value = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.opsbuddy.repository_id}"
}

output "runtime_service_account" {
  value = google_service_account.runtime.email
}
