# CSDI_HW OpenHarmony Failure Cases

## 1. Lock screen focus blocks foreground task interaction

- Symptom:
  `hidumper -s WindowManagerService -a -a` still reports `ScreenLockWindow` as the focus window even after launching the target app.
- Impact:
  `uitest uiInput click` may block or act on the lock layer instead of the target app.
- Observed on:
  `settings_brightness`
- Current mitigation:
  Controller now tries wakeup, swipe unlock, repeated `Home`, and known popup dismiss operations before task execution.
  Additional attempts using `power-shell timeout -o 600000` and foreground stabilization were also tried, but the current device image can still return focus to `ScreenLockWindow`.

## 2. Popup dialogs interfere with deterministic coordinates

- Symptom:
  `TipsDialog1` or info dialogs stay above the target app.
- Impact:
  Recorded coordinates hit the popup instead of the app UI.
- Current mitigation:
  Added `dismiss_known_popup()` and `dismiss_info_popup()` to the CSDI_HW controller.

## 3. Full window-state dumping can stall per-step trace capture

- Symptom:
  Some `hidumper` calls are slow enough to stall task execution.
- Impact:
  Trace generation can timeout even when the UI action itself succeeded.
- Current mitigation:
  Window dump timeout reduced and trace writing changed to incremental persistence.

## 4. Screen capture can fail while the lock layer keeps focus

- Symptom:
  `uitest screenCap` sometimes reports success but the target file is missing, or the image stays on the lock screen.
- Impact:
  Task evidence is incomplete even when `aa start` already placed the target app into the window stack.
- Observed on:
  `clock_launch`, `settings_brightness`
- Evidence:
  `hidumper` shows the target app window exists, but `Focus window` remains `ScreenLockWindow`.

## 5. Third distinct app scenario is currently device-state sensitive

- Symptom:
  The current device image keeps sample apps such as `etsclock` behind the lock layer.
- Impact:
  The owned task definition exists, but repeated true end-to-end validation still requires the device to be in a cleaner unlocked state.

## 6. `ohosTest` action executor code is present, but test-module packaging is still unresolved

- Symptom:
  The project contains `src/ohosTest` test cases and a custom `OpenHarmonyTestRunner`, and the build system recognizes an `ohosTest` target, but no runnable `entry_test` module is installed on the device.
- Evidence:
  `aa test -b com.example.csdi_hw -s unittest OpenHarmonyTestRunner -m entry_test -w 60`
  returns `The specified module name is not found.`
- Impact:
  Device-side UiTest execution code is already in the CSDI_HW project, but the independent test-module packaging/install chain is still not closed.
- Additional evidence:
  local probe shows the main signed hap exists, but:
  - `entry/build/default/outputs/ohosTest` does not exist
  - `entry/.test/default/intermediates/ohosTest` does not exist
  - `.test/default/intermediates/ohosTest` does not exist

## 7. Replay stability is weaker than record stability on the current device state

- Symptom:
  Some replay runs can hang or timeout even when the original recorded trace succeeded.
- Observed on:
  `calculator_launch`, `calculator_compute`
- Counterexample:
  `note_detail` replay completes and writes `replay_report.json`.
- Impact:
  The owned task-memory/replay mechanism is implemented and partially verified, but replay robustness still depends on device foreground stability.
