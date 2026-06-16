# CSDI_HW Assignment Status

This file summarizes the current implementation status against the assignment requirements, using only evidence from the owned `CSDI_HW` project and the connected real device.

## Requirement 1: PC-side OpenHarmony controller backend

Status: Satisfied

Owned implementation:

- `backend/openharmony_controller.py`
- `backend/agent_server.py`
- `backend/trace_runner.py`
- `backend/agent_pipeline.py`
- `backend/planner.py`
- `backend/decider.py`
- `backend/memory.py`

Verified abilities:

- screenshot through `hdc + uitest`
- click
- swipe
- back / home / power
- start ability
- stop app
- action queue and report bridge
- server-side task planning
- server-side action decision
- lightweight experience-memory persistence

## Requirement 2: At least 3 complete GUI task scenarios

Status: Satisfied

Owned task definitions:

- `settings_brightness`
- `note_detail`
- `note_launch`
- `calculator_compute`
- `calculator_launch`
- `clock_launch`
- `csdi_agent_ui`

Owned real-device successful traces:

- `task_traces/note_detail`
- `task_traces/calculator_compute`
- `task_traces/calculator_launch`
- `task_traces/settings_brightness`
- `task_traces/clock_launch`

## Requirement 3: Task memory and execution acceleration

Status: Mostly satisfied

Owned implementation:

- trace caching via `trace.json`
- replay mode via `--replay`
- timing report generation for record/replay

Owned replay evidence:

- `task_traces/note_detail/replay_report.json`

Owned planning/decision evidence:

- `task_traces/agent_pipeline_probe.json`

Strict gap:

- replay robustness is not yet stable across all tasks on the current device state

## Requirement 4: Local OpenHarmony agent app and device-cloud collaboration

Status: Partially satisfied

Owned implementation:

- local agent app in `entry/src/main`
- backend bridge in `backend/agent_server.py`
- local screenshot attempt through `@ohos.screenshot` and `window.snapshot()`
- action polling
- completion callback
- status reporting
- keep-screen-on attempt in `EntryAbility`
- `onDeviceTest` execution path in the owned project

Owned test-side action executor path:

- `entry/src/ohosTest/ets/test/Ability.test.ets`
- `entry/src/ohosTest/ets/testrunner/OpenHarmonyTestRunner.ets`

Owned real-device agent-flow evidence:

- `task_traces/csdi_agent_flow/probe_result.json`
  - at least one earlier probe succeeded in device registration / heartbeat / action polling / completion callback
  - the latest probe failed, showing the device-cloud flow is not yet stable

Strict gap:

- direct device-side click/swipe/input in the main app source set is blocked by ArkTS restrictions on `@ohos.UiTest`
- the independent `ohosTest` package can now be built and `onDeviceTest` can run, but runtime test execution still lacks stable positive proof that device-side action calls succeeded
- local screenshot action returned `unsupported` in the latest main-app probe

## Main external blocker

The connected device repeatedly returns to `ScreenLockWindow`, which affects:

- third distinct app validation
- main-app foreground stability
- replay stability
- screenshot persistence reliability in some states
