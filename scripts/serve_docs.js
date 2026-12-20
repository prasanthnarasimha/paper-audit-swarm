#!/usr/bin/env node
'use strict';

/**
 * Zero-dependency HTTP/1.1 static server for previewing `docs/` locally.
 * Sends exact Content-Length, UTF-8 MIME types, and Cache-Control: no-cache
 * (avoids HTTP/1.0 connection resets on WSL2 -> Windows localhost relays).
 *
 * Usage:
 *   node scripts/serve_docs.js [--dir docs] [--port 8000] [--host 0.0.0.0]
 */

const http = require('http');
const fs = require('fs');
const path = require('path');

function getArg(flag, fallback) {
  const idx = process.argv.indexOf(flag);
  if (idx !== -1 && idx + 1 < process.argv.length) return process.argv[idx + 1];
  return fallback;
}

const ROOT = path.resolve(getArg('--dir', path.join(__dirname, '..', 'docs')));
const HOST = getArg('--host', '0.0.0.0');
const PORT = Number(getArg('--port', '8000'));
if (!Number.isInteger(PORT) || PORT < 1 || PORT > 65535) {
  console.error(`Invalid --port value: ${getArg('--port', '8000')} (must be an integer 1–65535).`);
  process.exit(1);
}

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.md': 'text/markdown; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.ico': 'image/x-icon',
  '.txt': 'text/plain; charset=utf-8'
};

function resolveSafe(urlPath) {
  let clean;
  try {
    clean = decodeURIComponent(urlPath.split('?')[0].split('#')[0]);
  } catch (e) {
    return null;
  }
  if (clean.includes('\0')) return null;
  if (clean === '/' || clean === '') clean = '/index.html';
  if (!clean.startsWith('/')) clean = '/' + clean;
  const resolved = path.resolve(ROOT, '.' + clean);
  if (resolved !== ROOT && !resolved.startsWith(ROOT + path.sep)) return null;
  return resolved;
}

const server = http.createServer((req, res) => {
  const reqPath = req.url || '/';
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    const body = Buffer.from('Method Not Allowed');
    res.writeHead(405, { 'Content-Type': 'text/plain; charset=utf-8', 'Content-Length': String(body.length) });
    if (req.method === 'HEAD') res.end();
    else res.end(body);
    return;
  }

  const filePath = resolveSafe(reqPath);
  if (!filePath) {
    const body = Buffer.from('Forbidden');
    res.writeHead(403, { 'Content-Type': 'text/plain; charset=utf-8', 'Content-Length': String(body.length) });
    if (req.method === 'HEAD') res.end();
    else res.end(body);
    return;
  }

  fs.stat(filePath, (statErr, stat) => {
    const target = (!statErr && stat.isDirectory()) ? path.join(filePath, 'index.html') : filePath;
    fs.readFile(target, (err, buf) => {
      if (err) {
        const body = Buffer.from('Not Found');
        res.writeHead(404, {
          'Content-Type': 'text/plain; charset=utf-8',
          'Content-Length': String(body.length),
          'Cache-Control': 'no-cache'
        });
        if (req.method === 'HEAD') res.end();
        else res.end(body);
        console.log(`${req.method} ${reqPath} -> 404`);
        return;
      }
      const ext = path.extname(target).toLowerCase();
      res.writeHead(200, {
        'Content-Type': MIME[ext] || 'application/octet-stream',
        'Content-Length': String(buf.length),
        'Cache-Control': 'no-cache'
      });
      if (req.method === 'HEAD') res.end();
      else res.end(buf);
      console.log(`${req.method} ${reqPath} -> 200 (${buf.length} B)`);
    });
  });
});

server.on('error', (err) => {
  console.error('Server error:', err.message);
  process.exit(1);
});

server.listen(PORT, HOST, () => {
  console.log(`Serving ${ROOT} on http://${HOST}:${PORT}/ (HTTP/1.1, no-cache)`);
});
