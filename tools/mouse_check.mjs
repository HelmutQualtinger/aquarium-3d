// Mouse-follow check: moves the pointer to two spots over the tank and takes a screenshot at each
// usage: node tools/mouse_check.mjs "<query>" <outname>
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
const [q = '', out = 'shot', extra = '3000', W = '1280', H = '720'] = process.argv.slice(2);
const port = 9300 + Math.floor(Math.random() * 500);
const prof = mkdtempSync('/tmp/aqcdp.');
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [
  '--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, '--use-angle=metal', '--enable-gpu',
  '--ignore-gpu-blocklist', '--no-first-run', '--hide-scrollbars', `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws, id = 0; const pend = new Map(); const logs = [];
try {
  let tabs;
  for (let i = 0; i < 50; i++) { try { tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if (tabs.length) break; } catch {} await sleep(200); }
  const tab = tabs.find(t => t.type === 'page');
  ws = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  ws.onmessage = (m) => { const d = JSON.parse(m.data);
    if (d.id && pend.has(d.id)) { pend.get(d.id)(d.result || d.error); pend.delete(d.id); }
    if (d.method === 'Runtime.consoleAPICalled') logs.push(d.params.type + ': ' + d.params.args.map(a => a.value ?? a.description).join(' '));
    if (d.method === 'Runtime.exceptionThrown') logs.push('EXCEPTION: ' + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text));
  };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await send('Runtime.enable'); await send('Page.enable');
  await send('Page.navigate', { url: `http://127.0.0.1:8765/index.html?${q}` });
  let ready = false;
  for (let i = 0; i < 240 && !ready; i++) { await sleep(250); const r = await send('Runtime.evaluate', { expression: '!!window.__ready' }); ready = r?.result?.value; }
  const ev = async (x) => (await send('Runtime.evaluate', { expression: x, returnByValue: true }))?.result?.value;
  for (const [tag, x, y] of [['A', 0.3, 0.38], ['B', 0.7, 0.62]]) {
    for (let k = 0; k < 40; k++) {   // keep moving a little so the pointer counts as active
      await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: Math.round(W * x + Math.sin(k) * 4), y: Math.round(H * y), button: 'none' });
      await sleep(150);
    }
    const shot = await send('Page.captureScreenshot', { format: 'png' });
    writeFileSync(`/Users/haraldbeker/Aquarium/screenshots/${out}_${tag}.png`, Buffer.from(shot.data, 'base64'));
  }
  console.log('ready=' + ready, 'errBox=' + JSON.stringify(await ev('document.getElementById("err").textContent') || ''));
  logs.filter(l => !l.includes('pbrSpecularGlossiness')).forEach(l => console.log(l));
} finally { try { ws?.close(); } catch {} chrome.kill(); await sleep(300); try { rmSync(prof, { recursive: true, force: true, maxRetries: 5 }); } catch {} }
