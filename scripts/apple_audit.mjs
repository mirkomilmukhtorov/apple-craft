#!/usr/bin/env node
/**
 * apple-craft Live Rendered-DOM & Pixel Auditor (zero external dependencies)
 * Launches local Chrome/Chromium via raw Chrome DevTools Protocol (CDP),
 * inspects REAL computed contrast, rendered 44x44px tap targets, concentric
 * corner radii, horizontal overflow, unsized/broken images, stuck opacity:0
 * elements, and prefers-reduced-motion behavior across desktop (1440x900) and
 * mobile (390x844), and outputs a 0-100 Apple Craft Score.
 */

import { spawn } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

function printHelp() {
  console.log(`apple_audit.mjs — Live Rendered-DOM Apple Craft Auditor (zero npm dependencies)

Usage:
  node scripts/apple_audit.mjs <url-or-html-file> [options]

Options:
  --format <table|json>   Output format (default: table)
  --fail-under <0-100>    Exit 1 if overall score is below threshold (default: 0)
  --screenshots <dir>     Save rendered desktop-light, mobile-light, and desktop-dark PNGs
  --chrome <path>         Explicit Chrome/Chromium binary path
  --timeout <ms>          Navigation timeout in ms (default: 15000)
  -h, --help              Show this help

Examples:
  node scripts/apple_audit.mjs demo/index.html
  node scripts/apple_audit.mjs http://localhost:3000 --fail-under 85
  node scripts/apple_audit.mjs demo/index.html --format json --screenshots ./shots
`);
}

function parseArgs(argv) {
  const opts = {
    target: null,
    format: 'table',
    failUnder: 0,
    screenshots: null,
    chrome: null,
    timeout: 15000,
    help: false,
  };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '-h' || arg === '--help') opts.help = true;
    else if (arg === '--format' && argv[i + 1]) opts.format = argv[++i];
    else if (arg === '--fail-under' && argv[i + 1]) opts.failUnder = Number(argv[++i]);
    else if (arg === '--screenshots' && argv[i + 1]) opts.screenshots = argv[++i];
    else if (arg === '--chrome' && argv[i + 1]) opts.chrome = argv[++i];
    else if (arg === '--timeout' && argv[i + 1]) opts.timeout = Number(argv[++i]);
    else if (!arg.startsWith('-') && !opts.target) opts.target = arg;
    else {
      console.error(`Unknown argument: ${arg}`);
      process.exit(2);
    }
  }
  return opts;
}

function findChrome(explicitPath) {
  const candidates = [
    explicitPath,
    process.env.CHROME_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  ].filter(Boolean);

  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) return candidate;
  }
  throw new Error('Could not find Chrome or Chromium. Pass --chrome <path> or set CHROME_PATH.');
}

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.unref();
    srv.on('error', reject);
    srv.listen(0, '127.0.0.1', () => {
      const addr = srv.address();
      const port = typeof addr === 'object' && addr ? addr.port : 0;
      srv.close(() => resolve(port));
    });
  });
}

/** Minimal zero-dependency RFC 6455 WebSocket client for localhost CDP. */
class MinimalCDPClient {
  constructor(wsUrl) {
    this.wsUrl = new URL(wsUrl);
    this.socket = null;
    this.buffer = Buffer.alloc(0);
    this.nextId = 1;
    this.pending = new Map();
    this.handshakeDone = false;
  }

