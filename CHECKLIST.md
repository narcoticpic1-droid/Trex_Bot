# Pre-Go-Live Checklist (Summary)

1. Code & tests

- [ ] All unit tests pass
- [ ] Integration tests (mocked) pass
- [ ] Backtest executed and metrics acceptable

2. Infrastructure

- [ ] DB (Postgres) provisioned and migrated
- [ ] Redis provisioned
- [ ] Monitoring (Prometheus & Grafana) configured
- [ ] Sentry or equivalent error tracking enabled

3. Security

- [ ] API keys stored in secret manager
- [ ] Exchange API keys have least privilege and IP restriction
- [ ] SSL/TLS enabled for dashboard & webhooks

4. Operations

- [ ] Backup and restore tested
- [ ] Emergency stop tested (both manual and remote)
- [ ] Runbook and contact list available

5. Trading specifics

- [ ] Paper trading results OK (>= threshold)
- [ ] Circuit breakers configured
- [ ] Human approval gate enabled for optimizer
