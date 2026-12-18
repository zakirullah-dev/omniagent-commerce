# Which Terraform and which plugins ("providers") this folder needs.
terraform {
  required_version = ">= 1.17.0, < 2.0.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 5.16"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }

  # Where Terraform keeps its memory ("state") once we switch cloud on (ADR 0006).
  # The real values are given at `terraform init` time. Not used yet: we run init -backend=false.
  backend "azurerm" {}
}