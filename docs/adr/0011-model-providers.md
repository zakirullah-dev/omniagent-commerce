# ADR 0011: Model providers and data retention

Status: Accepted
Date: 2026-12-11

## Context
Agents need large language models. Shopper messages can contain personal data, so provider data-retention and training terms matter, and the platform must not depend on one provider.

## Decision
- Primary provider: Anthropic Claude API. Per Anthropic's docs (checked 2026-12-11), API content is not retained by default and is not used for training without permission; some newest model series require 30-day retention, and zero data retention is available on request per organization.
- Secondary provider: Azure OpenAI in the same Azure region, for failover and for tenants that need in-region processing. Its retention and abuse-monitoring terms must be checked before use.
- All calls go through the model router in the gateway. Each tenant's config lists the allowed providers and models.
- PII is redacted or tokenised before any prompt leaves the platform.
- Local and CI use the model stub server; no real model calls in tests.
- Provider, model and version are stamped on every thread and trace.

## Why
- Two providers avoid a single point of failure and give clients a choice.
- Retention terms become a documented, per-tenant decision, not an accident.

## Consequences
- Prompts must be tested on both providers (multimodel eval suite).
- Retention terms change; re-check them at each tenant onboarding.