  connect() {
    return new Promise((resolve, reject) => {
      const key = crypto.randomBytes(16).toString('base64');
      const host = this.wsUrl.hostname;
      const port = Number(this.wsUrl.port) || 80;
      const reqPath = `${this.wsUrl.pathname}${this.wsUrl.search}`;

      const sock = net.createConnection({ host, port }, () => {
        const headers = [
          `GET ${reqPath} HTTP/1.1`,
          `Host: ${host}:${port}`,
          'Upgrade: websocket',
          'Connection: Upgrade',
          `Sec-WebSocket-Key: ${key}`,
          'Sec-WebSocket-Version: 13',
          '\r\n',
        ].join('\r\n');
        sock.write(headers);
      });
      this.socket = sock;

      sock.on('error', reject);
      sock.on('data', (chunk) => {
        this.buffer = Buffer.concat([this.buffer, chunk]);
        if (!this.handshakeDone) {
          const idx = this.buffer.indexOf('\r\n\r\n');
          if (idx === -1) return;
          const head = this.buffer.subarray(0, idx).toString('utf8');
          if (!head.startsWith('HTTP/1.1 101')) {
            reject(new Error(`CDP WebSocket handshake failed: ${head.split('\r\n')[0]}`));
            return;
          }
          this.buffer = this.buffer.subarray(idx + 4);
          this.handshakeDone = true;
          resolve();
        }
        this._drainFrames();
      });
    });
  }

  _drainFrames() {
    while (this.buffer.length >= 2) {
      const b0 = this.buffer[0];
      const b1 = this.buffer[1];
      const opcode = b0 & 0x0f;
      const masked = (b1 & 0x80) !== 0;
      let len = b1 & 0x7f;
      let offset = 2;

      if (len === 126) {
        if (this.buffer.length < 4) return;
        len = this.buffer.readUInt16BE(2);
        offset = 4;
      } else if (len === 127) {
        if (this.buffer.length < 10) return;
        len = Number(this.buffer.readBigUInt64BE(2));
        offset = 10;
      }
      const maskBytes = masked ? 4 : 0;
      if (this.buffer.length < offset + maskBytes + len) return;

      let payload = this.buffer.subarray(offset + maskBytes, offset + maskBytes + len);
      if (masked) {
        const mask = this.buffer.subarray(offset, offset + 4);
        const unmasked = Buffer.alloc(len);
        for (let i = 0; i < len; i += 1) unmasked[i] = payload[i] ^ mask[i % 4];
        payload = unmasked;
      }
      this.buffer = this.buffer.subarray(offset + maskBytes + len);

      if (opcode === 0x01) {
        const msg = JSON.parse(payload.toString('utf8'));
        if (msg.id && this.pending.has(msg.id)) {
          const { resolve, reject } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
          else resolve(msg.result);
        }
      } else if (opcode === 0x09) {
        // Respond to ping with pong
        this._sendFrame(0x0a, payload);
      }
    }
  }

  _sendFrame(opcode, payloadBuf) {
    const len = payloadBuf.length;
    const mask = crypto.randomBytes(4);
    let header;
    if (len < 126) {
      header = Buffer.alloc(6);
      header[0] = 0x80 | opcode;
      header[1] = 0x80 | len;
      mask.copy(header, 2);
    } else if (len < 65536) {
      header = Buffer.alloc(8);
      header[0] = 0x80 | opcode;
      header[1] = 0x80 | 126;
      header.writeUInt16BE(len, 2);
      mask.copy(header, 4);
    } else {
      header = Buffer.alloc(14);
      header[0] = 0x80 | opcode;
      header[1] = 0x80 | 127;
      header.writeBigUInt64BE(BigInt(len), 2);
      mask.copy(header, 10);
    }
    const masked = Buffer.alloc(len);
    for (let i = 0; i < len; i += 1) masked[i] = payloadBuf[i] ^ mask[i % 4];
    this.socket.write(Buffer.concat([header, masked]));
  }

  send(method, params = {}) {
    return new Promise((resolve, reject) => {
      const id = this.nextId++;
      this.pending.set(id, { resolve, reject });
      const data = Buffer.from(JSON.stringify({ id, method, params }), 'utf8');
      this._sendFrame(0x01, data);
    });
  }

  close() {
    if (this.socket) {
      this.socket.destroy();
      this.socket = null;
    }
  }
}

