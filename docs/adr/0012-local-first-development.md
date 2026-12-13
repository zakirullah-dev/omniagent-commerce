# ADR 0012: Local-first development

Status: Accepted
Date: 2026-12-12

## Context
The plan (v1.0, Phase 0.4) said to create a cloud dev environment with Terraform in weeks 1 to 2. A cloud environment costs money every month, even when nobody uses it. Right now one person is building the platform on a laptop (WSL + Docker), and Phases 0 to 4 do not need anything that only the cloud can give. ADR 0006 chose Azure as the cloud; this ADR decides *when* we start using it.

## Decision
- The local Docker Compose stack (Postgres, Redis, Qdrant, model stub, mock adapters) is the dev environment until a phase truly needs cloud.
- Phase 0.4: write the Terraform for the dev environment and check it with `terraform fmt`, `terraform validate` and `terraform plan`. Do NOT run `terraform apply` yet.
- Tests use the fake model stub, not a paid model API. Real model calls only for evaluations, prompt work and manual checks.
- Services read all connection settings from configuration, so the same code runs locally now and in the cloud later.
- Switch cloud on when a phase needs it: most likely Phase 5 (public webhooks for Shopify, WhatsApp, helpdesk) or Phase 6/7 (staging, load tests, client UAT). Earlier only with a written reason in a new ADR.
- On the first day of cloud: create a budget alert before any other resource, tag every resource, set spending caps on AI provider keys, and switch resources off when idle.

## Why
- Saves money: estimated $0 to $40 per month now (mostly AI API calls) instead of about $50 to $150 per month for a careful Azure dev environment. All figures are rough estimates.
- Faster feedback: everything starts with one command on the laptop, no waiting on cloud deploys.
- Still cloud-ready: the Terraform is written and checked, so switching on later is one `terraform apply`.

## Consequences
- Definition-of-done items that need a real staging environment (load tests, client UAT, staging drills) are deferred until cloud is switched on, and must be finished before any tenant goes live.
- `terraform plan` needs Azure sign-in to compare against a real subscription. Until then, `fmt` and `validate` are the checks that always run; `plan` runs once an Azure account is set up (planning creates nothing and costs nothing).
- Some cloud-only behaviour (managed identity, private networking, Kubernetes) is not exercised until cloud is switched on; expect a short setup phase then.
- Revisit this ADR at the start of Phase 5.
