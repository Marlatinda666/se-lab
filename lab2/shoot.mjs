#!/usr/bin/env node
/**
 * shoot.mjs — 用已开启调试端口的 Chrome 把一组 HTML 渲染成 PNG。
 * 用法: node shoot.mjs <html目录> <输出目录> [宽 高]
 */
import { writeFileSync, readdirSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { setTimeout as sleep } from 'node:timers/promises';

const PORT = process.env.CDP_PORT || '9222';
const BASE = `http://127.0.0.1:${PORT}`;

const [srcDir, outDir, wArg, hArg] = process.argv.slice(2);
const W = Number(wArg || 1440);
const H = Number(hArg || 900);

mkdirSync(outDir, { recursive: true });

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.seq = 0;
    this.pending = new Map();
    this.ready = new Promise((res, rej) => {
      this.ws.addEventListener('open', () => res(), { once: true });
      this.ws.addEventListener('error', () => rej(new Error('ws error')), { once: true });
    });
    this.ws.addEventListener('message', (ev) => {
      let m; try { m = JSON.parse(ev.data); } catch { return; }
      if (m.id && this.pending.has(m.id)) {
        const { resolve, reject } = this.pending.get(m.id);
        this.pending.delete(m.id);
        m.error ? reject(new Error(m.error.message)) : resolve(m.result);
      }
    });
  }
  async send(method, params = {}, timeout = 20000) {
    await this.ready;
    const id = ++this.seq;
    const p = new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      setTimeout(() => { if (this.pending.delete(id)) reject(new Error('timeout ' + method)); }, timeout);
    });
    this.ws.send(JSON.stringify({ id, method, params }));
    return p;
  }
  close() { try { this.ws.close(); } catch {} }
}

const files = readdirSync(srcDir).filter((f) => f.endsWith('.html')).sort();
if (!files.length) { console.error('没有找到 html 文件'); process.exit(1); }

for (const f of files) {
  const url = pathToFileURL(join(srcDir, f)).href;
  const target = await fetch(`${BASE}/json/new?${encodeURIComponent(url)}`, { method: 'PUT' }).then((r) => r.json());
  const cdp = new CDP(target.webSocketDebuggerUrl);
  try {
    await cdp.send('Page.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: W, height: H, deviceScaleFactor: 2, mobile: false,
    });
    await cdp.send('Page.navigate', { url });
    for (let i = 0; i < 60; i++) {
      await sleep(100);
      const st = await cdp.send('Runtime.evaluate', { expression: 'document.readyState', returnByValue: true });
      if (st.result?.value === 'complete') break;
    }
    await sleep(350);
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    const out = join(outDir, f.replace(/\.html$/, '.png'));
    writeFileSync(out, Buffer.from(data, 'base64'));
    console.log('saved', out);
  } finally {
    cdp.close();
    await fetch(`${BASE}/json/close/${target.id}`).catch(() => {});
  }
}
console.log('done');
