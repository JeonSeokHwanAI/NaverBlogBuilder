// VS Code Quiet Browser (core): drives integrated-browser tabs it opened, for local scripts, through the browser's own input
// (the user's real mouse and keyboard are never used). Fixed operations only: there is no "run any JavaScript".
// The editor-browser + requestCDPProxy connection follows gerbillinae/vscode-browser-mcp (MIT, see THIRD_PARTY_LICENSE.txt).
const vscode = require('vscode');
const http = require('http'), fs = require('fs'), os = require('os'), path = require('path'), crypto = require('crypto');

const CORE = '0.9.6';
const SESSION = 'vscode-quiet-browser';
const DIR = path.join(os.homedir(), '.vscode-quiet-browser');
const sleep = ms => new Promise(r => setTimeout(r, ms));
// S = state kept by the loader across reloads: { tabs: Map(name -> connection), last }. conn = the tab of the running operation (operations run one at a time).
let S = null, conn = null, info = null, server = null, folder = null;

// ---- which sites: <folder>/.claude/skills/vscode-quiet-browser/sites.txt
// one pattern per line ("*" = every site, "*.example.com", "host:port"); "!" in front = never; "#" = comment. No file = every site.
function allowed(u) {
  let x;
  try { x = new URL(u); } catch (e) { return false; }
  if (x.protocol !== 'http:' && x.protocol !== 'https:') return false;
  let lines = ['*'];
  try { if (folder) lines = fs.readFileSync(path.join(folder, '.claude', 'skills', 'vscode-quiet-browser', 'sites.txt'), 'utf8').split(/\r?\n/).map(l => l.trim()).filter(l => l && !l.startsWith('#')); } catch (e) {}
  const hit = p => p === '*' || (p.startsWith('*.') ? x.hostname === p.slice(2) || x.hostname.endsWith(p.slice(1)) : p === x.hostname || p === x.host);
  if (lines.some(l => l.startsWith('!') && hit(l.slice(1)))) return false;
  return lines.some(l => !l.startsWith('!') && hit(l));
}

