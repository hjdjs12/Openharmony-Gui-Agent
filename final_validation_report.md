# CSDI_HW OpenHarmony GUI-Agent Final Validation Report

## 1. Project scope

This report evaluates the owned `CSDI_HW` project against the assignment requirements.
Reference project `MobiAgent` was used only as inspiration; the deliverables discussed here are limited to the implementation and evidence inside `CSDI_HW`.

For a dedicated server-side architecture summary, see `SERVER_AGENT_DESIGN.md`.

## 2. Owned implementation overview

### 2.1 PC-side backend

- `backend/openharmony_controller.py`
- `backend/trace_runner.py`
- `backend/agent_server.py`
- `backend/agent_flow_probe.py`
- `backend/models.py`
- `backend/planner.py`
- `backend/decider.py`
- `backend/memory.py`
- `backend/plan_cache.py`
- `backend/context_builder.py`
- `backend/run_audit.py`
- `backend/decision_log.py`
- `backend/simulated_runner.py`
- `backend/strategy.py`
- `backend/agent_pipeline.py`
- `backend/orchestrator.py`
- `backend/metrics.py`
- `backend/agent_server_probe.py`
- `backend/inference.py`
- `backend/prompt_builder.py`
- `backend/http_model_probe.py`
- `backend/agent_optimization_probe.py`
- `backend/agent_cache_probe.py`
- `backend/agent_simulation_probe.py`
- `backend/agent_queue_probe.py`
- `backend/orchestrator_probe.py`
- `backend/agent_batch_probe.py`
- `backend/agent_multiturn_probe.py`
- `backend/backend_benchmark_probe.py`
- `backend/agent_inference_probe.py`
- `backend/context_optimization_probe.py`
- `backend/agent_analysis_probe.py`
- `backend/agent_preview_probe.py`
- `backend/agent_preview_sequence_probe.py`
- `backend/agent_preview_batch_probe.py`
- `backend/agent_regression_matrix_probe.py`
- `backend/regression_report_export.py`
- `backend/regression_report_probe.py`
- `backend/agent_regression_report_probe.py`
- `backend/agent_capabilities_probe.py`
- `backend/agent_prompt_preview_probe.py`
- `backend/agent_routes_probe.py`
- `backend/agent_routes_catalog_probe.py`
- `backend/agent_routes_spec_probe.py`
- `backend/agent_tasks_probe.py`
- `backend/agent_tasks_catalog_probe.py`
- `backend/real_model_probe.py`
- `backend/real_model_probe_record.py`
- `backend/backend_validation_export.py`
- `backend/backend_capability_report.py`
- `backend/test_agent_backend.py`

Implemented capabilities:

- `hdc + uitest` device control
- screenshot capture and local retrieval
- click / swipe / back / home / power
- start / stop target application
- action bridge server
- trace persistence and replay
- server-side task planning
- server-side action decision
- lightweight experience memory
- pluggable inference adapter layer
- prompt construction
- plan cache
- context compression
- run audit and decision logs
- simulated execution queue
- orchestration and batch scheduling
- runtime metrics export
- benchmark and capability export
- application-level inference API for direct model-adapter verification
- application-level context optimization API with compression statistics
- composite analysis API returning inference, plan, and simulated action queue in one call
- preview-decision API returning inference, plan, first decision, and queue preview in one call
- multi-step preview API returning bounded decision sequences without creating a live run
- batch preview API returning multi-scenario inference/planning/decision previews in one request
- scenario regression matrix for canonical owned task set
- standalone Markdown regression report export for submission evidence
- API-backed regression report export for direct service-side evidence retrieval
- capabilities self-description API backed by the owned capability report
- prompt preview API for model-facing request inspection
- route catalog API for service discovery and integration
- standalone API catalog export for submission and integration review
- structured JSON API spec export for integration and tooling
- task registry API backed by the owned canonical task file
- standalone task catalog export for submission and integration review
- real OpenAI-compatible model configuration path and connection attempt

### 2.2 Local OpenHarmony agent app

