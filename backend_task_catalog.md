# Backend Task Catalog

This document lists the owned canonical OpenHarmony task set exposed by the backend task registry.

| Task ID | Scene | Description | Step Count |
| --- | --- | --- | ---: |
| settings_brightness | system_settings | Launch settings and open display and brightness | 4 |
| note_detail | notes | Launch notes, open one note, and go back | 4 |
| note_launch | notes_launch | Launch notes and return to the previous page | 4 |
| calculator_compute | calculator | Launch calculator and compute 1+2=3 | 6 |
| calculator_launch | calculator_launch | Launch calculator and tap the main keypad area | 4 |
| clock_launch | clock | Launch clock and interact with the main page | 4 |
| csdi_agent_ui | csdi_agent | Launch the owned local agent app, interact with its button area, and return | 4 |

## Notes

- The catalog is generated from `tasks/openharmony_tasks.json`.
- It is intended for backend integration, regression planning, and submission review.