async function waitForDevTools(port, timeoutMs) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (res.ok) {
        const list = await res.json();
        const page = list.find((item) => item.type === 'page' && item.webSocketDebuggerUrl);
        if (page) return page.webSocketDebuggerUrl;
      }
    } catch {
      // Retry until Chrome finishes starting.
    }
    await new Promise((r) => setTimeout(r, 120));
  }
  throw new Error(`Timed out waiting for Chrome DevTools on port ${port}`);
}

/** Browser-side DOM & computed-style inspection script. */
function buildInspectorExpression(viewportLabel, isMobile) {
  return `(() => {
    const findings = [];
    const describe = (el) => {
      const tag = el.tagName.toLowerCase();
      const id = el.id ? '#' + el.id : '';
      const cls = typeof el.className === 'string' && el.className.trim()
        ? '.' + el.className.trim().split(/\\s+/).slice(0, 2).join('.')
        : '';
      const txt = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\\s+/g, ' ').slice(0, 28);
      return tag + id + cls + (txt ? ' ("' + txt + '")' : '');
    };

    const parseRgba = (str) => {
      if (!str || str === 'transparent') return [0, 0, 0, 0];
      const m = str.match(/rgba?\\(\\s*([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\s*\\)/i);
      if (!m) return null;
      return [Number(m[1]), Number(m[2]), Number(m[3]), m[4] === undefined ? 1 : Number(m[4])];
    };

    const blend = (fg, bg) => {
      const a = fg[3];
      return [
        fg[0] * a + bg[0] * (1 - a),
        fg[1] * a + bg[1] * (1 - a),
        fg[2] * a + bg[2] * (1 - a),
        1,
      ];
    };

    const lum = (rgb) => {
      const adj = (v) => {
        const c = v / 255;
        return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
      };
      return 0.2126 * adj(rgb[0]) + 0.7152 * adj(rgb[1]) + 0.0722 * adj(rgb[2]);
    };

    const contrast = (c1, c2) => {
      let l1 = lum(c1), l2 = lum(c2);
      if (l1 < l2) [l1, l2] = [l2, l1];
      return Math.round(((l1 + 0.05) / (l2 + 0.05)) * 100) / 100;
    };

    const effectiveBg = (el) => {
      const rect = el.getBoundingClientRect();
      const cx = rect.left + rect.width / 2;
      const cy = rect.top + rect.height / 2;
      const layers = [];

      // Collect own + ancestor backgrounds, plus any overlapping positioned sibling backdrop (e.g. sliding tab pill with pointer-events:none)
      let cur = el;
      let checkedSibling = false;
      while (cur && cur.nodeType === 1) {
        const cs = getComputedStyle(cur);
        if (cs.backgroundImage && cs.backgroundImage !== 'none') {
          return null; // Gradient or photo background: skip flat RGB contrast
        }
        const bg = parseRgba(cs.backgroundColor);
        if (bg && bg[3] > 0) {
          layers.unshift(bg);
          if (bg[3] >= 0.999) break;
        }
        if (!checkedSibling && cur === el && cur.parentElement) {
          checkedSibling = true;
          for (const sib of cur.parentElement.children) {
            if (sib === cur) continue;
            const scs = getComputedStyle(sib);
            if (scs.position !== 'absolute' && scs.position !== 'fixed') continue;
            const sr = sib.getBoundingClientRect();
            if (cx >= sr.left && cx <= sr.right && cy >= sr.top && cy <= sr.bottom) {
              const sbg = parseRgba(scs.backgroundColor);
              if (sbg && sbg[3] > 0) {
                layers.unshift(sbg);
                if (sbg[3] >= 0.999) break;
              }
            }
          }
          if (layers.length > 0 && layers[0][3] >= 0.999) break;
        }
        cur = cur.parentElement;
      }
      let acc = [255, 255, 255, 1];
      for (const layer of layers) acc = blend(layer, acc);
      return acc;
    };

    const isVisible = (el) => {
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0) return false;
      if (el.closest('[inert], [aria-hidden="true"], [data-audit-ignore], dialog:not([open])')) return false;
      const rect = el.getBoundingClientRect();
      return rect.width > 0.5 && rect.height > 0.5;
    };

    // 1. Horizontal overflow
    const overflowPx = Math.round(document.documentElement.scrollWidth - window.innerWidth);
    if (overflowPx > 1) {
      findings.push({
        severity: 'HIGH',
        viewport: ${JSON.stringify(viewportLabel)},
        rule: 'horizontal-overflow',
        element: 'html',
        detail: 'Horizontal overflow of ' + overflowPx + 'px at width ' + window.innerWidth + 'px',
        fix: 'Fix overflowing child widths or apply overflow-x: clip on full-bleed band shells',
      });
    }

    // 2. Computed WCAG contrast on visible text nodes
    let contrastFailures = 0;
    const allElements = Array.from(document.querySelectorAll('body *'));
    for (const el of allElements) {
      if (contrastFailures >= 8) break;
      if (!isVisible(el)) continue;
      const directText = Array.from(el.childNodes)
        .filter((n) => n.nodeType === 3)
        .map((n) => n.textContent.trim())
        .join('');
      if (directText.length < 2) continue;

      const cs = getComputedStyle(el);
      const fgRaw = parseRgba(cs.color);
      if (!fgRaw || fgRaw[3] === 0) continue;
      const bg = effectiveBg(el);
      if (!bg) continue;
      const fg = fgRaw[3] < 1 ? blend(fgRaw, bg) : fgRaw;
      const ratio = contrast(fg, bg);
      const fontSize = parseFloat(cs.fontSize) || 16;
      const fontWeight = parseInt(cs.fontWeight, 10) || 400;
      const isLarge = fontSize >= 24 || (fontSize >= 18.66 && fontWeight >= 700);
      const minRatio = isLarge ? 3.0 : 4.5;
      if (ratio < minRatio) {
        contrastFailures += 1;
        findings.push({
          severity: 'HIGH',
          viewport: ${JSON.stringify(viewportLabel)},
          rule: 'computed-contrast',
          element: describe(el),
          detail: 'Computed contrast ' + ratio + ':1 < ' + minRatio + ':1',
          fix: 'Darken foreground text or strengthen surface separation to meet WCAG AA',
        });
      }
    }

    // 3. Rendered interactive tap target size (accounting for ::before/::after expanded hit areas)
    const minTarget = ${isMobile ? 44 : 32};
    let targetFailures = 0;
    const interactive = document.querySelectorAll('button, a[href], input:not([type="hidden"]), select, [role="button"], [role="tab"], [role="switch"], [role="radio"]');
    for (const el of interactive) {
      if (targetFailures >= 8) break;
      if (!isVisible(el)) continue;
      const cs = getComputedStyle(el);
      // Inline prose links inside paragraphs are exempt from 44x44 box rule
      if (el.tagName === 'A' && cs.display === 'inline') continue;
      const rect = el.getBoundingClientRect();
      let effW = rect.width;
      let effH = rect.height;
      for (const pseudo of ['::before', '::after']) {
        const ps = getComputedStyle(el, pseudo);
        if (ps.content && ps.content !== 'none' && ps.position === 'absolute') {
          const pw = parseFloat(ps.width) || 0;
          const ph = parseFloat(ps.height) || 0;
          if (pw > effW) effW = pw;
          if (ph > effH) effH = ph;
        }
      }
      if (effW < minTarget - 0.5 || effH < minTarget - 0.5) {
        targetFailures += 1;
        findings.push({
          severity: ${isMobile ? "'HIGH'" : "'MEDIUM'"},
          viewport: ${JSON.stringify(viewportLabel)},
          rule: 'tap-target-size',
          element: describe(el),
          detail: 'Rendered target ' + Math.round(effW) + 'x' + Math.round(effH) + 'px (< ' + minTarget + 'x' + minTarget + 'px)',
          fix: 'Ensure minimum ' + minTarget + 'x' + minTarget + 'px hit target or expand with an absolute pseudo-element',
        });
      }
    }

    // 4. Concentric border radius check on nested rounded boxes (padding 1..24px)
    let radiusFailures = 0;
    for (const el of allElements) {
      if (radiusFailures >= 5) break;
      if (!isVisible(el)) continue;
      const cs = getComputedStyle(el);
      const outerR = parseFloat(cs.borderTopLeftRadius) || 0;
      if (outerR < 6 || outerR >= 500) continue;
      const pad = parseFloat(cs.paddingTop) || 0;
      if (pad < 2 || pad > 24) continue;
      const firstChild = Array.from(el.children).find((c) => isVisible(c));
      if (!firstChild) continue;
      const childCs = getComputedStyle(firstChild);
      const childBg = parseRgba(childCs.backgroundColor);
      if (!childBg || childBg[3] < 0.05) continue;
      const innerR = parseFloat(childCs.borderTopLeftRadius) || 0;
      if (innerR < 4 || innerR >= 500) continue;
      const expectedOuter = innerR + pad;
      if (Math.abs(outerR - expectedOuter) > 3) {
        radiusFailures += 1;
        findings.push({
          severity: 'LOW',
          viewport: ${JSON.stringify(viewportLabel)},
          rule: 'concentric-radius',
          element: describe(el),
          detail: 'Outer radius ' + Math.round(outerR) + 'px with padding ' + Math.round(pad) + 'px and inner radius ' + Math.round(innerR) + 'px (expected ~' + Math.round(expectedOuter) + 'px)',
          fix: 'Match nested corners concentrically: outerRadius = innerRadius + padding',
        });
      }
    }

    // 5. Broken or unsized images (CLS risk)
    for (const img of document.querySelectorAll('img')) {
      if (!isVisible(img)) continue;
      if (!img.complete || img.naturalWidth === 0) {
        findings.push({
          severity: 'HIGH',
          viewport: ${JSON.stringify(viewportLabel)},
          rule: 'broken-image',
          element: describe(img),
          detail: 'Image failed to load (naturalWidth === 0)',
          fix: 'Verify image path and provide valid fallback asset',
        });
      } else if (!img.getAttribute('width') || !img.getAttribute('height')) {
        findings.push({
          severity: 'LOW',
          viewport: ${JSON.stringify(viewportLabel)},
          rule: 'unsized-image',
          element: describe(img),
          detail: 'Image missing explicit width/height attributes (layout shift risk)',
          fix: 'Declare explicit width and height attributes on <img>',
        });
      }
    }

    // 6. Stuck opacity: 0 sections/headings in viewport
    for (const el of document.querySelectorAll('section, article, h1, h2')) {
      const cs = getComputedStyle(el);
      const rect = el.getBoundingClientRect();
      if (cs.display !== 'none' && cs.visibility !== 'hidden' && Number(cs.opacity) === 0 && rect.height > 20) {
        findings.push({
          severity: 'MEDIUM',
          viewport: ${JSON.stringify(viewportLabel)},
          rule: 'stuck-invisible-reveal',
          element: describe(el),
          detail: 'Element is rendered at opacity: 0 (possible stuck scroll reveal)',
          fix: 'Default SSR content to opacity: 1 and add a passive scroll-settle fallback sweep',
        });
      }
    }

    // 7. Root font smoothing check (desktop pass only)
    if (${!isMobile}) {
      const rootSmoothing = getComputedStyle(document.documentElement).webkitFontSmoothing;
      if (rootSmoothing && rootSmoothing !== 'antialiased') {
        findings.push({
          severity: 'LOW',
          viewport: ${JSON.stringify(viewportLabel)},
          rule: 'font-smoothing',
          element: 'html',
          detail: 'Root -webkit-font-smoothing is "' + rootSmoothing + '" instead of "antialiased"',
          fix: 'Add -webkit-font-smoothing: antialiased on html for crisp macOS text rendering',
        });
      }
    }

    return findings;
  })()`;
}

