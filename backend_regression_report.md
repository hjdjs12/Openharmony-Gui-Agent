# Backend Regression Report

This report summarizes the owned server-side regression matrix for canonical OpenHarmony GUI tasks.

- Device ID: `matrix-export-device`
- Task count: `7`

| Task ID | Scene | Predicted App | First Action | Decision Count | Preview Finished |
| --- | --- | --- | --- | ---: | --- |
| settings_brightness | system_settings | Settings | start_ability | 2 | False |
| note_detail | notes | Notes | start_ability | 2 | False |
| note_launch | notes_launch | Notes | start_ability | 2 | False |
| calculator_compute | calculator | Calculator | start_ability | 2 | False |
| calculator_launch | calculator_launch | Calculator | start_ability | 2 | False |
| clock_launch | clock | Clock | start_ability | 2 | False |
| csdi_agent_ui | csdi_agent | CSDI Agent | start_ability | 2 | False |

## Notes

- The matrix is generated from the owned `tasks/openharmony_tasks.json` task set.
- Results reflect server-side inference, planning, and bounded decision preview only.
- This report does not claim device-side runtime execution success.
