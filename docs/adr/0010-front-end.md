# ADR 0010: Front-end framework

Status: Accepted
Date: 2026-12-11

## Context
We need a shopper chat widget embedded in client storefronts, and an operations console plus store-associate app.

## Decision
- Next.js (App Router) with TypeScript for the console and store app (services/console).
- The widget (services/widget) is built as a web component so any storefront can embed it with one script tag; Next.js hosts its demo page.
- Gradio is used only for internal demos, never for clients.
- Accessibility target: WCAG 2.2 AA, checked in CI.
- The front ends call only the gateway API; they never hold model or client-system keys.

## Why
- Next.js is widely used and well supported; a web component works on Shopify and custom sites alike.

## Consequences
- Adds a Node.js toolchain (pnpm) to the monorepo and CI.
- Front-end work starts in Phase 6; this ADR only fixes the choice.