// ---- fixed page functions (arguments are passed as data)
const CLICKABLE = 'a,button,input,textarea,select,label,summary,[role=button],[role=link],[role=tab],[role=menuitem],[role=checkbox],[role=radio],[role=option],[contenteditable=true],[onclick]';
const PAGE = {
  info: `() => ({ href: location.href, title: document.title, ready: document.readyState, visible: document.visibilityState, hasFocus: document.hasFocus(),
    scrollY: Math.round(scrollY), height: document.documentElement.scrollHeight, view: [innerWidth, innerHeight], frames: document.querySelectorAll('iframe').length })`,
  text: `a => { const t = (document.querySelector(a.sel || 'body') || { innerText: '' }).innerText || ''; return { length: t.length, text: t.slice(a.from || 0, (a.from || 0) + Math.min(a.max || 4000, 20000)) }; }`,
  // list elements that match a selector and/or contain a text; nothing is changed on the page
  query: `a => { const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
    const name = e => (e.innerText || e.getAttribute('aria-label') || e.placeholder || e.title || e.alt || (e.type === 'password' ? '' : e.value) || '').replace(/\\s+/g, ' ').trim();
    let L = [...document.querySelectorAll(a.sel || ${JSON.stringify(CLICKABLE)})];
    if (a.text) { L = L.filter(e => a.exact ? name(e) === a.text : name(e).includes(a.text)); L = L.filter(e => !L.some(o => o !== e && e.contains(o))); }
    if (!a.hidden) L = L.filter(vis);
    return { count: L.length, items: L.slice(0, Math.min(a.max || 40, 200)).map((e, i) => { const r = e.getBoundingClientRect(); return { i, tag: e.tagName.toLowerCase(), name: name(e).slice(0, 80), cls: String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).slice(0, 120),
      id: e.id || undefined, type: e.type || undefined, href: e.href && String(e.href.baseVal || e.href).slice(0, 200) || undefined, data: Object.keys(e.dataset || {}).length ? JSON.stringify(e.dataset).slice(0, 160) : undefined,
      state: ['aria-pressed', 'aria-selected', 'aria-expanded', 'aria-checked', 'disabled'].filter(k => e.hasAttribute(k)).map(k => k + '=' + e.getAttribute(k)).join(' ') || undefined, checked: e.checked || undefined, rect: [r.left, r.top, r.width, r.height].map(Math.round) }; }) }; }`,
  // pick exactly one element, bring it on screen, say where to point; marks it only in memory
  aim: `a => { const q = (${'__QUERY__'})({ ...a, max: 200 }); if (!q.count) return { why: 'not-found' };
    if (q.count > 1 && a.index === undefined) return { why: 'more-than-one', count: q.count, items: q.items.slice(0, 8) };
    const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
    const name = e => (e.innerText || e.getAttribute('aria-label') || e.placeholder || e.title || e.alt || (e.type === 'password' ? '' : e.value) || '').replace(/\\s+/g, ' ').trim();
    let L = [...document.querySelectorAll(a.sel || ${JSON.stringify(CLICKABLE)})];
    if (a.text) { L = L.filter(e => a.exact ? name(e) === a.text : name(e).includes(a.text)); L = L.filter(e => !L.some(o => o !== e && e.contains(o))); }
    if (!a.hidden) L = L.filter(vis);
    const e = L[a.index || 0]; if (!e) return { why: 'index-out-of-range', count: L.length };
    let r = e.getBoundingClientRect();
    if (r.top < 0 || r.left < 0 || r.bottom > innerHeight || r.right > innerWidth) { e.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' }); r = e.getBoundingClientRect(); }
    const x = r.left + r.width / 2, y = r.top + r.height / 2, top = document.elementFromPoint(x, y);
    if (!top || !(top === e || e.contains(top) || top.contains(e) && getComputedStyle(e).pointerEvents === 'none')) return { why: 'covered', by: top && top.tagName + '.' + String(top.className).slice(0, 60) };
    window.__qbTarget = e; window.__qbTrusted = null; addEventListener('click', v => { window.__qbTrusted = v.isTrusted; }, { capture: true, once: true });
    return { x, y, tag: e.tagName.toLowerCase(), name: name(e).slice(0, 80), type: e.type || '' }; }`,
  hover: `() => !!window.__qbTarget && window.__qbTarget.matches(':hover')`,
  after: `() => ({ trusted: window.__qbTrusted, href: location.href })`,
  focused: `() => { let e = document.activeElement, frame = false; const t = window.__qbTarget;
    while (e && e.tagName === 'IFRAME') { frame = true; try { e = e.contentDocument.activeElement; } catch (x) { return { same: false, crossFrame: true }; } if (!e) break; }
    return { same: !!e && !!t && (frame || e === t || t.contains(e)), frame, password: !!e && e.type === 'password', editable: !!e && (e.isContentEditable || ['INPUT', 'TEXTAREA'].includes(e.tagName)),
      length: e ? (e.value !== undefined ? e.value.length : (e.innerText || '').length) : 0 }; }`,
  select: `a => { const R = [...document.querySelectorAll(a.sel)].filter(e => e.type === 'radio');
    if (R.length) { const lab = e => ((e.labels && e.labels[0] && e.labels[0].innerText) || '').trim(); const o = R.filter(e => lab(e) === a.option); if (o.length !== 1) return { why: 'radio-count ' + o.length, options: R.map(lab).slice(0, 60) };
      o[0].checked = true; o[0].dispatchEvent(new Event('input', { bubbles: true })); o[0].dispatchEvent(new Event('change', { bubbles: true })); if (o[0].labels && o[0].labels[0]) o[0].labels[0].click(); return { chosen: lab(o[0]), radio: true }; }
    const L = [...document.querySelectorAll(a.sel)].filter(e => e.tagName === 'SELECT'); if (L.length !== 1) return { why: 'select-count ' + L.length };
    const o = [...L[0].options].filter(x => x.text.trim() === a.option); if (o.length !== 1) return { why: 'option-count ' + o.length, options: [...L[0].options].map(x => x.text.trim()).slice(0, 60) };
    L[0].value = o[0].value; L[0].dispatchEvent(new Event('input', { bubbles: true })); L[0].dispatchEvent(new Event('change', { bubbles: true })); return { chosen: L[0].selectedOptions[0].text.trim() }; }`,
  selectAll: `() => { const e = document.activeElement; if (e && e.select) e.select(); else if (e && e.isContentEditable) getSelection().selectAllChildren(e); }`,
  img: `a => { const L = [...document.querySelectorAll(a.sel || 'img')].filter(e => e.tagName === 'IMG' && e.getClientRects().length); if (!L.length) return { why: 'not-found' }; if (L.length > 1 && a.index === undefined) return { why: 'more-than-one', count: L.length }; const e = L[a.index || 0]; if (!e) return { why: 'index-out-of-range' }; return { src: e.currentSrc || e.src, w: e.naturalWidth, h: e.naturalHeight }; }`,
  scroll: `a => { scrollBy({ top: a.dy || 0, left: a.dx || 0, behavior: 'instant' }); return Math.round(scrollY); }`,
  has: `a => { if (a.sel) { const L = [...document.querySelectorAll(a.sel)].filter(e => e.getClientRects().length); if (!a.text) return L.length > 0; return L.some(e => (e.innerText || '').includes(a.text)); } return (document.body ? document.body.innerText : '').includes(a.text); }`,
};
PAGE.aim = PAGE.aim.replace('__QUERY__', () => PAGE.query);

