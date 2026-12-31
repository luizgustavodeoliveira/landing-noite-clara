/* Cena da casa: acende uma câmera por trecho de rolagem.
   A rolagem nunca é interceptada: aqui só se observa a posição da página. */
(function () {
  'use strict';

  var raiz = document.documentElement;
  var cena = document.querySelector('.cena');
  var luzes = cena.querySelectorAll('.luz');
  var legendas = cena.querySelectorAll('[data-legenda]');
  var abertura = cena.querySelector('.abertura');
  var final = cena.querySelector('.final');
  var camadas = [
    [cena.querySelector('.ceu'), 0.015],
    [cena.querySelector('.casa'), 0.06],
    [cena.querySelector('.plantas'), 0.3]
  ];
  var FIM = 5;
  var passo = 0;       // trecho atual da rolagem: 0 abertura, 1 a 4 câmeras, 5 casa toda
  var escolhida = 0;   // câmera escolhida no marcador; vale até o próximo trecho
  var observador = null;
  var agendado = false;

  // Links viram botões; sem JavaScript eles levam à legenda correspondente.
  var marcadores = Array.prototype.map.call(cena.querySelectorAll('.marcador'), function (link) {
    var botao = document.createElement('button');
    botao.type = 'button';
    botao.className = link.className;
    botao.dataset.camera = link.dataset.camera;
    botao.setAttribute('aria-describedby', link.getAttribute('aria-describedby'));
    botao.setAttribute('aria-pressed', 'false');
    botao.innerHTML = link.innerHTML;
    botao.addEventListener('click', function () { escolher(Number(botao.dataset.camera)); });
    link.replaceWith(botao);
    return botao;
  });

  function escolher(numero) {
    if (!raiz.classList.contains('anima')) {
      legendas[numero - 1].scrollIntoView({ block: 'nearest' });
      escolhida = numero;
    } else {
      escolhida = escolhida === numero ? 0 : numero;
    }
    desenhar();
  }

  function desenhar() {
    var ativa = escolhida || (passo >= 1 && passo <= 4 ? passo : 0);
    var tudo = passo === FIM;

    luzes.forEach(function (luz) {
      var numero = Number(luz.dataset.luz);        // "todas" vira NaN
      var acesa = tudo || numero === ativa;
      luz.classList.toggle('acesa', acesa);
      luz.classList.toggle('fraca', !acesa && numero <= passo);
    });
    legendas.forEach(function (item) {
      item.classList.toggle('visivel', Number(item.dataset.legenda) === ativa);
    });
    marcadores.forEach(function (botao) {
      botao.setAttribute('aria-pressed', String(Number(botao.dataset.camera) === ativa));
    });
    abertura.classList.toggle('visivel', passo === 0 && !ativa);
    final.classList.toggle('visivel', tudo && !ativa);
  }

  // Aproximação leve em três profundidades, só com transform.
  function aproximar() {
    agendado = false;
    var curso = cena.offsetHeight - window.innerHeight;
    var t = Math.min(1, Math.max(0, window.scrollY / curso));
    camadas.forEach(function (c) { c[0].style.transform = 'scale(' + (1 + c[1] * t).toFixed(4) + ')'; });
  }
  function aoRolar() {
    if (!agendado) { agendado = true; requestAnimationFrame(aproximar); }
  }

  function ligar() {
    raiz.classList.add('anima');
    observador = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (e) {
        if (e.isIntersecting) { passo = Number(e.target.dataset.passo); escolhida = 0; }
      });
      desenhar();
    }, { rootMargin: '-50% 0px -50% 0px' });
    cena.querySelectorAll('[data-passo]').forEach(function (el) { observador.observe(el); });
    window.addEventListener('scroll', aoRolar, { passive: true });
    window.addEventListener('resize', aoRolar);
    desenhar();
    aproximar();
  }

  function desligar() {
    raiz.classList.remove('anima');
    if (observador) { observador.disconnect(); observador = null; }
    window.removeEventListener('scroll', aoRolar);
    window.removeEventListener('resize', aoRolar);
    camadas.forEach(function (c) { c[0].style.transform = ''; });
    escolhida = 0;
    desenhar();
  }

  // Acompanha mudança de preferência ou giro do aparelho com a página aberta.
  var podeAnimar = matchMedia('(prefers-reduced-motion: no-preference) and (min-height: 440px)');
  podeAnimar.addEventListener('change', function () { podeAnimar.matches ? ligar() : desligar(); });
  if (raiz.classList.contains('anima')) ligar();
})();
