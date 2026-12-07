// Functions that run inside the Naver write page (SmartEditor ONE). Installed by install_page.py to ~/.vscode-quiet-browser/plugins/naver.js
// getDocumentData / setDocumentData as used in csh1668/naver-blog-automation and jkf87/naver-blog-crosspost.
const ED = `const E = Object.values(SmartEditor._editors)[0]; const D = E.getDocumentData();`;
const WALK = `const paras = []; (D.document.components || []).forEach((c, ci) => { const t = c['@ctype']; const L = t === 'documentTitle' ? c.title : Array.isArray(c.value) ? c.value : null;
  if (L) L.forEach((p, pi) => { if (p && Array.isArray(p.nodes)) paras.push({ ci, pi, t, p }); }); });
  const text = x => x.p.nodes.map(n => n.value || '').join('');`;
module.exports = {
  hosts: ['blog.naver.com'],
  fns: {
    read: `() => { ${ED} ${WALK} return { version: D.document.version, comps: D.document.components.map(c => c['@ctype']), paras: paras.map((x, i) => ({ i, comp: x.ci, type: x.t, text: text(x), nodes: x.p.nodes.length })) }; }`,
    data: `() => { ${ED} return D; }`,
    // 가려진 칸(발행 창 태그 입력 등)을 안쪽 스크롤로 보이게: a.sel
    reveal: `a => { const e = document.querySelector(a.sel); if (!e) return { why: 'not-found' }; e.scrollIntoView({ block: 'center' }); const r = e.getBoundingClientRect(); return { rect: [r.x, r.y, r.width, r.height] }; }`,
    methods: `() => { const E = Object.values(SmartEditor._editors)[0]; const o = []; for (let p = E; p && p !== Object.prototype; p = Object.getPrototypeOf(p)) o.push(...Object.getOwnPropertyNames(p)); return [...new Set(o)].filter(k => /document|undo|redo|history|content|insert|replace|select/i.test(k)).slice(0, 120); }`,
    // edits: [{ old, new, count }] plain words, inside one text run. Every edit must match exactly "count" times (default 1) or nothing is changed.
    replace: `a => { ${ED} ${WALK} const done = [];
      const nodes = paras.filter(x => !a.only || x.t === a.only).flatMap(x => x.p.nodes.filter(n => typeof n.value === 'string'));
      for (const e of a.edits) { if (!e.old) return { why: 'empty' }; let n = 0; nodes.forEach(x => { n += x.value.split(e.old).length - 1; }); const want = e.count === undefined ? 1 : e.count; if (want !== 'all' && n !== want || !n) return { why: 'match-count', old: e.old, found: n, want };
        nodes.forEach(x => { x.value = x.value.split(e.old).join(e.new); }); done.push({ old: e.old, n }); }
      const before = D.document.components.map(c => c['@ctype']).join();
      E.setDocumentData(D);
      const after = Object.values(SmartEditor._editors)[0].getDocumentData();
      return { done, sameParts: after.document.components.map(c => c['@ctype']).join() === before }; }`,
    // the whole post as lines: a text line = one paragraph, "[[n:type]]" = a picture or any other block that stays untouched
    lines: `() => { ${ED} let n = 0; const out = []; D.document.components.forEach(c => { if (c['@ctype'] === 'documentTitle') return; if (c['@ctype'] === 'text') c.value.forEach(p => out.push(p.nodes.map(x => x.value || '').join(''))); else out.push('[[' + (++n) + ':' + c['@ctype'] + ']]'); }); return { title: E.getDocumentTitle(), lines: out }; }`,
    // put the given lines: blocks must be all there in the same order; a paragraph with the same text keeps its own object (style, links), the rest are made from the nearest one
    put: `a => { ${ED} const id = () => 'SE-' + crypto.randomUUID(); const C = D.document.components;
      const title = C.filter(c => c['@ctype'] === 'documentTitle'), body = C.filter(c => c['@ctype'] !== 'documentTitle');
      const blocks = body.filter(c => c['@ctype'] !== 'text'), tag = (c, k) => '[[' + (k + 1) + ':' + c['@ctype'] + ']]';
      const want = blocks.map(tag), isTag = l => l.startsWith('[[') && l.endsWith(']]'), got = a.lines.filter(isTag);
      if (want.join('|') !== got.join('|')) return { why: 'blocks', want, got };
      const oldSeg = [[]], oldComp = [null]; body.forEach(c => { if (c['@ctype'] === 'text') { const k = oldSeg.length - 1; oldSeg[k].push(...c.value); oldComp[k] = oldComp[k] || c; } else { oldSeg.push([]); oldComp.push(null); } });
      const newSeg = [[]]; a.lines.forEach(l => { if (isTag(l)) newSeg.push([]); else newSeg[newSeg.length - 1].push(l); });
      const any = oldSeg.flat()[0], anyC = body.find(c => c['@ctype'] === 'text'); if (!any || !anyC) return { why: 'no-text-template' };
      const tx = p => p.nodes.map(x => x.value || '').join(''); let kept = 0, made = 0; const out = [];
      newSeg.forEach((L, k) => { const pool = oldSeg[k].slice(); let last = pool[0] || any;
        const paras = L.map(t => { const i = pool.findIndex(p => tx(p) === t); if (i >= 0) { kept++; last = pool[i]; return pool.splice(i, 1)[0]; }
          made++; const src = last, p = JSON.parse(JSON.stringify(src)); p.id = id(); const node = JSON.parse(JSON.stringify(src.nodes.find(x => x['@ctype'] === 'textNode') || any.nodes[0])); node.id = id(); node.value = t; delete node.link; p.nodes = [node]; return p; });
        if (paras.length) { const c = oldComp[k] || Object.assign(JSON.parse(JSON.stringify(anyC)), { id: id() }); c.value = paras; out.push(c); }
        if (k < blocks.length) out.push(blocks[k]); });
      if (!out.some(c => c['@ctype'] === 'text')) return { why: 'empty' };
      const ids = blocks.map(c => c.id).join(); D.document.components = title.concat(out); E.setDocumentData(D);
      if (typeof a.title === 'string' && a.title !== E.getDocumentTitle()) E.setDocumentTitle(a.title);
      const n = E.getDocumentData().document.components.filter(c => !['documentTitle', 'text'].includes(c['@ctype'])).map(c => c.id).join();
      return { kept, made, blocks: blocks.length, sameBlocks: n === ids, title: E.getDocumentTitle() }; }`,
    // letter style of ONE paragraph (chosen by how it starts); words = only that part of it. Keys: fontSizeCode, bold, fontColor (null removes)
    style: `a => { ${ED} ${WALK} const hit = paras.filter(x => x.t === 'text' && text(x).startsWith(a.start)); if (hit.length !== 1) return { why: 'para-count', found: hit.length };
      const id = () => 'SE-' + crypto.randomUUID(), p = hit[0].p; let target = p.nodes;
      if (a.words) { const n = p.nodes.filter(x => (x.value || '').includes(a.words)); if (n.length !== 1 || n[0].value.split(a.words).length !== 2) return { why: 'words-count' };
        const [x, y] = n[0].value.split(a.words), mk = v => { const c = JSON.parse(JSON.stringify(n[0])); c.id = id(); c.value = v; return c; }, mid = mk(a.words);
        p.nodes.splice(p.nodes.indexOf(n[0]), 1, ...[x && mk(x), mid, y && mk(y)].filter(Boolean)); target = [mid]; }
      target.forEach(n => { n.style = Object.assign({ '@ctype': 'nodeStyle' }, n.style); for (const k in a.style) { if (!['fontSizeCode', 'bold', 'fontColor'].includes(k)) continue; if (a.style[k] === null) delete n.style[k]; else n.style[k] = a.style[k]; } });
      E.setDocumentData(D); return { text: text(hit[0]).slice(0, 60), styles: target.map(n => n.style) }; }`,
    // empty post: no title, one empty paragraph in the default body style
    clear: `() => { ${ED} const C = D.document.components, id = () => 'SE-' + crypto.randomUUID(); const t = C.find(c => c['@ctype'] === 'text'); if (!t) return { why: 'no-text' };
      const p = JSON.parse(JSON.stringify(t.value[0])), n = p.nodes.find(x => x['@ctype'] === 'textNode'); n.value = ''; n.id = id(); delete n.link; if (n.style) { delete n.style.bold; delete n.style.fontColor; delete n.style.backgroundColor; n.style.fontSizeCode = 'fs19'; } p.id = id(); p.nodes = [n]; t.value = [p];
      D.document.components = C.filter(c => c['@ctype'] === 'documentTitle').concat([t]); E.setDocumentData(D); E.setDocumentTitle(''); return { comps: E.getDocumentData().document.components.map(c => c['@ctype']), title: E.getDocumentTitle() }; }`,
    // turn ONE paragraph (chosen by how it starts) into a quote box (소제목). layout: quotation_line = 인용구2 세로선. style keys like style fn.
    quote: `a => { ${ED} const id = () => 'SE-' + crypto.randomUUID(), C = D.document.components; const tx = p => p.nodes.map(x => x.value || '').join('');
      const hits = []; C.forEach((c, ci) => { if (c['@ctype'] === 'text') c.value.forEach((p, pi) => { if (tx(p).startsWith(a.start)) hits.push([ci, pi]); }); });
      if (hits.length !== 1) return { why: 'para-count', found: hits.length };
      const [ci, pi] = hits[0], c = C[ci], p = JSON.parse(JSON.stringify(c.value[pi])); p.id = id();
      p.nodes = [Object.assign(JSON.parse(JSON.stringify(p.nodes.find(x => x['@ctype'] === 'textNode') || p.nodes[0])), { id: id(), value: tx(p) })];
      const st = Object.assign({ '@ctype': 'nodeStyle' }, p.nodes[0].style); for (const k in (a.style || {})) st[k] = a.style[k]; p.nodes[0].style = st; delete p.nodes[0].link;
      const q = { id: id(), layout: a.layout || 'quotation_line', value: [p], source: null, '@ctype': 'quotation' };
      const before = c.value.slice(0, pi), after = c.value.slice(pi + 1), parts = [];
      if (before.length) parts.push(Object.assign({}, c, { value: before })); parts.push(q);
      if (after.length) parts.push(Object.assign(JSON.parse(JSON.stringify(c)), { id: id(), value: after }));
      C.splice(ci, 1, ...parts); E.setDocumentData(D);
      return { comps: E.getDocumentData().document.components.filter(x => x['@ctype'] === 'quotation').length }; }`,
    restore: `a => { const E = Object.values(SmartEditor._editors)[0]; E.setDocumentData(a.data); return true; }`,
  },
};