// ---- connection
function cdpConnect(url) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(url), wait = new Map();
    let id = 0;
    const api = {
      open: true, onEvent: null, onClose: null,
      close: () => ws.close(),
      send: (method, params = {}, sessionId, ms = 20000) => new Promise((ok, no) => {
        const i = ++id, timer = setTimeout(() => { wait.delete(i); no(new Error('timeout ' + method)); }, ms);
        wait.set(i, { ok, no, timer });
        ws.send(JSON.stringify({ id: i, method, params, sessionId }));
      }),
    };
    ws.onopen = () => resolve(api);
    ws.onerror = () => reject(new Error('CDP connection failed'));
    ws.onclose = () => {
      api.open = false;
      for (const w of wait.values()) { clearTimeout(w.timer); w.no(new Error('the tab was closed')); }
      wait.clear();
      if (api.onClose) api.onClose();
    };
    ws.onmessage = m => {
      const d = JSON.parse(m.data);
      if (d.method) { if (api.onEvent) api.onEvent(d.method, d.params || {}); return; }
      const w = wait.get(d.id);
      if (!w) return;
      wait.delete(d.id);
      clearTimeout(w.timer);
      if (d.error) w.no(new Error(d.error.message)); else w.ok(d.result || {});
    };
  });
}

function bind(c) {
  // a page alert would block everything: record its text and dismiss it. A question is
  // answered "cancel" unless this click named the expected question text (accept).
  c.cdp.onEvent = (method, params) => {
    if (method !== 'Page.javascriptDialogOpening') return;
    c.dialogs.push({ type: params.type, message: String(params.message).slice(0, 300) });
    c.cdp.send('Page.handleJavaScriptDialog', { accept: params.type === 'alert' || (params.type === 'confirm' && !!c.accept && String(params.message).includes(c.accept)) }, c.sid).catch(() => {});
  };
}

async function backToTerminal() {
  if (vscode.window.terminals.length) await Promise.resolve(vscode.commands.executeCommand('workbench.action.terminal.focus')).catch(() => {});
}

async function launch(url, name) {
  let sub, timer;
  const tag = crypto.randomBytes(6).toString('hex');
  const child = new Promise((ok, no) => {
    timer = setTimeout(() => no(new Error('browser did not start in 20s')), 20000);
    sub = vscode.debug.onDidStartDebugSession(s => {
      if (s.parentSession && s.parentSession.configuration.bridgeTag === tag && /editor-browser$/.test(s.type)) ok(s);
    });
  });
  child.catch(() => {});
  try {
    // open the tab WITHOUT keyboard focus, then attach to it by a one-time address; js-debug's own "launch" would take the focus
    const blank = 'about:blank#' + tag;
    const before = vscode.window.tabGroups.all.flatMap(g => g.tabs).length;
    await vscode.commands.executeCommand('_workbench.open', vscode.Uri.from({ scheme: 'vscode-browser', path: '/' + crypto.randomUUID() }),
      [Math.max(0, (vscode.window.tabGroups.activeTabGroup.viewColumn || 1) - 1), { preserveFocus: true,   // the column in use: without it VS Code may split the editor
        pinned: true, viewState: { url: blank } }]);
    for (let i = 0; i < 20 && vscode.window.tabGroups.all.flatMap(g => g.tabs).length <= before; i++) await sleep(100);
    await sleep(400);
    const started = await vscode.debug.startDebugging(undefined,
      { type: 'editor-browser', request: 'attach', name: SESSION, bridgeTag: tag, urlFilter: blank, internalConsoleOptions: 'neverOpen' },
      { noDebug: true, suppressDebugToolbar: true, suppressDebugView: true, suppressDebugStatusbar: true });
    if (!started) throw new Error('startDebugging returned false');
    const session = await child;
    const p = await session.customRequest('requestCDPProxy');
    const cdp = await cdpConnect(`ws://${p.host}:${p.port}${p.path || ''}`);
    let sid;
    try {
      const b = await cdp.send('Target.attachToBrowserTarget');
      if (b.sessionId) {
        const { targetInfos } = await cdp.send('Target.getTargets', {}, b.sessionId);
        const t = targetInfos.find(x => x.type === 'page');
        if (t) sid = (await cdp.send('Target.attachToTarget', { targetId: t.targetId, flatten: true }, b.sessionId)).sessionId;
      }
    } catch (e) { /* older proxies need no session */ }
    const c = { cdp, sid, root: session.parentSession, dialogs: [], name };
    conn = c;
    S.tabs.set(name, c);
    cdp.onClose = () => { if (S.tabs.get(name) === c) S.tabs.delete(name); };
    bind(c);
    await cdp.send('JsDebug.subscribe', { events: ['Page.*'] }).catch(() => {});
    await cdp.send('Page.enable', {}, sid).catch(() => {});
    await cdp.send('Emulation.setFocusEmulationEnabled', { enabled: true }, sid).catch(() => {});
    await cdp.send('Page.navigate', { url }, sid);
  } finally {
    clearTimeout(timer);
    sub.dispose();
  }
}

