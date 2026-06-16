import http from '@ohos.net.http';
import { common } from '@kit.AbilityKit';
import { AgentExecutor, ActionEnvelope } from '../agent/AgentExecutor';

class RegisterBody {
  device_id: string = '';
  device_name: string = '';
  bundle_name: string = '';
  platform: string = 'OpenHarmony';
  transport: string = 'http-polling';
  capabilities: Array<string> = [];
}

class ReportBody {
  device_id: string = '';
  status: string = '';
  detail: string = '';
  timestamp: number = 0;
}

class ActionCompleteBody {
  device_id: string = '';
  status: string = '';
  detail: string = '';
  timestamp: number = 0;
  result: string = '';
}

class AgentHttpClient {
  async postJson(url: string, body: object): Promise<string> {
    const request = http.createHttp();
    try {
      const options: http.HttpRequestOptions = {
        method: http.RequestMethod.POST,
        header: {
          'Content-Type': 'application/json'
        },
        readTimeout: 10000,
        connectTimeout: 10000,
        extraData: JSON.stringify(body)
      };
      const response = await request.request(url, options);
      if (response.responseCode < 200 || response.responseCode >= 300) {
        throw new Error(`HTTP ${response.responseCode}`);
      }
      return typeof response.result === 'string' ? response.result : '';
    } finally {
      request.destroy();
    }
  }

  async getText(url: string): Promise<string> {
    const request = http.createHttp();
    try {
      const options: http.HttpRequestOptions = {
        method: http.RequestMethod.GET,
        readTimeout: 10000,
        connectTimeout: 10000
      };
      const response = await request.request(url, options);
      if (response.responseCode < 200 || response.responseCode >= 300) {
        throw new Error(`HTTP ${response.responseCode}`);
      }
      return typeof response.result === 'string' ? response.result : '';
    } finally {
      request.destroy();
    }
  }
}

@Entry
@Component
struct Index {
  private api: AgentHttpClient = new AgentHttpClient();
  private executor: AgentExecutor = new AgentExecutor(getContext(this) as common.UIAbilityContext);
  private timerId: number = -1;
  private autoStartAttempted: boolean = false;

  @State serverUrl: string = 'http://192.168.1.207:9000';
  @State deviceId: string = 'hh-scdayu200';
  @State deviceName: string = 'HH-SCDAYU200';
  @State bundleName: string = 'com.example.csdi_hw';
  @State lastAction: string = 'none';
  @State lastHeartbeat: string = 'never';
  @State isRunning: boolean = false;
  @State logLines: Array<string> = ['Agent UI ready'];

  aboutToDisappear(): void {
    this.stopPolling();
  }

  aboutToAppear(): void {
    if (this.autoStartAttempted) {
      return;
    }
    this.autoStartAttempted = true;
    this.startAgent();
  }

  private appendLog(message: string): void {
    const stamp = new Date().toLocaleTimeString();
    this.logLines.unshift(`[${stamp}] ${message}`);
    if (this.logLines.length > 14) {
      this.logLines = this.logLines.slice(0, 14);
    }
  }

  private actionUrl(): string {
    return `${this.serverUrl}/api/v1/agent/action?device_id=${encodeURIComponent(this.deviceId)}`;
  }

  private actionCompleteUrl(actionId: string): string {
    return `${this.serverUrl}/api/v1/agent/action/${encodeURIComponent(actionId)}/complete`;
  }

  private async registerAgent(): Promise<void> {
    const body = new RegisterBody();
    body.device_id = this.deviceId;
    body.device_name = this.deviceName;
    body.bundle_name = this.bundleName;
    body.capabilities = [
      'heartbeat',
      'poll_action',
      'report_result',
      'action_complete',
      'capture_snapshot',
      'tap',
      'swipe',
      'input',
      'back'
    ];
    await this.api.postJson(`${this.serverUrl}/api/v1/agent/register`, body);
    this.appendLog('Registered with server');
  }

  private async reportStatus(status: string, detail: string): Promise<void> {
    const body = new ReportBody();
    body.device_id = this.deviceId;
    body.status = status;
    body.detail = detail;
    body.timestamp = Date.now();
    await this.api.postJson(`${this.serverUrl}/api/v1/agent/report`, body);
    this.lastHeartbeat = new Date().toLocaleTimeString();
  }

  private async completeAction(action: ActionEnvelope, status: string, detail: string,
    result: string): Promise<void> {
    const body = new ActionCompleteBody();
    body.device_id = this.deviceId;
    body.status = status;
    body.detail = detail;
    body.timestamp = Date.now();
    body.result = result;
    await this.api.postJson(this.actionCompleteUrl(action.actionId), body);
  }

