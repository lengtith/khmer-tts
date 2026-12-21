// Block geometry from MakeCode's Blockly SVG (the page exposes no Blockly API). Label = this block's own text
// fields (plus shadow children like the `true` placeholder), read top-to-bottom, left-to-right.
(scope) => {
  const root = scope === 'flyout'
    ? [...document.querySelectorAll('.blocklyFlyout')].find(f => f.getBoundingClientRect().width > 0)
    : [...document.querySelectorAll('.blocklyBlockCanvas')].find(c => !c.closest('.blocklyFlyout'));
  if (!root) return [];
  const all = [...root.querySelectorAll('g.blocklyDraggable, g.blocklyShadow, g[data-shapes]')]
    .filter(g => g.getAttribute('data-id'));
  const own = g => [...g.querySelectorAll('text')].filter(t => {
      const b = t.closest('g[data-id]');
      return b === g || (b && b.classList.contains('blocklyShadow') && b.parentElement.closest('g[data-id]') === g);
    });
  return all.map(g => {
    const r = g.getBoundingClientRect();
    const texts = own(g).map(t => { const q = t.getBoundingClientRect();
      return {t: (t.textContent || '').replace(/ /g, ' '), x: q.x, y: q.y, w: q.width, h: q.height}; })
      .filter(o => o.t.trim()).sort((a, b) => (Math.round(a.y / 8) - Math.round(b.y / 8)) || (a.x - b.x));
    const parent = g.parentElement.closest('g[data-id]');
    return {id: g.getAttribute('data-id'), label: texts.map(o => o.t).join(' '), texts,
            shadow: g.classList.contains('blocklyShadow'), parent: parent ? parent.getAttribute('data-id') : null,
            top: !parent, x: r.x, y: r.y, w: r.width, h: r.height};
  });
}