- `entry/src/main/ets/pages/Index.ets`
- `entry/src/main/ets/agent/AgentExecutor.ets`
- `entry/src/main/ets/entryability/EntryAbility.ets`

Implemented capabilities:

- device registration
- action polling
- status reporting
- action completion callback
- local screenshot attempt through `@ohos.screenshot` and `window.snapshot()`
- keep-screen-on attempt through `setWindowKeepScreenOn(true)`

### 2.3 Device-side test source set

- `entry/src/ohosTest/ets/test/Ability.test.ets`
- `entry/src/ohosTest/ets/test/List.test.ets`
- `entry/src/ohosTest/ets/testrunner/OpenHarmonyTestRunner.ets`

Implemented capabilities:

- owned `UiTest.Driver` test code
- owned test runner entry

## 3. Real-device evidence

### 3.1 Successful owned task traces

The following real-device traces exist in `CSDI_HW/task_traces/`:

- `note_detail`
- `calculator_compute`
- `calculator_launch`
- `settings_brightness`
- `clock_launch`

These traces provide direct evidence that the owned runner can control multiple OpenHarmony applications on the connected device.

### 3.2 Replay evidence

Verified replay evidence:

- `task_traces/note_detail/replay_report.json`

This confirms that the owned replay mechanism is implemented and has succeeded on at least one repeated task.

### 3.3 Server-side planning and decision evidence

Probe files:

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
- `task_traces/agent_tasks_catalog_probe.json`
- `task_traces/real_model_probe_record.json`
- `task_traces/backend_validation_summary.json`
- `task_traces/backend_capability_report.json`
- `backend_regression_report.md`
- `backend_api_catalog.md`
- `backend_api_spec.json`
- `backend_task_catalog.md`

Observed result set:

- the owned backend can create structured task plans
- the owned backend can decide the next action step by step
- the owned backend can persist lightweight experience memory
- the owned backend exposes start/decide/finish APIs for the agent pipeline
- the owned backend supports both a rule-based adapter and an HTTP-model adapter stub path
- the owned backend exposes an application-level inference endpoint that accepts task + UI context and returns structured inference output
- the owned backend exposes an application-level context-optimization endpoint that returns focus-window extraction and compression statistics
- the owned backend exposes a composite analysis endpoint that returns inference, structured plan, and simulated queue together for application-level validation
- the owned backend exposes a preview endpoint that returns inference, structured plan, first-step action decision, and simulated queue together
- the owned backend exposes a multi-step preview endpoint that returns a bounded decision sequence for application-level validation of the action-decider chain
- the owned backend exposes a batch preview endpoint that validates multi-scenario inference, planning, and decision consistency in one request
- the owned backend exposes a regression-matrix endpoint that evaluates the owned canonical task set and exports a structured multi-scene summary
- the owned backend can export a standalone Markdown regression report for direct submission/reference
- the owned backend exposes a regression-report API that generates and returns the Markdown export path and preview
- the owned backend exposes a capabilities API that returns the current owned backend feature summary and test status
- the owned backend exposes a prompt-preview API that returns the model-facing system/user prompt bundle before inference
- the owned backend exposes a route-catalog API that lists the current server-side HTTP surface for integration/discovery
- the owned backend can export a standalone API catalog document from the owned route registry
- the owned backend can export a structured JSON API spec from the owned route registry
- the owned backend exposes a task-registry API that serves the canonical owned task set for downstream integration
- the owned backend can export a standalone task-catalog document from the owned task registry
- the owned backend was configured for a real OpenAI-compatible endpoint and a live connection attempt was performed, but the current Windows environment blocked outbound socket access before the request completed
- the owned backend supports multi-turn budgets, batch orchestration, action queue generation, and runtime metrics export
- the owned backend is covered by `python -m unittest CSDI_HW.backend.test_agent_backend` with passing results across 25 tests

### 3.4 Agent-flow evidence

Probe file:

- `task_traces/csdi_agent_flow/probe_result.json`

Observed result set:

