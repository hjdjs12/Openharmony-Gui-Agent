# CSDI_HW Server-Side Agent Design

## 1. Goal

This document describes the owned server-side agent backend inside `CSDI_HW/backend`.
Its role is to provide:

- task understanding
- task planning
- action decision
- experience reuse
- action orchestration
- metrics and audit output

## 2. Layers

### 2.1 Inference layer

Files:

- `backend/inference.py`
- `backend/prompt_builder.py`

Capabilities:

- `RuleBasedInferenceAdapter`
- `HttpInferenceAdapter`
- `OpenAICompatibleInferenceAdapter`

The adapter layer allows the backend to remain runnable without any external model while still preserving a future-compatible interface for real LLM/VLM services.
The backend also exposes prompt-preview APIs so model-facing inputs can be inspected before any external inference service is called.

### 2.2 Planning layer

Files:

- `backend/planner.py`
- `backend/models.py`

Capabilities:

- converts task text into `TaskPlan`
- decomposes a task into structured `PlanStep` objects
- preserves inference summary and confidence inside the plan

### 2.3 Decision layer

Files:

- `backend/decider.py`
- `backend/strategy.py`

Capabilities:

- generates the next `ActionDecision`
- supports multi-turn decision loops
- applies max-decision-step budget control

### 2.4 Memory layer

Files:

- `backend/memory.py`
- `backend/plan_cache.py`

Capabilities:

- persists experience records
- caches task plans
- allows repeated tasks to reuse prior structure or actions

### 2.5 Optimization and observability layer

Files:

- `backend/context_builder.py`
- `backend/run_audit.py`
- `backend/decision_log.py`
- `backend/metrics.py`

Capabilities:

- compresses raw observation into a smaller context summary
- extracts focus-window hints and compression statistics for cloud-assisted optimization
- records run lifecycle events
- records decision logs
- exposes metrics such as:
  - total runs started
  - total runs finished
  - total decisions
  - total memory hits
  - context compression ratio

### 2.6 Orchestration and service layer

Files:

- `backend/simulated_runner.py`
- `backend/orchestrator.py`
- `backend/agent_server.py`

Capabilities:

- builds simulated action queues from plans
- supports single-task orchestration
- supports batch orchestration
- supports action enqueue into device queues
- exposes HTTP APIs for:
  - device registration
  - action polling
  - reporting
  - direct inference
  - direct context optimization
  - composite analysis
  - preview decision
  - multi-step preview decision
  - batch preview validation
  - scenario regression matrix
  - regression report export
  - regression report export API
  - capabilities self-description API
  - prompt preview API
  - route catalog API
  - route catalog export
  - route spec export
  - task registry API
  - task catalog export
  - run start / decide / finish
  - orchestration start / batch / decide / finish
  - model info
  - metrics
  - audits

## 3. Validation artifacts

The server-side backend has local validation artifacts:

- `task_traces/agent_pipeline_probe.json`
- `task_traces/agent_server_probe.json`
- `task_traces/http_model_probe.json`
- `task_traces/agent_optimization_probe.json`
- `task_traces/agent_cache_probe.json`
- `task_traces/agent_simulation_probe.json`
- `task_traces/agent_queue_probe.json`
- `task_traces/orchestrator_probe.json`
- `task_traces/agent_batch_probe.json`
- `task_traces/agent_multiturn_probe.json`
- `task_traces/backend_benchmark_probe.json`
- `task_traces/agent_inference_probe.json`
- `task_traces/context_optimization_probe.json`
- `task_traces/agent_analysis_probe.json`
- `task_traces/agent_preview_probe.json`
- `task_traces/agent_preview_sequence_probe.json`
- `task_traces/agent_preview_batch_probe.json`
- `task_traces/agent_regression_matrix_probe.json`
- `task_traces/agent_regression_report_probe.json`
- `task_traces/agent_capabilities_probe.json`
- `task_traces/agent_prompt_preview_probe.json`
- `task_traces/agent_routes_probe.json`
- `task_traces/agent_routes_catalog_probe.json`
- `task_traces/agent_routes_spec_probe.json`
- `task_traces/agent_tasks_probe.json`
- `task_traces/backend_validation_summary.json`
- `task_traces/backend_capability_report.json`
- `backend_regression_report.md`
- `backend_api_catalog.md`
- `backend_api_spec.json`
- `backend_task_catalog.md`

Automated test command:

```powershell
python -m unittest CSDI_HW.backend.test_agent_backend
```

## 4. Current boundary

The server-side agent backend is implemented as a complete basic version.

The remaining non-closed part of the whole project is not on the server side.
It is on the device side:

- unstable main-app device-cloud runtime loop
- unstable positive proof for device-side action execution
- incomplete final closure of on-device local privileged control
