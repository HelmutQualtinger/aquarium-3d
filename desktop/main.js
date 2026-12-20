const { app, BrowserWindow, protocol, net, shell } = require('electron');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

// serve the bundled web app from app://aquarium/ (fetch + ES modules work like on a web server)
protocol.registerSchemesAsPrivileged([{ scheme: 'app', privileges: { standard: true, secure: true, supportFetchAPI: true, corsEnabled: true } }]);

function createWindow() {
  const win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 800, minHeight: 500,
    backgroundColor: '#000000', title: '3D Aquarium', show: !!process.env.AQ_SELFTEST_SHOW,
    webPreferences: { contextIsolation: true, sandbox: true }
  });
  if (!process.env.AQ_SELFTEST) win.once('ready-to-show', () => win.show());
  // credits links open in the default browser
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https?:/.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('app://')) { e.preventDefault(); shell.openExternal(url); } });
  win.loadURL('app://aquarium/index.html');
  // self-test: AQ_SELFTEST=<png path> loads the scene, saves a screenshot and quits
  if (process.env.AQ_SELFTEST) {
    win.webContents.on('console-message', (_e, _lvl, msg) => console.log('[page]', msg));
    win.webContents.on('did-finish-load', async () => {
      for (let i = 0; i < 240; i++) {
        const st = await win.webContents.executeJavaScript('({ ready: !!window.__ready, err: document.getElementById("err").textContent })');
        if (st.ready || st.err) { console.log('SELFTEST ready=' + st.ready + ' err=' + JSON.stringify(st.err)); break; }
        await new Promise((r) => setTimeout(r, 250));
      }
      await new Promise((r) => setTimeout(r, 2500));
      require('node:fs').writeFileSync(process.env.AQ_SELFTEST, (await win.webContents.capturePage()).toPNG());
      app.quit();
    });
  }
}

app.whenReady().then(() => {
  const base = path.join(__dirname, 'app');
  protocol.handle('app', (req) => {
    const p = path.normalize(path.join(base, decodeURIComponent(new URL(req.url).pathname)));
    if (!p.startsWith(base)) return new Response('forbidden', { status: 403 });
    return net.fetch(pathToFileURL(p).toString());
  });
  createWindow();
  app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
});
app.on('window-all-closed', () => app.quit());