function computeScore(findings) {
  const weights = { HIGH: 15, MEDIUM: 8, LOW: 3 };
  let score = 100;
  for (const f of findings) {
    score -= weights[f.severity] || 5;
  }
  return Math.max(0, score);
}

function renderTable(target, score, findings, savedShots) {
  const verdict = score >= 90 ? 'Approve' : score >= 70 ? 'Needs changes' : 'Block';
  const lines = [
    `Apple Craft Live Audit — Score: ${score}/100 (${verdict})`,
    `Target: ${target}`,
  ];
  if (savedShots.length > 0) {
    lines.push(`Screenshots: ${savedShots.join(', ')}`);
  }
  if (findings.length === 0) {
    lines.push('', '0 live DOM/visual findings across desktop (1440×900) and mobile (390×844).');
    return lines.join('\n');
  }
  lines.push(
    '',
    '| Severity | Viewport | Rule | Element | Detail | Fix |',
    '| --- | --- | --- | --- | --- | --- |',
  );
  for (const f of findings) {
    lines.push(`| \`${f.severity}\` | ${f.viewport} | \`${f.rule}\` | \`${f.element}\` | ${f.detail} | ${f.fix} |`);
  }
  return lines.join('\n');
}

async function runAudit(opts) {
  const chromePath = findChrome(opts.chrome);
  const url = /^https?:\/\//i.test(opts.target)
    ? opts.target
    : pathToFileURL(path.resolve(opts.target)).href;

  const port = await getFreePort();
  const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'apple-audit-'));
  const chrome = spawn(
    chromePath,
    [
      '--headless=new',
      '--disable-gpu',
      '--no-sandbox',
      '--disable-dev-shm-usage',
      `--remote-debugging-port=${port}`,
      `--user-data-dir=${userDataDir}`,
      'about:blank',
    ],
    { stdio: 'ignore' },
  );

  let client = null;
  const savedShots = [];
  try {
    const wsUrl = await waitForDevTools(port, opts.timeout);
    client = new MinimalCDPClient(wsUrl);
    await client.connect();
    await client.send('Page.enable');
    await client.send('Runtime.enable');

    const findings = [];
    const passes = [
      { label: 'desktop-1440', width: 1440, height: 900, mobile: false, shot: 'desktop-light.png' },
      { label: 'mobile-390', width: 390, height: 844, mobile: true, shot: 'mobile-light.png' },
    ];

    if (opts.screenshots) fs.mkdirSync(opts.screenshots, { recursive: true });

    for (const pass of passes) {
      await client.send('Emulation.setDeviceMetricsOverride', {
        width: pass.width,
        height: pass.height,
        deviceScaleFactor: 2,
        mobile: pass.mobile,
      });
      await client.send('Emulation.setTouchEmulationEnabled', {
        enabled: pass.mobile,
        maxTouchPoints: pass.mobile ? 5 : 1,
      });
      await client.send('Emulation.setEmitTouchEventsForMouse', {
        enabled: pass.mobile,
        configuration: pass.mobile ? 'mobile' : 'desktop',
      });
      await client.send('Page.navigate', { url });
      // Wait for complete load + layout settle
      const start = Date.now();
      while (Date.now() - start < opts.timeout) {
        const ready = await client.send('Runtime.evaluate', {
          expression: 'document.readyState',
          returnByValue: true,
        });
        if (ready?.result?.value === 'complete') break;
        await new Promise((r) => setTimeout(r, 80));
      }
      await new Promise((r) => setTimeout(r, 220));

      const evalRes = await client.send('Runtime.evaluate', {
        expression: buildInspectorExpression(pass.label, pass.mobile),
        returnByValue: true,
      });
      if (Array.isArray(evalRes?.result?.value)) {
        findings.push(...evalRes.result.value);
      }

      if (opts.screenshots) {
        const cap = await client.send('Page.captureScreenshot', { format: 'png' });
        const outPath = path.join(opts.screenshots, pass.shot);
        fs.writeFileSync(outPath, Buffer.from(cap.data, 'base64'));
        savedShots.push(outPath);
      }
    }

    // Optional dark-mode screenshot pass
    if (opts.screenshots) {
      await client.send('Emulation.setDeviceMetricsOverride', {
        width: 1440,
        height: 900,
        deviceScaleFactor: 2,
        mobile: false,
      });
      await client.send('Emulation.setEmulatedMedia', {
        features: [{ name: 'prefers-color-scheme', value: 'dark' }],
      });
      await client.send('Runtime.evaluate', {
        expression: 'document.documentElement.setAttribute("data-theme", "dark");',
      });
      await new Promise((r) => setTimeout(r, 240));
      const cap = await client.send('Page.captureScreenshot', { format: 'png' });
      const outPath = path.join(opts.screenshots, 'desktop-dark.png');
      fs.writeFileSync(outPath, Buffer.from(cap.data, 'base64'));
      savedShots.push(outPath);
    }

    // Reduced-motion check: confirm no long transition durations survive prefers-reduced-motion: reduce
    await client.send('Emulation.setEmulatedMedia', {
      features: [{ name: 'prefers-reduced-motion', value: 'reduce' }],
    });
    await new Promise((r) => setTimeout(r, 120));
    const rmCheck = await client.send('Runtime.evaluate', {
      expression: `(() => {
        const longEls = [];
        for (const el of document.querySelectorAll('button, a, .card, .puck, .modal, .sheet')) {
          const cs = getComputedStyle(el);
          const dur = parseFloat(cs.transitionDuration) || 0;
          if (dur > 0.25) longEls.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : ''));
        }
        return longEls.slice(0, 3);
      })()`,
      returnByValue: true,
    });
    const survivingMotion = rmCheck?.result?.value || [];
    if (survivingMotion.length > 0) {
      findings.push({
        severity: 'MEDIUM',
        viewport: 'reduced-motion',
        rule: 'reduced-motion-not-honored',
        element: survivingMotion.join(', '),
        detail: 'Transition duration > 250ms persists under prefers-reduced-motion: reduce',
        fix: 'Add @media (prefers-reduced-motion: reduce) fallback limiting motion to short fades or instant switches',
      });
    }

    const score = computeScore(findings);
    return { target: opts.target, score, findings, screenshots: savedShots };
  } finally {
    if (client) {
      try {
        await client.send('Browser.close');
      } catch {
        // Ignore close errors.
      }
      client.close();
    }
    try {
      chrome.kill('SIGTERM');
      await new Promise((resolve) => {
        const t = setTimeout(resolve, 1500);
        chrome.once('exit', () => {
          clearTimeout(t);
          resolve();
        });
      });
    } catch {
      // Ignore kill errors.
    }
    try {
      fs.rmSync(userDataDir, { recursive: true, force: true, maxRetries: 5, retryDelay: 60 });
    } catch {
      // Ignore temp cleanup race.
    }
  }
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help || !opts.target) {
    printHelp();
    process.exit(opts.help ? 0 : 2);
  }

  try {
    const result = await runAudit(opts);
    if (opts.format === 'json') {
      console.log(JSON.stringify(result, null, 2));
    } else {
      console.log(renderTable(result.target, result.score, result.findings, result.screenshots));
    }
    if (opts.failUnder > 0 && result.score < opts.failUnder) {
      process.exit(1);
    }
  } catch (err) {
    console.error(`Audit error: ${err.message}`);
    process.exit(2);
  }
}

main();