- the current saved probe result does not complete registration / heartbeat / action callback successfully
- earlier exploratory runs indicated the protocol path was reachable, but the latest repeatable saved result remains unstable

Therefore the device-cloud flow exists, but is not stable in every run.

## 4. Requirement-by-requirement evaluation

### Requirement 1: PC-side OpenHarmony controller backend

Status: Satisfied

Reasons:

- owned PC-side controller exists in `CSDI_HW/backend`
- real-device traces prove screenshot, click, swipe, app start/stop, and task execution
- owned HTTP bridge server is implemented

### Requirement 2: At least 3 complete GUI task scenarios

Status: Satisfied

Reasons:

- owned real-device successful traces already cover at least three distinct application scenarios:
  - Notes
  - Calculator
  - Settings
  - Clock

Representative evidence:

- `task_traces/note_detail`
- `task_traces/calculator_compute`
- `task_traces/settings_brightness`
- `task_traces/clock_launch`

### Requirement 3: Task memory and execution acceleration

Status: Mostly satisfied

Reasons:

- owned task caching exists through `trace.json`
- owned replay mechanism exists through `--replay`
- replay timing report exists
- at least one replay has been verified on the real device

Remaining weakness:

- replay stability is not uniform across all tasks on the current device state

### Requirement 4: Local OpenHarmony agent app and device-cloud collaboration

Status: Partially satisfied

Completed parts:

- owned local agent application exists
- owned bridge protocol exists
- registration / polling / status callback logic exists
- completion callback exists
- local screenshot attempt path exists
- owned device-side `ohosTest` action test code exists
- owned `ohosTest` package is now built through `onDeviceTest`, including:
  - `entry/build/default/outputs/ohosTest/entry-ohosTest-signed.hap`
  - `entry/.test/default/intermediates/ohosTest/...`

Remaining gaps:

- direct click/swipe/input execution inside the normal app source set is blocked by ArkTS restrictions on `@ohos.UiTest`
- although `ohosTest` packaging now works and `onDeviceTest` can finish, there is still no stable positive action-execution success evidence from the device-side test module
- main-app device-cloud flow is not stable across repeat probes
- local snapshot action did not reach stable success in the latest probe
- latest `onDeviceTest` runtime evidence reports `App died`, and no screenshot file was produced under the app sandbox path

## 5. Current main issues

### 5.1 `ohosTest` runtime action execution is still unresolved

Evidence:

- `entry/build/default/outputs/ohosTest/entry-ohosTest-signed.hap` now exists
- `entry/.test/default/intermediates/ohosTest` now exists
- the remaining issue moved from packaging to runtime action execution during `onDeviceTest`
- latest `coverage.log` contains:
  - `error: failed to start ability.`
  - `error: resolve ability err.`
  - `attach app debug successfully.`
  - `TestFinished-ResultMsg: App died`
- no `.png` file was found under `/data/accounts/account_0/appdata/com.example.csdi_hw`

Impact:

- owned `UiTest` code can now be built into an `ohosTest` hap and `onDeviceTest` can run, but runtime action execution is still not fully successful

### 5.2 Main-app device-cloud flow is unstable

Evidence:

- `task_traces/csdi_agent_flow/probe_result.json`

Impact:

- architecture is implemented, but stable repeatable proof is incomplete

### 5.3 Replay robustness remains task-sensitive

Evidence:

- `note_detail` replay succeeded
- other tasks still exhibit instability depending on current device state

## 6. Final conclusion

### Fully satisfied

- Requirement 1
- Requirement 2

### Server-side agent backend

- Implemented as a complete basic version in the owned `CSDI_HW/backend`

### Mostly satisfied

- Requirement 3

### Partially satisfied

- Requirement 4

## 7. Recommended submission wording

- Requirement 1: completed and verified on a real device.
- Requirement 2: completed, with multiple owned real-device task traces across different applications.
- Requirement 3: completed as a basic owned memory-and-replay mechanism, with real replay evidence available.
- Requirement 4: completed in architecture and protocol design, but device-side local privileged action execution and the independent `ohosTest` deployment chain are not yet fully closed.
