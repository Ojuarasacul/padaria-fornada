// Pequenas interações do site. Nada de framework: só o necessário.
(function () {
  // menu no celular
  const nav = document.getElementById('nav');
  const toggle = document.getElementById('nav-toggle');
  if (toggle) {
    toggle.addEventListener('click', () => {
      const aberto = nav.classList.toggle('aberto');
      toggle.setAttribute('aria-expanded', aberto);
    });
  }

  // seções aparecem suavemente ao rolar (efeito inspirado nas páginas de produto da Apple)
  const els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entradas) => {
      entradas.forEach((e) => {
        if (e.isIntersecting) { e.target.classList.add('visivel'); io.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    els.forEach((el) => io.observe(el));
  } else {
    els.forEach((el) => el.classList.add('visivel'));
  }

  // botões + e − da quantidade
  document.querySelectorAll('.stepper').forEach((s) => {
    const input = s.querySelector('input');
    s.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      const v = (parseInt(input.value, 10) || 1) + Number(b.dataset.passo);
      input.value = Math.min(50, Math.max(1, v));
    }));
  });

  // trocar quantidade na sacola já salva
  document.querySelectorAll('select[data-autosubmit]').forEach((sel) => {
    sel.addEventListener('change', () => sel.form.submit());
  });

  // checkout: só mostra o endereço quando o cliente escolhe entrega
  const tipos = document.querySelectorAll('input[name="tipo"]');
  const campoEndereco = document.getElementById('campo-endereco');
  const linhaTaxa = document.getElementById('linha-taxa');
  const total = document.getElementById('total-checkout');
  function atualizarTipo() {
    const marcado = document.querySelector('input[name="tipo"]:checked');
    const entrega = marcado && marcado.value === 'entrega';
    if (campoEndereco) campoEndereco.hidden = !entrega;
    if (linhaTaxa) linhaTaxa.hidden = !entrega;
    if (total) total.textContent = entrega ? total.dataset.comTaxa : total.dataset.semTaxa;
  }
  tipos.forEach((t) => t.addEventListener('change', atualizarTipo));
  atualizarTipo();
})();
