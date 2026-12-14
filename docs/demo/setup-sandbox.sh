#!/usr/bin/env bash
set -euo pipefail

DEMO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE="$DEMO_ROOT/workspace"
REPO="$WORKSPACE/nebula-api"
STATE="$DEMO_ROOT/_state"

echo "Setting up dotfiles demo sandbox in $DEMO_ROOT ..."

rm -rf "$WORKSPACE" "$STATE"
mkdir -p \
  "$REPO/services/billing" \
  "$REPO/services/auth" \
  "$REPO/packages/ui" \
  "$REPO/docs/adr" \
  "$REPO/scripts" \
  "$REPO/bundles" \
  "$STATE/atuin" \
  "$STATE/zoxide" \
  "$STATE/logs"

# ---------------------------------------------------------------------------
# 1. Create realistic project files in nebula-api
# ---------------------------------------------------------------------------

cat > "$REPO/.gitignore" <<'EOF'
node_modules/
dist/
.env.local
*.log
.jj/
EOF

cat > "$REPO/.env.example" <<'EOF'
NODE_ENV=development
PORT=4000
STRIPE_WEBHOOK_SECRET=whsec_demo_placeholder
RATE_LIMIT_RPM=120
EOF

cat > "$REPO/README.md" <<'EOF'
# Nebula API

Event-driven billing and authentication workspace built for the dotfiles CLI showcase.

## Structure

- `services/billing` — invoicing, ledger entries, and webhook handlers
- `services/auth`    — session tokens and RBAC checks
- `packages/ui`      — Catppuccin-themed React components
- `docs/adr`         — Architecture Decision Records
- `scripts/`         — local deploy and seed helpers
EOF

cat > "$REPO/package.json" <<'EOF'
{
  "name": "nebula-api",
  "version": "0.5.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "bun run services/billing/webhook.ts",
    "test": "bun test",
    "lint": "eslint services packages",
    "build": "tsc --noEmit"
  }
}
EOF

cat > "$REPO/Cargo.toml" <<'EOF'
[package]
name = "nebula-worker"
version = "0.5.0"
edition = "2024"

[dependencies]
serde = "1.0"
tokio = { version = "1", features = ["full"] }
EOF

cat > "$REPO/packages/ui/theme.ts" <<'EOF'
export const catppuccinMocha = {
  base: "#1e1e2e",
  mantle: "#181825",
  text: "#cdd6f4",
  mauve: "#cba6f7",
  blue: "#89b4fa",
  green: "#a6e3a1",
  peach: "#fab387",
  red: "#f38ba8",
} as const;
EOF

cat > "$REPO/packages/ui/Button.tsx" <<'EOF'
import { catppuccinMocha } from "./theme";

export interface ButtonProps {
  label: string;
  variant?: "primary" | "ghost";
  onClick?: () => void;
}

// TODO: support keyboard shortcut hint badge on primary buttons
export function Button({ label, variant = "primary", onClick }: ButtonProps) {
  const bg = variant === "primary" ? catppuccinMocha.mauve : "transparent";
  return `<button style="background:${bg}">${label}</button>`;
}
EOF

cat > "$REPO/services/auth/session.ts" <<'EOF'
export interface SessionClaims {
  sub: string;
  orgId: string;
  roles: string[];
  expiresAt: number;
}

// TODO: rotate signing keys automatically via JWKS endpoint
export async function verifySessionToken(token: string): Promise<SessionClaims> {
  if (!token.startsWith("neb_")) {
    throw new Error("Invalid session token prefix");
  }
  return {
    sub: "usr_01J9DEMO",
    orgId: "org_nebula",
    roles: ["admin"],
    expiresAt: Date.now() + 3600_000,
  };
}

export async function revokeSession(sessionId: string): Promise<boolean> {
  return sessionId.length > 0;
}
EOF

cat > "$REPO/services/billing/invoice.ts" <<'EOF'
export interface LineItem {
  sku: string;
  quantity: number;
  unitCents: number;
}

export interface InvoiceSummary {
  subtotalCents: number;
  taxCents: number;
  totalCents: number;
}

// FIXME: pull regional tax rates from billing_tax_rules table
export async function calculateInvoiceTotal(
  items: LineItem[],
  taxRate = 0.08,
): Promise<InvoiceSummary> {
  const subtotalCents = items.reduce(
    (sum, item) => sum + item.quantity * item.unitCents,
    0,
  );
  const taxCents = Math.round(subtotalCents * taxRate);
  return {
    subtotalCents,
    taxCents,
    totalCents: subtotalCents + taxCents,
  };
}

export async function issueCreditNote(invoiceId: string, amountCents: number) {
  return { invoiceId, creditedCents: amountCents, status: "issued" as const };
}
EOF

cat > "$REPO/services/billing/ledger.ts" <<'EOF'
export interface LedgerEntry {
  id: string;
  accountId: string;
  deltaCents: number;
  currency: "USD" | "EUR";
}

// BUG: concurrent ledger writes need optimistic version locking
export async function recordLedgerEntry(entry: LedgerEntry): Promise<string> {
  if (entry.deltaCents === 0) {
    throw new Error("Zero-value ledger entries are not allowed");
  }
  return `led_${entry.id}`;
}
EOF

