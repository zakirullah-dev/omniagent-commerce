# ADR 0006: Cloud provider

Status: Accepted
Date: 2026-12-11

## Context
Phase 0.4 needs a dev environment built from Terraform. The plan allows Azure or AWS. Most target clients run Microsoft stacks (SQL Server, Business Central, Microsoft 365).

## Decision
- Use Microsoft Azure for dev, staging and production.
- Services: AKS (Kubernetes), Azure Database for PostgreSQL Flexible Server 16, Azure Cache for Redis, Azure Blob Storage, Azure Key Vault, Virtual Network with private endpoints.
- Qdrant runs inside AKS (Helm chart) until a managed option is chosen in a later ADR.
- Terraform state lives in an Azure Storage account with locking.
- Dev uses the smallest sizes and can be destroyed and recreated from code.

## Why
- Fits the clients we target and our Azure AI experience.
- Azure OpenAI is available in the same region as the data if a tenant needs it.
- Every service above has a supported Terraform provider (azurerm).

## Consequences
- Infra code is Azure-specific. A move to AWS means rewriting infra/ modules, not services.
- Dev costs money while running. Destroy it when not in use.
- A client that requires AWS needs a new ADR.
