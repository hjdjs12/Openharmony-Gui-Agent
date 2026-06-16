# Backend API Catalog

This document lists the owned server-side HTTP endpoints exposed by `CSDI_HW/backend/agent_server.py`.

| Route |
| --- |
| `/healthz` |
| `/api/v1/agent/action` |
| `/api/v1/agent/devices` |
| `/api/v1/agent/reports` |
| `/api/v1/agent/runs` |
| `/api/v1/agent/audits` |
| `/api/v1/agent/orchestrations` |
| `/api/v1/agent/metrics` |
| `/api/v1/agent/model/info` |
| `/api/v1/agent/capabilities` |
| `/api/v1/agent/prompt_preview` |
| `/api/v1/agent/infer` |
| `/api/v1/agent/context/optimize` |
| `/api/v1/agent/analyze` |
| `/api/v1/agent/preview` |
| `/api/v1/agent/preview_sequence` |
| `/api/v1/agent/preview_batch` |
| `/api/v1/agent/regression_matrix` |
| `/api/v1/agent/regression_report` |
| `/api/v1/agent/run/simulate` |
| `/api/v1/agent/run/start` |
| `/api/v1/agent/run/decide` |
| `/api/v1/agent/run/finish` |
| `/api/v1/agent/orchestrate/start` |
| `/api/v1/agent/orchestrate/batch` |
| `/api/v1/agent/orchestrate/decide` |
| `/api/v1/agent/orchestrate/finish` |
| `/api/v1/agent/orchestrate/enqueue` |

## Notes

- The catalog is generated from the owned backend route registry.
- It is intended for integration, testing, and submission review.
