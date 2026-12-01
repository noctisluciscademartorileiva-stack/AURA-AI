'use strict';
const { app, BrowserWindow, dialog, shell } = require('electron');
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const HOST = '127.0.0.1';
const WEB_ROOT = path.resolve(__dirname, '03_WINDOWS_DESKTOP');
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon'
};
let server, mainWindow, appOrigin;

function contentSecurityPolicy() {
  return [
    "default-src 'self'", "script-src 'self'", "style-src 'self' 'unsafe-inline'",
    "connect-src 'self' http://127.0.0.1:8080 http://localhost:8080",
    "img-src 'self' data:", "object-src 'none'", "base-uri 'none'",
    "form-action 'none'", "frame-ancestors 'none'"
  ].join('; ');
}

function startLocalServer() {
  return new Promise((resolve, reject) => {
    server = http.createServer((req, res) => {
      const headers = { 'X-Content-Type-Options': 'nosniff' };
      if (req.method !== 'GET' && req.method !== 'HEAD') {
        res.writeHead(405, { ...headers, 'Content-Type': 'text/plain; charset=utf-8', Allow: 'GET, HEAD' });
        return res.end('Method Not Allowed');
      }
      let pathname;
      try { pathname = decodeURIComponent(new URL(req.url, appOrigin).pathname); }
      catch { res.writeHead(400, headers); return res.end('Bad Request'); }
      if (pathname === '/health') {
        res.writeHead(200, { ...headers, 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
        return res.end(JSON.stringify({ app: 'AURA AI', status: 'ok' }));
      }
      if (pathname === '/') pathname = '/index.html';
      const candidate = path.resolve(WEB_ROOT, `.${pathname}`);
      if (!candidate.startsWith(WEB_ROOT + path.sep) || !fs.existsSync(candidate) || !fs.statSync(candidate).isFile()) {
        res.writeHead(404, { ...headers, 'Content-Type': 'text/plain; charset=utf-8' });
        return res.end('Not Found');
      }
      res.writeHead(200, {
        ...headers, 'Content-Type': MIME[path.extname(candidate).toLowerCase()] || 'application/octet-stream',
        'Referrer-Policy': 'no-referrer', 'Cache-Control': 'no-store',
        'Content-Security-Policy': contentSecurityPolicy()
      });
      if (req.method === 'HEAD') return res.end();
      const stream = fs.createReadStream(candidate);
      stream.on('error', () => { if (!res.headersSent) res.writeHead(500); res.end('Internal Server Error'); });
      stream.pipe(res);
    });
    server.once('error', reject);
    server.listen(0, HOST, () => {
      appOrigin = `http://${HOST}:${server.address().port}`;
      resolve();
    });
  });
}

async function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1440, height: 940, minWidth: 900, minHeight: 640,
    title: 'AURA AI', backgroundColor: '#10131d', autoHideMenuBar: true,
    webPreferences: {
      nodeIntegration: false, contextIsolation: true, sandbox: true,
      webviewTag: false, devTools: !app.isPackaged
    }
  });
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    try {
      const target = new URL(url);
      if (target.protocol === 'https:' || target.protocol === 'http:') shell.openExternal(target.href);
    } catch {}
    return { action: 'deny' };
  });
  mainWindow.webContents.on('will-navigate', (event, url) => {
    if (!url.startsWith(`${appOrigin}/`)) event.preventDefault();
  });
  await mainWindow.loadURL(`${appOrigin}/`);
  mainWindow.on('closed', () => { mainWindow = null; });
}

app.whenReady().then(async () => {
  try { await startLocalServer(); await createWindow(); }
  catch (error) {
    await dialog.showMessageBox({
      type: 'error', title: 'AURA AI no pudo iniciar',
      message: 'No se pudo iniciar el servidor local de AURA AI.',
      detail: `${error.message}\n\nCierra otras instancias de AURA AI y vuelve a intentarlo.`
    });
    app.quit();
  }
});
app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0 && server) createWindow(); });
app.on('before-quit', () => { if (server) server.close(); });
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
