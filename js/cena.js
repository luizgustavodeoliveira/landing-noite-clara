/* Cena da casa: ao abrir a página, as quatro câmeras acendem uma a uma e a casa fica toda iluminada.
   A sequência termina em menos de 5 segundos e para assim que alguém toca num marcador.
   Depois disso, cada marcador acende a sua câmera e mostra a legenda. A rolagem é sempre a normal. */
(function () {
  'use strict';

  var raiz = document.documentElement;
  var cena = document.querySelector('.cena');
  var luzes = cena.querySelectorAll('.luz');
  var legendas = cena.querySelectorAll('[data-legenda]');
  var acao = cena.querySelector('.acao');
  var statusTexto = document.getElementById('status-texto');
  var repetir = cena.querySelector('.repetir');

  var FIM = 5;           // 1 a 4: uma câmera ligando de cada vez; 5: casa toda acesa
  var INICIO = 500;      // ms até a primeira câmera
  var INTERVALO = 900;   // ms entre uma etapa e a próxima (a casa toda acende aos 4,1 s)
  var etapa = FIM;       // sem animação, a casa já começa acesa
  var escolhida = 0;     // câmera escolhida num marcador
  var relogio = null;
  var devolverFoco = false;   // "Ver de novo" some durante a sequência; o foco volta para ele no fim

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

  function animando() { return raiz.classList.contains('anima'); }

  function escolher(numero) {
    parar();
    etapa = FIM;
    if (!animando()) {
      legendas[numero - 1].scrollIntoView({ block: 'nearest' });
      escolhida = numero;
    } else {
      escolhida = escolhida === numero ? 0 : numero;
    }
    desenhar();
  }

  function desenhar() {
    var tudo = etapa === FIM;
    var ligando = tudo ? 0 : etapa;   // câmera que está acendendo na sequência
    var ativa = escolhida || ligando;

    luzes.forEach(function (luz) {
      var numero = Number(luz.dataset.luz);        // "todas" vira NaN
      var geral = isNaN(numero);
      var acesa = geral ? tudo && !escolhida : numero === ativa;
      var fraca = !acesa && (geral ? tudo : numero <= etapa);
      luz.classList.toggle('acesa', acesa);
      luz.classList.toggle('fraca', fraca);
    });
    legendas.forEach(function (item) {
      item.classList.toggle('visivel', Number(item.dataset.legenda) === escolhida);
    });
    marcadores.forEach(function (botao) {
      var numero = Number(botao.dataset.camera);
      botao.setAttribute('aria-pressed', String(numero === escolhida));
      botao.classList.toggle('ligando', numero === ligando);
    });

    cena.classList.toggle('pronta', tudo);
    statusTexto.textContent = tudo
      ? '4 câmeras ao vivo · toque nos pontos'
      : 'Ligando câmeras · ' + etapa + ' de 4';
    repetir.hidden = !tudo;
    if (animando()) medir();
  }

  function avancar() {
    etapa += 1;
    desenhar();
    relogio = etapa < FIM ? setTimeout(avancar, INTERVALO) : null;
    if (etapa === FIM && devolverFoco) { devolverFoco = false; repetir.focus(); }
  }

  function parar() {
    clearTimeout(relogio);
    relogio = null;
    devolverFoco = false;
  }

  function tocar() {
    var foco = devolverFoco;
    parar();
    devolverFoco = foco;
    etapa = 0;
    escolhida = 0;
    desenhar();
    relogio = setTimeout(avancar, INICIO);
  }

  // No celular a legenda fica logo acima do botão; a altura dele varia com a fonte.
  function medir() { cena.style.setProperty('--acao', acao.offsetHeight + 'px'); }

  function ligar() {
    raiz.classList.add('anima');
    medir();
    // Aba aberta em segundo plano: a sequência espera a pessoa chegar.
    if (document.hidden) {
      etapa = 0;
      desenhar();
      document.addEventListener('visibilitychange', function esperar() {
        if (document.hidden) return;
        document.removeEventListener('visibilitychange', esperar);
        if (animando()) tocar();
      });
    } else {
      tocar();
    }
  }

  function desligar() {
    raiz.classList.remove('anima');
    parar();
    etapa = FIM;
    escolhida = 0;
    desenhar();
  }

  repetir.addEventListener('click', function () { devolverFoco = true; tocar(); });
  window.addEventListener('resize', medir);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && escolhida) { escolhida = 0; desenhar(); }
  });

  // Acompanha mudança de preferência ou giro do aparelho com a página aberta.
  var podeAnimar = matchMedia('(prefers-reduced-motion: no-preference) and (min-height: 440px)');
  podeAnimar.addEventListener('change', function () { podeAnimar.matches ? ligar() : desligar(); });
  if (animando()) ligar(); else desenhar();
})();
