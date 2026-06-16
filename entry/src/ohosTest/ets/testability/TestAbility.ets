import { AbilityConstant, UIAbility, Want } from '@kit.AbilityKit';
import { abilityDelegatorRegistry } from '@kit.TestKit';
import { hilog } from '@kit.PerformanceAnalysisKit';
import { window } from '@kit.ArkUI';
import { Hypium } from '@ohos/hypium';
import testsuite from '../test/List.test';

const ON_DESTROY_ERROR = -2;

export default class TestAbility extends UIAbility {
  abilityDelegator: abilityDelegatorRegistry.AbilityDelegator;

  constructor() {
    super();
    this.abilityDelegator = abilityDelegatorRegistry.getAbilityDelegator();
  }

  onCreate(want: Want, launchParam: AbilityConstant.LaunchParam): void {
    hilog.info(0x0000, 'CSDIHWTestAbility', '%{public}s', 'TestAbility onCreate');
    hilog.info(0x0000, 'CSDIHWTestAbility', '%{public}s', 'want:' + JSON.stringify(want) ?? '');
    hilog.info(0x0000, 'CSDIHWTestAbility', '%{public}s', 'launchParam:' + JSON.stringify(launchParam) ?? '');
    const abilityDelegatorArguments = abilityDelegatorRegistry.getArguments();
    Hypium.hypiumTest(this.abilityDelegator, abilityDelegatorArguments, testsuite);
  }

  onDestroy(): void {
    hilog.info(0x0000, 'CSDIHWTestAbility', '%{public}s', 'TestAbility onDestroy');
    this.abilityDelegator.finishTest('TestAbility destroyed unexpectedly', ON_DESTROY_ERROR, () => {});
  }

  onWindowStageCreate(windowStage: window.WindowStage): void {
    hilog.info(0x0000, 'CSDIHWTestAbility', '%{public}s', 'TestAbility onWindowStageCreate');
    windowStage.loadContent('testability/pages/Index', (err) => {
      if (err.code) {
        hilog.error(0x0000, 'CSDIHWTestAbility', 'Failed to load testability page: %{public}s', JSON.stringify(err) ?? '');
        return;
      }
      hilog.info(0x0000, 'CSDIHWTestAbility', '%{public}s', 'Succeeded in loading testability page.');
    });
  }
}
