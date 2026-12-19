// A âncora do POST e os links do resumo também funcionam sem JavaScript.
(() => {
  const resumo = document.querySelector('[data-retomar-planejamento]');
  if (!resumo) return;
  const atual = document.activeElement;
  if (atual && atual !== document.body && atual !== document.documentElement && atual !== resumo) return;
  resumo.focus({ preventScroll: true });
  resumo.scrollIntoView({ block: 'start', behavior: 'instant' });
})();
