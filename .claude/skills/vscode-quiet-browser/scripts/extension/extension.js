// VS Code Quiet Browser (loader). Loads core.js from ~/.vscode-quiet-browser (put there by install.py), so a new core can be started
// with the "reload" operation - no window reload, and open tabs stay connected. Never loads code from a project folder.
const fs = require('fs'), os = require('os'), path = require('path');
const HOME_CORE = path.join(os.homedir(), '.vscode-quiet-browser', 'core.js');
const state = { tabs: new Map(), last: null, reload: null };
let core = null, ctx = null;

function load() {
  const dev = ctx.extensionMode === 2;   // Development: the test window uses the core next to it
  const file = !dev && fs.existsSync(HOME_CORE) ? HOME_CORE : path.join(__dirname, 'core.js');
  delete require.cache[require.resolve(file)];
  const next = require(file);            // a broken file throws here, and the running core keeps going
  if (core) core.stop();
  core = next;
  core.start(ctx, state);
}
state.reload = () => { try { load(); } catch (e) { console.error('quiet-browser reload failed', e); } };

exports.activate = c => { ctx = c; load(); };
exports.deactivate = () => { for (const t of state.tabs.values()) { try { t.cdp.close(); } catch (e) {} } if (core) core.stop(); };
