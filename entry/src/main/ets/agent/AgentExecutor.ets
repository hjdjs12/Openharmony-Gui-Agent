import screenshot from '@ohos.screenshot';
import window from '@ohos.window';
import image from '@ohos.multimedia.image';
import { common } from '@kit.AbilityKit';

export class ActionEnvelope {
  actionId: string = '';
  actionType: string = '';
  params: Record<string, string | number | boolean> = {};
}

export class ActionResult {
  ok: boolean = false;
  handled: boolean = false;
  message: string = '';
  details: string = '';
  imageBase64: string = '';
}

export class AgentExecutor {
  private context: common.UIAbilityContext;

  constructor(context: common.UIAbilityContext) {
    this.context = context;
  }

  async execute(action: ActionEnvelope): Promise<ActionResult> {
    if (action.actionType === 'ping') {
      return this.buildResult(true, true, 'Ping acknowledged');
    }

    if (action.actionType === 'show_message') {
      return this.buildResult(true, true, this.getStringParam(action.params, 'message', 'show_message received'));
    }

    if (action.actionType === 'capture_snapshot') {
      return this.captureSnapshot();
    }

    if (action.actionType === 'tap' || action.actionType === 'swipe' || action.actionType === 'input' ||
      action.actionType === 'back' || action.actionType === 'home' || action.actionType === 'start_ability') {
      return this.buildResult(
        false,
        true,
        `Action ${action.actionType} requires privileged controller binding outside the standard app sandbox`,
        'ArkTS application build does not allow direct UiTest driver calls in main source sets.'
      );
    }

    return this.buildResult(false, false, `Unsupported local action: ${action.actionType}`);
  }

  private buildResult(ok: boolean, handled: boolean, message: string, details: string = '', imageBase64: string = ''): ActionResult {
    const result = new ActionResult();
    result.ok = ok;
    result.handled = handled;
    result.message = message;
    result.details = details;
    result.imageBase64 = imageBase64;
    return result;
  }

  private getStringParam(params: Record<string, string | number | boolean>, key: string, fallback: string): string {
    const value = params[key];
    if (typeof value === 'string') {
      return value;
    }
    if (typeof value === 'number' || typeof value === 'boolean') {
      return `${value}`;
    }
    return fallback;
  }

  private async captureSnapshot(): Promise<ActionResult> {
    const errors: Array<string> = [];

    try {
      const info = await screenshot.pick();
      const encoded = await this.pixelMapToBase64(info.pixelMap);
      return this.buildResult(true, true, 'Captured screen through screenshot.pick', '', encoded);
    } catch (error) {
      errors.push(`screenshot.pick failed: ${JSON.stringify(error)}`);
    }

    try {
      const win = await window.getLastWindow(this.context);
      const pixelMap = await win.snapshot();
      const encoded = await this.pixelMapToBase64(pixelMap);
      return this.buildResult(true, true, 'Captured window through window.snapshot', '', encoded);
    } catch (error) {
      errors.push(`window.snapshot failed: ${JSON.stringify(error)}`);
    }

    return this.buildResult(false, true, 'Snapshot capture failed through both screenshot and window APIs', errors.join(' | '));
  }

  private async pixelMapToBase64(pixelMap: image.PixelMap): Promise<string> {
    const packer = image.createImagePacker();
    const data = await packer.packToData(pixelMap, { format: 'image/png', quality: 100 });
    await packer.release();
    const bytes = new Uint8Array(data);
    let binary = '';
    for (let i = 0; i < bytes.length; i++) {
      binary += String.fromCharCode(bytes[i]);
    }
    return this.encodeBase64(binary);
  }

  private encodeBase64(input: string): string {
    const table = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
    let output = '';
    let index = 0;
    while (index < input.length) {
      const chr1 = input.charCodeAt(index++);
      const chr2 = index < input.length ? input.charCodeAt(index++) : Number.NaN;
      const chr3 = index < input.length ? input.charCodeAt(index++) : Number.NaN;

      const enc1 = chr1 >> 2;
      const enc2 = ((chr1 & 3) << 4) | ((Number.isNaN(chr2) ? 0 : chr2) >> 4);
      const enc3 = Number.isNaN(chr2) ? 64 : (((chr2 & 15) << 2) | ((Number.isNaN(chr3) ? 0 : chr3) >> 6));
      const enc4 = Number.isNaN(chr3) ? 64 : (chr3 & 63);

      output += table.charAt(enc1);
      output += table.charAt(enc2);
      output += enc3 === 64 ? '=' : table.charAt(enc3);
      output += enc4 === 64 ? '=' : table.charAt(enc4);
    }
    return output;
  }
}
