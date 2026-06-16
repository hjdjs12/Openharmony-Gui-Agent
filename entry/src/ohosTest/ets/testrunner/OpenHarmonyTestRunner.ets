import { abilityDelegatorRegistry, TestRunner } from '@kit.TestKit';
import { UIAbility, common, application } from '@kit.AbilityKit';
import { BusinessError } from '@kit.BasicServicesKit';
import { hilog } from '@kit.PerformanceAnalysisKit';

const TAG = 'CSDIHWTestRunner';
const UNLOCK_ERROR = -3;

let abilityDelegator: abilityDelegatorRegistry.AbilityDelegator;
let abilityDelegatorArguments: abilityDelegatorRegistry.AbilityDelegatorArgs;

async function onAbilityCreateCallback(data: UIAbility) {
  hilog.info(0x0000, TAG, 'onAbilityCreateCallback, data: ${}', JSON.stringify(data));
}

async function addAbilityMonitorCallback(err: BusinessError) {
  hilog.info(0x0000, TAG, 'addAbilityMonitorCallback: %{public}s', JSON.stringify(err) ?? '');
}

export default class OpenHarmonyTestRunner implements TestRunner {
  onPrepare(): void {
    hilog.info(0x0000, TAG, '%{public}s', 'OpenHarmonyTestRunner onPrepare');
  }

  async onRun(): Promise<void> {
    hilog.info(0x0000, TAG, '%{public}s', 'OpenHarmonyTestRunner onRun');
    abilityDelegatorArguments = abilityDelegatorRegistry.getArguments();
    abilityDelegator = abilityDelegatorRegistry.getAbilityDelegator();
    const moduleName = abilityDelegatorArguments.parameters['-m'];

    application.createModuleContext(abilityDelegator.getAppContext().getApplicationContext(), moduleName)
      .then((data: common.Context) => {
        this.doOnRun(data, moduleName);
      }).catch((error: BusinessError) => {
        hilog.error(0x0000, TAG, 'createModuleContext failed: %{public}s', JSON.stringify(error) ?? '');
      });
  }

  async doOnRun(_context: common.Context, moduleName: string): Promise<void> {
    const bundleName = abilityDelegatorArguments.bundleName;
    const testAbilityName: string = 'TestAbility';
    const monitor: abilityDelegatorRegistry.AbilityMonitor = {
      abilityName: testAbilityName,
      onAbilityCreate: onAbilityCreateCallback,
      moduleName: moduleName
    };
    abilityDelegator.addAbilityMonitor(monitor, addAbilityMonitorCallback);
    await this.startAbility(bundleName, testAbilityName, moduleName);
  }

  async startAbility(bundleName: string, abilityName: string, moduleName: string): Promise<void> {
    await abilityDelegator.executeShellCommand(`aa start -b ${bundleName} -a ${abilityName} -m ${moduleName}`).then(result => {
      if (result.stdResult.includes('error: unlock screen failed in developer mode')) {
        hilog.info(0x0000, TAG, '%{public}s', `startAbility failed ${result.stdResult}`);
        abilityDelegator.finishTest('', UNLOCK_ERROR, () => {});
        return;
      }
      this.attachAbility(bundleName);
    }).catch((err: string) => {
      hilog.error(0x0000, TAG, '%{public}s', `startAbility error: ${err}`);
    });
  }

  async attachAbility(bundleName: string): Promise<void> {
    await abilityDelegator.executeShellCommand(`aa attach -b ${bundleName}`).then(result => {
      hilog.info(0x0000, TAG, '%{public}s', `attachAbility ${result.stdResult}`);
    }).catch((err: string) => {
      hilog.error(0x0000, TAG, '%{public}s', `attachAbility error: ${err}`);
    });
  }
}
