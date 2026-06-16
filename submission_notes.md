# CSDI_HW Submission Notes

## What is fully owned by CSDI_HW

- PC-side controller backend
- HTTP bridge server
- task trace runner
- server-side planning / decision pipeline
- lightweight experience memory
- owned task definitions
- local OpenHarmony agent app
- screenshot-attempt logic inside the local app
- `ohosTest` device-side action test code and custom test runner
- `ohosTest` build chain through `onDeviceTest`, including a generated signed test hap

## Real-device evidence currently available

- `task_traces/note_detail`
- `task_traces/calculator_compute`
- `task_traces/calculator_launch`
- `task_traces/settings_brightness`
- `task_traces/clock_launch`
- `task_traces/note_detail/replay_report.json`
- `task_traces/agent_pipeline_probe.json`
- `task_traces/agent_server_probe.json`

## Why some requirements are still only partially proven

- The connected device repeatedly returns focus to `ScreenLockWindow`.
- This affects:
  - third distinct app validation
  - main-app foreground stability
  - replay stability on some tasks
  - main-app registration verification

## Recommended wording for evaluation

- Requirement 1:
  implemented and verified on a real device.
- Requirement 2:
  satisfied with multiple owned real-device task traces, including Notes, Calculator, Settings, and Clock scenarios.
- Requirement 3:
  owned replay mechanism is implemented; replay is verified on at least one real task and remains device-state-sensitive on others.
- Requirement 4:
  owned local agent app and bridge architecture are implemented; local screenshot path is implemented; `ohosTest` packaging now works, but full local privileged action execution is still constrained by runtime driver availability and the device-cloud flow is not yet stable in every run.
