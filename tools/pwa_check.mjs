// PWA check: loads the page, then reloads it with the network offline and reports service worker + cache state
// usage: node tools/pwa_check.mjs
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
  await sleep(+extra);
  const ev = async (x) => (await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true }))?.result?.value;
  console.log('online: ready=' + ready, 'sw=' + await ev('navigator.serviceWorker.ready.then(r => !!r.active)'),
    'cached=' + await ev('caches.keys().then(ks => Promise.all(ks.map(k => caches.open(k).then(c => c.keys())))).then(a => a.flat().length)'),
    'manifest=' + await ev('fetch("manifest.webmanifest").then(r => r.json()).then(j => j.name)'));
  await send('Network.enable');
  await send('Network.emulateNetworkConditions', { offline: true, latency: 0, downloadThroughput: -1, uploadThroughput: -1 });
  await send('Page.reload', { ignoreCache: false });
  let r2 = false;
  for (let i = 0; i < 120 && !r2; i++) { await sleep(250); r2 = await ev('!!window.__ready'); }
  const err = await ev('document.getElementById("err").textContent');
  const shot = await send('Page.captureScreenshot', { format: 'png' });
  writeFileSync(`/Users/haraldbeker/Aquarium/screenshots/${out}.png`, Buffer.from(shot.data, 'base64'));
  console.log('offline: ready=' + r2, 'errBox=' + JSON.stringify(err || ''));
  logs.filter(l => !l.includes('pbrSpecularGlossiness')).forEach(l => console.log(l));
} finally { try { ws?.close(); } catch {} chrome.kill(); await sleep(300); try { rmSync(prof, { recursive: true, force: true, maxRetries: 5 }); } catch {} }
