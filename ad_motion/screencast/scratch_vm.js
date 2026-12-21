// Find Scratch's VM through React's component tree (read-only: used to verify the program, never to build it).
() => {
  if (window.__scVM) return true;
  const roots = [...document.querySelectorAll('div')].slice(0, 400);
  for (const el of roots) {
    const k = Object.keys(el).find(k => k.startsWith('__reactFiber') || k.startsWith('__reactInternalInstance'));
    if (!k) continue;
    let f = el[k], n = 0;
    while (f && n++ < 200) {
      const p = f.memoizedProps;
      if (p && p.vm && p.vm.runtime) { window.__scVM = p.vm; return true; }
      f = f.return;
    }
  }
  return false;
}