cat > "$REPO/services/billing/webhook.ts" <<'EOF'
export interface WebhookEvent {
  id: string;
  type: "invoice.paid" | "invoice.failed" | "subscription.updated";
  payload: Record<string, unknown>;
}

export async function handleBillingWebhook(event: WebhookEvent): Promise<string> {
  switch (event.type) {
    case "invoice.paid":
      return `settled:${event.id}`;
    case "invoice.failed":
      return `dunning:${event.id}`;
    default:
      return `ignored:${event.id}`;
  }
}
EOF

cat > "$REPO/docs/architecture.md" <<'EOF'
# Architecture Overview

Nebula API follows a modular monolith layout with strict domain boundaries:

1. **Auth** issues short-lived signed tokens (`services/auth`).
2. **Billing** tracks immutable ledger rows and Stripe webhooks (`services/billing`).
3. **UI Kit** exports shared Catppuccin design tokens (`packages/ui`).
EOF

cat > "$REPO/docs/adr/001-event-bus.md" <<'EOF'
# ADR 001: Outbox Pattern for Billing Events

- **Status:** Accepted
- **Decision:** Persist domain events inside the billing transaction before publishing.
- **Consequence:** Guarantees at-least-once delivery; consumers must be idempotent.
EOF

cat > "$REPO/docs/adr/002-rate-limits.md" <<'EOF'
# ADR 002: Sliding Window Rate Limits

- **Status:** Accepted
- **Decision:** Enforce 120 req/min per API key using a Redis sliding window counter.
EOF

cat > "$REPO/scripts/deploy.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
echo "Deploying nebula-api v0.5.0 to staging..."
EOF
chmod +x "$REPO/scripts/deploy.sh"

cat > "$REPO/scripts/seed.ts" <<'EOF'
// TODO: add deterministic fixture generator for multi-currency invoices
export async function seedDatabase(env: string): Promise<number> {
  console.log(`Seeding fixtures for ${env}`);
  return 42;
}
EOF

# Create a sample archive for demonstrating `extract` (OMZP::extract)
TMP_PACK="$STATE/_pack_tmp"
rm -rf "$TMP_PACK"
mkdir -p "$TMP_PACK/release-notes"
cat > "$TMP_PACK/release-notes/v0.5.0.md" <<'EOF'
# Nebula API v0.5.0 Release Notes
- Added Catppuccin UI theme tokens
- Hardened billing webhook idempotency
- Published ADR-002 rate-limit policy
EOF
cat > "$TMP_PACK/release-notes/checksums.txt" <<'EOF'
e3b0c44298fc1c149afbf4c8996fb924  nebula-api-0.5.0.tar.gz
EOF
tar -czf "$REPO/bundles/release-notes.tar.gz" -C "$TMP_PACK" release-notes
rm -rf "$TMP_PACK"

# ---------------------------------------------------------------------------
# 2. Initialize Git repo with realistic commits, tags, branches, and diff
# ---------------------------------------------------------------------------
cd "$REPO"
git init -q -b main
git config user.name "Radu"
git config user.email "radu@nebula.dev"
git config commit.gpgsign false
git config tag.gpgsign false

GIT_AUTHOR_DATE="2026-11-18T10:00:00Z" GIT_COMMITTER_DATE="2026-11-18T10:00:00Z" \
  git add .gitignore .env.example README.md package.json Cargo.toml
GIT_AUTHOR_DATE="2026-11-18T10:00:00Z" GIT_COMMITTER_DATE="2026-11-18T10:00:00Z" \
  git commit -q -m "chore: scaffold nebula-api workspace"

GIT_AUTHOR_DATE="2026-11-22T14:30:00Z" GIT_COMMITTER_DATE="2026-11-22T14:30:00Z" \
  git add services/auth packages/ui
GIT_AUTHOR_DATE="2026-11-22T14:30:00Z" GIT_COMMITTER_DATE="2026-11-22T14:30:00Z" \
  git commit -q -m "feat(auth): add session verification and Catppuccin UI kit"
git tag -a v0.4.0 -m "Release v0.4.0"

GIT_AUTHOR_DATE="2026-11-26T09:15:00Z" GIT_COMMITTER_DATE="2026-11-26T09:15:00Z" \
  git add services/billing
GIT_AUTHOR_DATE="2026-11-26T09:15:00Z" GIT_COMMITTER_DATE="2026-11-26T09:15:00Z" \
  git commit -q -m "feat(billing): implement invoices, ledger, and webhook handler"

GIT_AUTHOR_DATE="2026-11-30T16:45:00Z" GIT_COMMITTER_DATE="2026-11-30T16:45:00Z" \
  git add docs scripts bundles
GIT_AUTHOR_DATE="2026-11-30T16:45:00Z" GIT_COMMITTER_DATE="2026-11-30T16:45:00Z" \
  git commit -q -m "docs(adr): add architecture guide, ADRs, and release bundle"
git tag -a v0.5.0 -m "Release v0.5.0"

