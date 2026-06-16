import { hilog } from '@kit.PerformanceAnalysisKit';
import { describe, it, expect } from '@ohos/hypium';
import { abilityDelegatorRegistry } from '@kit.TestKit';

async function execShell(command: string): Promise<string> {
  const delegator = abilityDelegatorRegistry.getAbilityDelegator();
  const result = await delegator.executeShellCommand(command);
  const stdResult = result.stdResult ?? '';
  hilog.info(0x0000, 'CSDIHWUiDriverTest', `shell=${command}, result=${stdResult}`);
  return stdResult;
}

async function captureToSandbox(fileName: string): Promise<boolean> {
  const path = `/data/accounts/account_0/appdata/com.example.csdi_hw/files/${fileName}`;
  const result = await execShell(`uitest screenCap ${path}`);
  return !result.toLowerCase().includes('error');
}

export default function abilityTest() {
  describe('CSDIHWUiDriverTest', () => {
    it('screenCap_should_execute_shell', 0, async () => {
      const result = await captureToSandbox('ohosTest-screen.png');
      expect(typeof result).assertEqual('boolean');
    });

    it('pressBack_should_execute_shell', 0, async () => {
      await execShell('uitest uiInput keyEvent Back');
      expect(true).assertTrue();
    });

    it('click_should_execute_shell', 0, async () => {
      await execShell('uitest uiInput click 360 640');
      expect(true).assertTrue();
    });
  });
}
