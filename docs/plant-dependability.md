# Current plant dependability and value evidence

Production remains on free hosting by explicit user choice. API idle sleep remains a provider limitation; the static application shell, labelled saved dashboard and read reconnection do not constitute an always-on service. Do not claim a 24/7 availability guarantee or fake runtime records to fill gaps.

## Recovery evidence

On 26 November 2026, snapshot `snap-fancy-darkness-a1odkf1b` of the Neon production branch was restored as isolated branch `br-bold-salad-a11agew0`. All 30 public tables matched the source by row counts and content fingerprints. Production was not replaced. The deployed verification result is in `backend/ops/recovery.json`; it is a point-in-time check, not continuous backup monitoring.

Neon returned “backup schedule creation is not enabled for this project” when daily retained snapshots were requested. Scheduled backups are therefore NOT configured. Repeat the manual snapshot and isolated restore before production migrations. Provider snapshots share the provider failure domain and are not an independent off-provider backup. Off-provider encrypted backup storage and a recurring job remain unconfigured until a destination and credentials are available.

## Staging boundary

Staging uses a separate Neon branch and a fresh database named `dsr_staging`, not its inherited production database. `DSR_ENVIRONMENT=staging` refuses unsafe database names before migrations. Only synthetic DEMO fixtures are seeded; staging rejects all mutations (the POST `/intelligence/ask` endpoint is a read-only evidence query and is permitted) and carries a persistent read-only banner. Use branch `staging` for staging deployment and promote the tested commit to `main` after CI and staging checks.

## Measurement definitions

* Preparation: operator explicitly selects Start preparation; the same server transaction that marks Ready closes the cycle. This is elapsed calendar time including pauses, not hands-on labour hours. Imported history does not create timed samples.
* Investigation: operator-reported engineering minutes, linked to an evidence description. It is not a browser dwell-time timer.
* Spare shortages: reported incidents and optional observed delay. Current stock below minimum is a separate snapshot exposure; zero logged incidents does not mean zero actual incidents.
* Record completeness: installation attribution and, for closed campaigns, removal actor and removal reason. This does not verify imported physical history.
* Runtime: recorded RUNNING/STOPPED intervals. An eight-hour confirmation target prompts each-shift checks; confirmations do not backfill prior runtime or infer downtime.
* Estimates: admin-entered historical average with sample count, completed period and source. Baseline minus observed current average is explicitly an estimate. Negative reduction is retained. No monetary savings are invented.

## Release and recovery procedure

1. Run unit, client, PostgreSQL migration/concurrency, normal/static build and proxy checks.
2. Snapshot the production branch before the migration; restore into a new branch with `finalize=false`, never over production.
3. Compare table counts and deterministic content fingerprints. Record the snapshot and verification time.
4. Deploy and verify the exact candidate on synthetic staging. Test mobile drill-down, navigation history, empty states and read-only rejection.
5. Promote the tested commit to production. Verify `/ready`, real dashboard data and the new measurement routes. Do not create fabricated plant transactions for smoke testing.

## Maintenance assistant and dashboard cleanup

The maintenance assistant remains deterministic and read-only, with no external model credentials or subscription. It can retain an explicitly shown line/position context, clear scope for plant-wide questions, read current inventory balances and completed spare-life samples, and return evidence, missing records, inspection topics and links. Manual spare-life averages are labelled estimates. It does not mutate runtime, stock or stand records or assert a root cause.

The dashboard retains all line/stand cards. The duplicate position list and decorative line illustration were removed; the selected stand opens below the board. Runtime coverage remains in Maintenance value; the homepage instead shows lines needing a state check. “UNKNOWN” is displayed as “Runtime not recorded,” with a link to the runtime register.

## 29 November 2026 manual line readings

The production API readiness check, dashboard data and legacy frontend API proxy returned HTTP 200. No failed deployment was found; Render free-tier idle wake-up remains. The shell now exposes Retry connection after a failed connection and reconnects on network return.

Each configured line has a manual process card: aluminium grade, UTS in MPa, emulsion concentration in percent, emulsion temperature in Celsius, stand-oil level (free-text sight-glass/normal/percentage notation) and oil grade. Entries are append-only snapshots with recorder and server save time. Missing fields stay null, not zero. Saving does not set mill runtime or invent sensor/process history. Recent history shows the latest ten snapshots. Authenticated admins/operators may record; public viewers may read. Staging still blocks writes.

Commands use durable receipts and a per-line lock plus expected-reading ID, so uncertain-response retries do not duplicate an entry and concurrent forms cannot silently replace each other. A later snapshot may have blank fields to represent missing observations.

Before this migration, Neon snapshot creation returned “snapshots limit exceeded.” The existing snapshot was retained. A new isolated branch `br-dry-poetry-a1p0z2fr` named `pre-line-process-20261129` preserves production at parent LSN `0/1F5F648`. Counts and content fingerprints matched all 34 public tables. This is a provider-local recovery copy, not an independent backup.