# Feature branch 1
git checkout -q -b feat/stripe-webhooks
cat >> "$REPO/docs/architecture.md" <<'EOF'

## Webhook Verification
All incoming Stripe webhooks require HMAC-SHA256 signature verification.
EOF
GIT_AUTHOR_DATE="2026-12-02T11:20:00Z" GIT_COMMITTER_DATE="2026-12-02T11:20:00Z" \
  git commit -q -am "feat(billing): document HMAC webhook signature verification"

# Feature branch 2
git checkout -q main
git checkout -q -b fix/retry-backoff
cat >> "$REPO/docs/adr/002-rate-limits.md" <<'EOF'
- **Retry Policy:** Exponential backoff with full jitter capped at 30 seconds.
EOF
GIT_AUTHOR_DATE="2026-12-03T15:10:00Z" GIT_COMMITTER_DATE="2026-12-03T15:10:00Z" \
  git commit -q -am "fix(billing): add exponential jitter retry policy to ADR-002"

# Return to main and create a clean working-tree diff + untracked file
git checkout -q main

cat > "$REPO/services/billing/webhook.ts" <<'EOF'
export interface WebhookEvent {
  id: string;
  signature: string;
  type: "invoice.paid" | "invoice.failed" | "subscription.updated";
  payload: Record<string, unknown>;
}

const processedEvents = new Set<string>();

export async function handleBillingWebhook(event: WebhookEvent): Promise<string> {
  if (!event.signature.startsWith("t=")) {
    throw new Error(`Invalid webhook signature for ${event.id}`);
  }
  if (processedEvents.has(event.id)) {
    return `duplicate:${event.id}`;
  }
  processedEvents.add(event.id);

  switch (event.type) {
    case "invoice.paid":
      return `settled:${event.id}`;
    case "invoice.failed":
      return `dunning:${event.id}`;
    default:
      return `ignored:${event.id}`;
  }
}
EOF

cat > "$REPO/services/billing/retry.ts" <<'EOF'
export async function computeBackoffMs(attempt: number, baseMs = 250): Promise<number> {
  const capped = Math.min(30_000, baseMs * 2 ** attempt);
  return Math.round(capped * 0.5);
}
EOF

# ---------------------------------------------------------------------------
# 3. Seed isolated Zoxide database (NEVER touches user's real zoxide DB)
# ---------------------------------------------------------------------------
export _ZO_DATA_DIR="$STATE/zoxide"
zoxide add "$REPO"
zoxide add "$REPO/services/billing"
zoxide add "$REPO/services/auth"
zoxide add "$REPO/packages/ui"
zoxide add "$REPO/docs/adr"
zoxide add "$REPO/scripts"
zoxide add "$REPO/services/billing"
zoxide add "$REPO/packages/ui"

# ---------------------------------------------------------------------------
# 4. Configure & seed isolated Atuin database (NEVER touches real history)
# ---------------------------------------------------------------------------
cat > "$STATE/atuin/config.toml" <<EOF
style = "compact"
enter_accept = true
auto_sync = false
update_check = false
show_help = true
history_filter = ["^\\\\s*#"]
db_path = "$STATE/atuin/history.db"
key_path = "$STATE/atuin/key"
session_path = "$STATE/atuin/session"

[sync]
records = false

[daemon]
enabled = false
EOF

export ATUIN_HOME="$STATE/atuin"
export ATUIN_CONFIG_DIR="$STATE/atuin"
export ATUIN_SESSION="01demo0000000000000000000001"

seed_atuin() {
  local cmd="$1"
  local dir="$2"
  local id
  id="$(cd "$dir" && atuin history start -- "$cmd")"
  atuin history end --exit 0 --duration 42000000 -- "$id" >/dev/null
}

seed_atuin "git l" "$REPO"
seed_atuin "lsd --tree --depth 2" "$REPO"
seed_atuin "rg 'TODO|FIXME|BUG' services/ packages/" "$REPO"
seed_atuin "ast-grep -p 'throw new Error(\$MSG)' services/" "$REPO"
seed_atuin "bat services/billing/invoice.ts" "$REPO"
seed_atuin "dust -d 2" "$REPO"
seed_atuin "git diff --stat" "$REPO"
seed_atuin "jj log" "$REPO"
seed_atuin "mise ls" "$REPO"
seed_atuin "tv todo-comments" "$REPO"
seed_atuin "fd -e ts" "$REPO"
seed_atuin "tldr fd" "$REPO"

# Also seed isolated Zsh history for zsh-autosuggestions & history-stat
cat > "$STATE/zsh_history" <<'EOF'
: 1764840000:0;git l
: 1764840010:0;l
: 1764840020:0;lt
: 1764840030:0;rg "TODO|FIXME|BUG" services/ packages/
: 1764840040:0;ast-grep -p 'throw new Error($MSG)' services/
: 1764840050:0;fd -e ts
: 1764840060:0;git s
: 1764840070:0;git ld
: 1764840080:0;jj log
: 1764840090:0;dust -d 2
EOF

echo "Sandbox ready at: $REPO"
