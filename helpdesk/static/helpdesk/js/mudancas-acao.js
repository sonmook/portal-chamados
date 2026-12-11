// Melhoria progressiva: o POST já aponta a uma âncora utilizável sem JavaScript.
(() => {
  const destino = document.querySelector('[data-retomar-acao]');
  if (!destino) return;
  const atual = document.activeElement;
  if (atual && atual !== document.body && atual !== document.documentElement && atual !== destino) return;
  destino.focus({ preventScroll: true });
  destino.scrollIntoView({ block: 'start', behavior: 'instant' });
})();