const need = () => { if (!conn || !conn.cdp.open) throw new Error('no such tab'); };
async function run(name, arg = {}) {
  const r = await conn.cdp.send('Runtime.evaluate', { expression: `(${PAGE[name]})(${JSON.stringify(arg)})`, returnByValue: true }, conn.sid);
  if (r.exceptionDetails) throw new Error('page: ' + String((r.exceptionDetails.exception || {}).description || r.exceptionDetails.text).split('\n')[0].slice(0, 200));
  return r.result.value;
}
// every operation on the page first checks that the page now open is still an allowed site (it may have redirected)
async function here() {
  need();
  const i = await run('info');
  if (!allowed(i.href)) throw new Error('site not allowed: ' + i.href.split(/[?#]/)[0]);
  return i;
}
async function settle(ms = 15000, from = null) {
  const t = Date.now();
  let i = null;
  while (Date.now() - t < ms) {
    try { i = await run('info'); if (i.ready === 'complete' && i.href !== 'about:blank' && i.href !== from) break; } catch (e) { if (!conn || !conn.cdp.open) throw e; }
    await sleep(250);
  }
  return here();
}
const mouse = (type, x, y, extra = {}) => conn.cdp.send('Input.dispatchMouseEvent', { type, x, y, ...extra }, conn.sid);
async function click(a) {
  const at = await run('aim', a);
  if (at.why) return { result: at.why, ...at };
  await mouse('mouseMoved', at.x, at.y);
  await sleep(250);
  if (!(await run('hover'))) return { result: 'not-under-pointer', target: at };
  for (let n = 1; n <= (a.times === 3 ? 3 : 1); n++) {   // times: 3 = select the whole paragraph
    await mouse('mousePressed', at.x, at.y, { button: 'left', clickCount: n });
    await mouse('mouseReleased', at.x, at.y, { button: 'left', clickCount: n });
  }
  return { result: 'clicked', target: { tag: at.tag, name: at.name, type: at.type } };
}
// drag: press on one element, move in small steps (page sees real mousemove), release on another (or dx/dy away). Never the user's mouse.
async function drag(a) {
  const at = await run('aim', pick(a));
  if (at.why) return { result: at.why, ...at };
  let to;
  if (a.to_sel || a.to_text) { to = await run('aim', pick({ sel: a.to_sel, text: a.to_text, exact: a.to_exact, index: a.to_index })); if (to.why) return { result: 'to-' + to.why }; }
  else to = { x: at.x + (a.dx || 0), y: at.y + (a.dy || 0) };
  const tx = to.x + (a.ox || 0), ty = to.y + (a.oy || 0);
  await mouse('mouseMoved', at.x, at.y); await sleep(200);
  await mouse('mousePressed', at.x, at.y, { button: 'left', buttons: 1, clickCount: 1 }); await sleep(200);
  const N = 12;
  for (let i = 1; i <= N; i++) { await mouse('mouseMoved', at.x + (tx - at.x) * i / N, at.y + (ty - at.y) * i / N, { button: 'left', buttons: 1 }); await sleep(60); }
  await sleep(200);
  await mouse('mouseReleased', tx, ty, { button: 'left', buttons: 0, clickCount: 1 });
  await sleep(500);
  return { result: 'dragged', from: { x: at.x, y: at.y, name: at.name }, to: { x: tx, y: ty } };
}
const KEYS = { Enter: 13, Escape: 27, Tab: 9, Backspace: 8, Delete: 46, ArrowUp: 38, ArrowDown: 40, ArrowLeft: 37, ArrowRight: 39, PageUp: 33, PageDown: 34, Home: 36, End: 35 };
async function key(k) {
  if (!KEYS[k]) throw new Error('key not allowed');
  const p = { key: k, code: k, windowsVirtualKeyCode: KEYS[k], ...(k === 'Enter' ? { text: '\r' } : {}) };
  await conn.cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', ...p }, conn.sid);
  await conn.cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', ...p }, conn.sid);
}
const pick = a => ({ sel: a.sel, text: a.text, exact: !!a.exact, index: Number.isInteger(a.index) ? a.index : undefined, max: a.max, hidden: !!a.hidden, times: a.times });

const OPS = {
  ping: async () => ({ vscode: vscode.version, folder, focused: vscode.window.state.focused, tabs: [...S.tabs.keys()], core: CORE }),
  // same name = same tab, otherwise a new tab. No name = the site's host name. keep = if that tab is already there, leave it as it is.
  open: async a => {
    if (typeof a.url !== 'string' || !allowed(a.url)) throw new Error('site not allowed');
    const name = a.tab || new URL(a.url).hostname;
    conn = S.tabs.get(name) || null;
    S.last = name;
    if (conn && conn.cdp.open) {
      const b = await run('info').catch(() => ({}));
      if (a.keep) return { ...(await here()), tab: name, kept: true };
      if (conn.guard && !a.force) throw new Error('guarded tab (writing in progress), left as it is: ' + name);
      await conn.cdp.send('Page.navigate', { url: a.url }, conn.sid).catch(() => {});
      return { ...(await settle(15000, b.href === a.url ? null : b.href)), tab: name };
    }
    await launch(a.url, name);
    conn.guard = !!a.guard;   // a guarded tab is not navigated or closed without force (VS Code does not ask about unsaved writing)
    return { ...(await settle()), tab: name };
  },
  tabs: async () => {
    const out = [];
    for (const [name, c] of [...S.tabs]) { conn = c; const i = await run('info').catch(() => null); if (i) out.push({ tab: name, title: i.title.slice(0, 60), href: i.href.split(/[?#]/)[0], last: name === S.last }); else S.tabs.delete(name); }
    return out;
  },
  info: async () => ({ ...(await here()), dialogs: conn.dialogs, tab: conn.name }),
  text: async a => { await here(); return run('text', { sel: a.sel, max: a.max, from: a.from }); },
  query: async a => { await here(); return run('query', pick(a)); },
  click: async a => { await here(); if (!a.sel && !a.text) throw new Error('sel or text needed'); const c = conn, n = c.dialogs.length; c.accept = typeof a.accept === 'string' && a.accept.length >= 6 ? a.accept : null; let r; try { r = await click(pick(a)); if (c.accept) await sleep(800); } finally { c.accept = null; } if (c.dialogs.length > n) r.dialogs = c.dialogs.slice(n); if (r.result === 'clicked') { await sleep(1000); Object.assign(r, await run('after').catch(() => ({}))); await backToTerminal(); } return r; },
  // the bytes of one <img> already shown on the page (no download, no "Save as" window)
  image: async a => {
    await here();
    const m = await run('img', pick(a));
    if (m.why) return { result: m.why, ...m };
    const grab = async u => { const b = await conn.cdp.send('Runtime.evaluate', { expression: `fetch(${JSON.stringify(u)}, { credentials: 'include' }).then(r => { if (!r.ok) throw new Error(r.status); return r.blob(); }).then(b => new Promise(ok => { const f = new FileReader(); f.onload = () => ok(f.result.split(',')[1]); f.readAsDataURL(b); }))`, awaitPromise: true, returnByValue: true }, conn.sid, 60000).catch(() => null); return b && !b.exceptionDetails && b.result && b.result.value || null; };
    // Google image addresses end in "=s1024-…" (shrunk): ask for the original size of the same picture
    const orig = a.full && /^https:\/\/[^/]*googleusercontent\.com\//.test(m.src) && /=[a-z][^=\/]*$/.test(m.src) ? m.src.replace(/=[a-z][^=\/]*$/, '=s0') : null;
    if (orig) { const d = await grab(orig); if (d) return { result: 'image', data: d, full: true }; }
    const tree = await conn.cdp.send('Page.getResourceTree', {}, conn.sid);
    const frames = [];
    (function walk(t) { frames.push(t.frame.id); (t.childFrames || []).forEach(walk); })(tree.frameTree);
    for (const frameId of frames) {
      const r = await conn.cdp.send('Page.getResourceContent', { frameId, url: m.src }, conn.sid, 30000).catch(() => null);
      if (r && r.base64Encoded) return { result: 'image', data: r.content, w: m.w, h: m.h, kind: m.src.split('/').slice(0, 3).join('/') };
    }
    const d = await grab(m.src);
    if (d) return { result: 'image', data: d, w: m.w, h: m.h };
    return { result: 'no-data', kind: m.src.slice(0, 40), w: m.w, h: m.h };
  },
  // click a download button of a picture and take the picture's bytes as they arrive; the page's own download is stopped, so no "Save as" window.
  // (VS Code ignores Browser.setDownloadBehavior.) match = part of the address the picture comes from.
  grab: async a => {
    await here();
    if ((!a.sel && !a.text) || typeof a.match !== 'string' || a.match.length < 6) throw new Error('sel/text and match needed');
    const c = conn, old = c.cdp.onEvent, seen = [];
    let got = null;
    const end = r => c.cdp.send('Fetch.continueRequest', { requestId: r }, c.sid).catch(() => {});
    c.cdp.onEvent = (m, p) => {
      if (m !== 'Fetch.requestPaused') return old && old(m, p);
      const type = ((p.responseHeaders || []).find(h => h.name.toLowerCase() === 'content-type') || {}).value || '';
      seen.push([p.responseStatusCode, type, p.request.url.slice(0, 60)]);
      if (p.responseStatusCode !== 200 || !/^image\//.test(type)) return void end(p.requestId);
      c.cdp.send('Fetch.getResponseBody', { requestId: p.requestId }, c.sid, 60000).then(b => {
        const data = b.base64Encoded ? b.body : Buffer.from(b.body, 'latin1').toString('base64');
        if (!got || data.length > got.length) got = data;
        return c.cdp.send('Fetch.failRequest', { requestId: p.requestId, errorReason: 'Aborted' }, c.sid);
      }).catch(() => end(p.requestId));
    };
    try {
      await c.cdp.send('JsDebug.subscribe', { events: ['Page.*', 'Fetch.*'] }).catch(() => {});
      await c.cdp.send('Fetch.enable', { patterns: [{ urlPattern: '*' + a.match + '*', requestStage: 'Response' }] }, c.sid);
      const r = await click(pick(a));
      if (r.result !== 'clicked') return r;
      for (let i = 0; i < 80 && !got; i++) await sleep(400);
      if (got) await sleep(1500);
      return got ? { result: 'image', data: got, seen } : { result: 'no-data', seen };
    } finally {
      await c.cdp.send('Fetch.disable', {}, c.sid).catch(() => {});
      c.cdp.onEvent = old;
    }
  },
  // press a button that asks for a file and hand the files over, so no file window opens. Only pictures inside this project.
  upload: async a => {
    await here();
    if ((!a.sel && !a.text && !(a.x >= 0 && a.y >= 0)) || !Array.isArray(a.files) || !a.files.length || a.files.length > 30) throw new Error('sel/text and files needed');
    const root = folder && fs.realpathSync(folder);
    const files = a.files.map(x => {
      const f = fs.realpathSync(path.resolve(String(x))), r = root ? path.relative(root, f) : '..';
      if (r.startsWith('..') || path.isAbsolute(r) || !/\.(png|jpe?g|gif|webp)$/i.test(f)) throw new Error('only pictures inside the project: ' + path.basename(f));
      return f;
    });
    const c = conn, old = c.cdp.onEvent;
    let opened = null;
    c.cdp.onEvent = (m, p) => { if (m === 'Page.fileChooserOpened') opened = p; else if (old) old(m, p); };
    try {
      await c.cdp.send('JsDebug.subscribe', { events: ['Page.*'] }).catch(() => {});
      await c.cdp.send('Page.setInterceptFileChooserDialog', { enabled: true }, c.sid);
      // x, y: press a point (from a shot) — reaches a file button inside an iframe
      let r; if (a.x >= 0 && a.y >= 0 && !a.sel && !a.text) { const x = Number(a.x), y = Number(a.y); await mouse('mouseMoved', x, y); await sleep(200); await mouse('mousePressed', x, y, { button: 'left', clickCount: 1 }); await mouse('mouseReleased', x, y, { button: 'left', clickCount: 1 }); r = { result: 'clicked' }; } else r = await click(pick(a));
      if (r.result !== 'clicked') return r;
      for (let i = 0; i < 25 && !opened; i++) await sleep(200);
      if (!opened) return { result: 'no-file-chooser' };
      if (files.length > 1 && opened.mode !== 'selectMultiple') return { result: 'one-file-only' };
      await c.cdp.send('DOM.setFileInputFiles', { files, backendNodeId: opened.backendNodeId }, c.sid, 30000);
      await backToTerminal();
      return { result: 'uploaded', count: files.length, mode: opened.mode };
    } finally {
      await c.cdp.send('Page.setInterceptFileChooserDialog', { enabled: false }, c.sid).catch(() => {});
      c.cdp.onEvent = old;
    }
  },
  type: async a => {
    await here();
    if (typeof a.value !== 'string' || (!a.sel && !a.text)) throw new Error('value and sel/text needed');
    const r = await click(pick(a));
    if (r.result !== 'clicked') return r;
    await sleep(200);
    const f = await run('focused');
    if (f.password) throw new Error('password fields are never typed into');
    if (!f.same || !f.editable) return { result: 'not-focused', target: r.target };
    if (a.clear) await run('selectAll');
    await conn.cdp.send('Input.insertText', { text: a.value }, conn.sid);
    const n = f.frame ? undefined : (await run('focused')).length;
    if (a.enter) { await key('Enter'); await sleep(800); }
    await backToTerminal();
    return { result: 'typed', target: r.target, length: n };
  },
  // put text where the caret already is (replaces a selection); each line break is an Enter key
  insert: async a => {
    await here();
    if (typeof a.value !== 'string') throw new Error('value needed');
    const f = await run('focused');
    if (f.password) throw new Error('password fields are never typed into');
    if (!f.editable) return { result: 'no-caret' };
    const lines = a.value.split(String.fromCharCode(13)).join('').split(String.fromCharCode(10));
    for (let i = 0; i < lines.length; i++) {
      if (i) { await key('Enter'); await sleep(150); }
      if (lines[i]) { await conn.cdp.send('Input.insertText', { text: lines[i] }, conn.sid); await sleep(150); }
    }
    await backToTerminal();
    return { result: 'inserted', lines: lines.length };
  },
  // site helpers installed in ~/.vscode-quiet-browser/plugins/<name>.js: { hosts: [...], fns: { name: 'a => ...' } }.
  // Only functions written in that file, only on its hosts. A request can choose a function and give it data, never code.
  plugin: async a => {
    const i = await here();
    if (!/^[a-z0-9-]+$/.test(a.name || '')) throw new Error('bad plugin name');
    const f = path.join(DIR, 'plugins', a.name + '.js');
    delete require.cache[f];
    const m = require(f);
    if (!m.hosts.includes(new URL(i.href).hostname)) throw new Error('plugin not for this site');
    if (!Object.hasOwn(m.fns, a.fn)) throw new Error('unknown function');
    const r = await conn.cdp.send('Runtime.evaluate', { expression: '(' + m.fns[a.fn] + ')(' + JSON.stringify(a.args || {}) + ')', returnByValue: true, awaitPromise: true }, conn.sid);
    if (r.exceptionDetails) throw new Error('page: ' + String((r.exceptionDetails.exception || {}).description || r.exceptionDetails.text).split(String.fromCharCode(10))[0].slice(0, 200));
    return r.result.value;
  },
  // choose one option of a <select> by its exact text
  select: async a => { await here(); if (!a.sel || typeof a.option !== 'string') throw new Error('sel and option needed'); return run('select', { sel: a.sel, option: a.option }); },
  // tap: click at a viewport point (x, y from a shot). Reaches into iframes that query/click cannot. Page-only mouse.
  tap: async a => { await here(); const x = Number(a.x), y = Number(a.y); if (!(x >= 0 && y >= 0)) throw new Error('x and y needed');
    const c = conn, n = c.dialogs.length; c.accept = typeof a.accept === 'string' && a.accept.length >= 6 ? a.accept : null;
    try { await mouse('mouseMoved', x, y); await sleep(200); await mouse('mousePressed', x, y, { button: 'left', clickCount: 1 }); await mouse('mouseReleased', x, y, { button: 'left', clickCount: 1 }); await sleep(c.accept ? 1400 : 600); } finally { c.accept = null; }
    await backToTerminal(); return { result: 'tapped', x, y, dialogs: c.dialogs.slice(n) }; },
  drag: async a => { await here(); if (!a.sel && !a.text) throw new Error('sel or text needed'); const r = await drag({ ...a, max: undefined }); await backToTerminal(); return r; },
  key: async a => { await here(); if ((await run('focused')).password) throw new Error('password fields are never typed into'); await key(a.key); await sleep(400); return here(); },
  scroll: async a => { await here(); return { scrollY: await run('scroll', { dy: a.dy, dx: a.dx }) }; },
  wait: async a => {
    const end = Date.now() + Math.min(a.sec || 20, 60) * 1000;
    while (Date.now() < end) { await here(); if ((await run('has', { sel: a.sel, text: a.text })) !== !!a.gone) return { found: true }; await sleep(400); }
    return { found: false };
  },
  shot: async a => { await here(); const r = await conn.cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 80, captureBeyondViewport: !!a.full }, conn.sid, 30000); return { jpeg: r.data }; },
  back: async () => {
    await here();
    if (conn.guard) throw new Error('guarded tab (writing in progress), left as it is: ' + conn.name);
    const h = await conn.cdp.send('Page.getNavigationHistory', {}, conn.sid);
    if (h.currentIndex < 1) throw new Error('no earlier page');
    if (!allowed(h.entries[h.currentIndex - 1].url)) throw new Error('site not allowed');
    await conn.cdp.send('Page.navigateToHistoryEntry', { entryId: h.entries[h.currentIndex - 1].id }, conn.sid);
    return settle(15000, h.entries[h.currentIndex].url);
  },
  close: async a => {
    if (!conn) return { closed: false };
    const c = conn;
    if (c.guard && !a.force) throw new Error('guarded tab (writing in progress), left as it is: ' + c.name);
    // Page.close closes the tab itself; stopping the debug session alone leaves the tab behind
    await c.cdp.send('Page.close', {}, c.sid, 4000).catch(() => {});
    await sleep(700);
    S.tabs.delete(c.name);
    c.cdp.close();
    await Promise.resolve(vscode.debug.stopDebugging(c.root)).catch(() => {});
    if (S.last === c.name) S.last = [...S.tabs.keys()].pop() || null;
    await backToTerminal();
    return { closed: true, tab: c.name };
  },
  reload: async () => { setTimeout(() => S.reload(), 200); return { reloading: true }; },
};

function start(ctx, state) {
  S = state;
  for (const c of S.tabs.values()) bind(c);   // tabs opened by an earlier core use this core's rules
  const dev = ctx.extensionMode === vscode.ExtensionMode.Development;
  // runs only in a window whose folder contains this skill (other projects' windows stay untouched)
  folder = (vscode.workspace.workspaceFolders || []).map(f => f.uri.fsPath).find(f => fs.existsSync(path.join(f, '.claude', 'skills', 'vscode-quiet-browser'))) || null;
  if (!dev && !folder) return;
  // test window only: closes its own window (not available in a normal install)
  if (dev) OPS.quit = async () => { setTimeout(() => vscode.commands.executeCommand('workbench.action.closeWindow'), 300); return { quitting: true }; };
  const token = crypto.randomBytes(24).toString('hex');
  let chain = Promise.resolve();
  server = http.createServer((req, res) => {
    const out = (code, o) => { res.writeHead(code, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(o)); };
    const t = Buffer.from(String(req.headers['x-token'] || '')), k = Buffer.from(token);
    if (req.method !== 'POST' || req.headers.origin || !/^127\.0\.0\.1:\d+$/.test(req.headers.host || '') ||
        t.length !== k.length || !crypto.timingSafeEqual(t, k)) return out(403, { error: 'refused' });
    const parts = [];
    let size = 0;
    req.on('data', d => { size += d.length; if (size > 400000) req.destroy(); else parts.push(d); });
    req.on('end', () => {
      chain = chain.then(async () => {
        try {
          const a = JSON.parse(Buffer.concat(parts).toString('utf8') || '{}');
          if (!Object.hasOwn(OPS, a.op)) throw new Error('unknown op');
          conn = S.tabs.get(a.tab || S.last) || null;
          out(200, { ok: true, data: await OPS[a.op](a) });
        } catch (e) { out(200, { ok: false, error: String(e.message || e) }); }
      });
    });
  });
  server.listen(0, '127.0.0.1', () => {
    fs.mkdirSync(DIR, { recursive: true });
    info = path.join(DIR, process.pid + '.json');
    fs.writeFileSync(info, JSON.stringify({ port: server.address().port, token, pid: process.pid, dev, folder, name: ctx.extension.packageJSON.name, version: ctx.extension.packageJSON.version, core: CORE }), { mode: 0o600 });
  });
}

function stop() {
  try { server.close(); } catch (e) {}
  try { fs.unlinkSync(info); } catch (e) {}
}
module.exports = { start, stop };