  private async pollOnce(): Promise<void> {
    const text = await this.api.getText(this.actionUrl());
    if (text.length === 0 || text === '{}') {
      await this.reportStatus('idle', 'No pending action');
      return;
    }

    const raw = JSON.parse(text) as ActionEnvelope;
    if (!raw.actionType || raw.actionType.length === 0) {
      await this.reportStatus('idle', 'No pending action');
      return;
    }

    this.lastAction = raw.actionType;
    this.appendLog(`Received action: ${raw.actionType}`);
    const result = await this.executor.execute(raw);
    const ok = result.ok;
    const handled = result.handled;
    const detail = result.message.length > 0 ? result.message : `Processed ${raw.actionType}`;
    await this.completeAction(raw, ok ? 'done' : 'unsupported', detail, JSON.stringify(result));
    await this.reportStatus(ok ? 'done' : 'unsupported', detail);
    this.appendLog(handled ? `Handled action: ${raw.actionType}` : `Deferred action: ${raw.actionType}`);
  }

  private startPolling(): void {
    if (this.timerId >= 0) {
      return;
    }
    this.timerId = setInterval(() => {
      this.pollOnce().catch((error: Error) => {
        this.appendLog(`Poll failed: ${error.message}`);
      });
    }, 2500);
  }

  private stopPolling(): void {
    if (this.timerId >= 0) {
      clearInterval(this.timerId);
      this.timerId = -1;
    }
  }

  private async startAgent(): Promise<void> {
    if (this.isRunning) {
      return;
    }
    try {
      await this.registerAgent();
      await this.reportStatus('online', 'Agent started from UI');
      this.startPolling();
      this.isRunning = true;
      this.appendLog('Polling started');
    } catch (error) {
      const err = error as Error;
      this.appendLog(`Start failed: ${err.message}`);
    }
  }

  private async stopAgent(): Promise<void> {
    this.stopPolling();
    this.isRunning = false;
    try {
      await this.reportStatus('offline', 'Agent stopped from UI');
    } catch (error) {
      const err = error as Error;
      this.appendLog(`Stop report failed: ${err.message}`);
    }
    this.appendLog('Polling stopped');
  }

  build() {
    Column({ space: 14 }) {
      Text('OpenHarmony GUI Agent')
        .fontSize(26)
        .fontWeight(FontWeight.Bold)
        .width('100%')
        .textAlign(TextAlign.Start)

      Text('Local agent handles registration, polling, completion callbacks, and status reporting.')
        .fontSize(13)
        .fontColor('#555555')

      Column({ space: 10 }) {
        TextInput({ text: this.serverUrl, placeholder: 'Server URL' })
          .onChange((value: string) => {
            this.serverUrl = value;
          })
        TextInput({ text: this.deviceId, placeholder: 'Device ID' })
          .onChange((value: string) => {
            this.deviceId = value;
          })
        TextInput({ text: this.deviceName, placeholder: 'Device Name' })
          .onChange((value: string) => {
            this.deviceName = value;
          })
      }
      .padding(16)
      .borderRadius(18)
      .backgroundColor('#f5f7fb')

      Row({ space: 12 }) {
        Button(this.isRunning ? 'Agent Running' : 'Start Agent')
          .enabled(!this.isRunning)
          .backgroundColor(this.isRunning ? '#9aa5b1' : '#0f62fe')
          .onClick(() => {
            this.startAgent();
          })
        Button('Stop')
          .backgroundColor('#d9485f')
          .onClick(() => {
            this.stopAgent();
          })
      }

      Column({ space: 8 }) {
        Text(`Bundle: ${this.bundleName}`)
        Text(`Last action: ${this.lastAction}`)
        Text(`Last heartbeat: ${this.lastHeartbeat}`)
        Text('Executor: screenshot and UiTest driver hooks enabled')
      }
      .width('100%')
      .padding(16)
      .borderRadius(18)
      .backgroundColor('#fff7e8')

      Column({ space: 6 }) {
        Text('Recent Logs')
          .fontSize(18)
          .fontWeight(FontWeight.Medium)
          .width('100%')
          .textAlign(TextAlign.Start)
        ForEach(this.logLines, (item: string) => {
          Text(item)
            .width('100%')
            .fontSize(12)
            .padding({ top: 4, bottom: 4 })
        }, (item: string) => item)
      }
      .width('100%')
      .padding(16)
      .borderRadius(18)
      .backgroundColor('#f3f0ff')
    }
    .width('100%')
    .height('100%')
    .padding(20)
    .backgroundColor('#ffffff')
  }
}
