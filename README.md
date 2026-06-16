# CSDI_HW OpenHarmony GUI-Agent

This directory is the owned implementation for the assignment. It no longer relies on `MobiAgent` paths for its core deliverables.

For a direct requirement-by-requirement status summary, see `assignment_status.md`.
For a dedicated server-side design summary, see `SERVER_AGENT_DESIGN.md`.

## Layout

- `backend/openharmony_controller.py`
  PC-side OpenHarmony controller using `hdc + uitest`
- `backend/agent_server.py`
  Device registration, action queue, completion callback, and report bridge
- `backend/agent_pipeline.py`
  Owned server-side planning and action-decision pipeline
- `backend/planner.py`
  Rule-based task planner
- `backend/decider.py`
  Rule-based action decider
- `backend/memory.py`
  Lightweight experience memory
- `backend/trace_runner.py`
  Multi-step task runner with screenshot trace capture and replay
- `tasks/openharmony_tasks.json`
  Owned task definitions for the assignment scenarios
- `entry/src/main/ets/pages/Index.ets`
  OpenHarmony local agent app UI and polling client

## Run the PC backend

```powershell
python CSDI_HW\backend\agent_server.py
```

Health check:

```powershell
curl http://127.0.0.1:9000/healthz
```

## Run a task on a connected device

```powershell
python CSDI_HW\backend\trace_runner.py --device-id 150100424a5444345209d957bea8b900 --task settings_brightness
```

Replay the same task:

```powershell
python CSDI_HW\backend\trace_runner.py --device-id 150100424a5444345209d957bea8b900 --task settings_brightness --replay
```

## Build and install the local agent app

Build artifact:

- `entry/build/default/outputs/default/entry-default-signed.hap`

Install:

```powershell
hdc install -r C:\Users\wlx\csdi\CSDI_HW\entry\build\default\outputs\default\entry-default-signed.hap
```

Launch:

```powershell
hdc shell aa start -a EntryAbility -b com.example.csdi_hw
```

## Current scope

Implemented now:

- PC-side control backend
- Task trace capture
- Replay mechanism
- Server-side task planning and action decision pipeline
- Lightweight experience memory
- Device registration
- Action polling
- Action completion callback
- Status reporting
- Local screenshot capture attempt through `@ohos.screenshot` and `window.snapshot()`

Owned task definitions now include:

- `settings_brightness`
- `note_detail`
- `note_launch`
- `calculator_compute`
- `calculator_launch`
- `clock_launch`
- `csdi_agent_ui`

Real-device traces verified in the CSDI_HW path:

- `note_detail`
- `calculator_compute`
- `calculator_launch`
- `settings_brightness`
- `clock_launch`

Replay evidence currently verified in the CSDI_HW path:

- `note_detail`
  - replay report recorded in `task_traces/note_detail/replay_report.json`

Server-side planning/decision evidence:

- `task_traces/agent_pipeline_probe.json`

Device-state-sensitive scenario currently implemented but not yet stably re-verified:

- `csdi_agent_ui`

## Local agent execution notes

- The standard application source set can compile and run screenshot-related APIs such as `@ohos.screenshot` and `window.snapshot()`.
- The main ability now also attempts `window.setWindowKeepScreenOn(true)` to reduce screen-off regression during agent execution.
- The standard application source set cannot directly use `@ohos.UiTest.Driver` for tap/swipe/input in production source files; ArkTS restricts those APIs to testing directories.
- The CSDI_HW project now also includes a `src/ohosTest` UI-driver test path intended for device-side action execution within the project's own test source set.
- The CSDI_HW project now also includes a custom `src/ohosTest/ets/testrunner/OpenHarmonyTestRunner.ets`.
- Therefore the current CSDI_HW local agent can:
  - register itself
  - poll actions
  - report status
  - send action completion callbacks
  - attempt local snapshot capture
- The current CSDI_HW local agent still cannot perform privileged local click/swipe/input through a normal app sandbox without an additional privileged binding strategy.
- The `ohosTest` route is the current owned strategy for device-side click/swipe/input execution, but its independent test-module packaging/install chain is still being resolved.

Still pending for full assignment closure:

- Privileged screenshot capture inside the local OpenHarmony app
- Privileged local action execution inside the local OpenHarmony app
- Stronger repeated-task acceleration evidence on the owned runner
