/* Contato simulado: valida o formulário e mostra uma confirmação.
   Nada sai desta página: não há requisição, cookie nem armazenamento. */
(function () {
  'use strict';

  var form = document.getElementById('formulario');
  var confirmacao = document.getElementById('confirmacao');
  var texto = document.getElementById('confirmacao-texto');
  var deNovo = document.getElementById('de-novo');
  var resumo = document.getElementById('resumo-pedido');
  var protocolo = document.getElementById('protocolo');
  var enviar = form.querySelector('[type="submit"]');

  enviar.disabled = false;

  // "Quero este" nos cartões já deixa o plano escolhido no formulário e, quando o plano indica,
  // o tipo de imóvel também. O Monitorada serve para qualquer imóvel, então não marca nenhum.
  var imovelAutomatico = null;   // opção marcada por um "Quero este", e não pela pessoa
  document.querySelectorAll('[data-plano]').forEach(function (link) {
    link.addEventListener('click', function () {
      form.querySelector('[name="plano"][value="' + link.dataset.plano + '"]').checked = true;
      if (link.dataset.imovel) {
        imovelAutomatico = form.querySelector('[name="imovel"][value="' + link.dataset.imovel + '"]');
        imovelAutomatico.checked = true;
        if (alvos.imovel.hasAttribute('aria-invalid')) checar('imovel');
      } else if (imovelAutomatico && imovelAutomatico.checked) {
        imovelAutomatico.checked = false;
        imovelAutomatico = null;
      }
    });
  });
  form.addEventListener('change', function (e) {
    if (e.target.name === 'imovel') imovelAutomatico = null;   // a pessoa escolheu: fica como está
  });

  function digitos(valor) { return valor.replace(/\D/g, ''); }

  var regras = {
    nome: function (campo) {
      if (!campo.value.trim()) return 'Diga como podemos te chamar.';
      if (campo.value.trim().length < 2) return 'O nome precisa de pelo menos 2 letras.';
      return '';
    },
    telefone: function (campo) {
      var n = digitos(campo.value);
      if (!n) return 'Deixe um telefone para a gente ligar.';
      if (n.length < 10 || n.length > 11) return 'Use o DDD e o número, como (11) 91234-5678.';
      return '';
    },
    imovel: function () {
      return form.querySelector('[name="imovel"]:checked') ? '' : 'Escolha o tipo de imóvel.';
    }
  };

  // Cada regra aponta para o elemento que recebe aria-invalid e para a mensagem de erro.
  var alvos = {
    nome: document.getElementById('nome'),
    telefone: document.getElementById('telefone'),
    imovel: document.getElementById('grupo-imovel')
  };

  function checar(nome) {
    var mensagem = regras[nome](alvos[nome]);
    var alvo = alvos[nome];
    document.getElementById('erro-' + nome).textContent = mensagem;
    if (mensagem) alvo.setAttribute('aria-invalid', 'true');
    else alvo.removeAttribute('aria-invalid');
    return !mensagem;
  }

  // Depois do primeiro erro, a mensagem some assim que o campo fica certo.
  Object.keys(alvos).forEach(function (nome) {
    alvos[nome].addEventListener(nome === 'imovel' ? 'change' : 'input', function () {
      if (alvos[nome].hasAttribute('aria-invalid')) checar(nome);
    });
    if (nome !== 'imovel') alvos[nome].addEventListener('blur', function () {
      if (alvos[nome].value) checar(nome);
    });
  });

  // Formata o telefone ao sair do campo, sem brigar com quem está digitando.
  alvos.telefone.addEventListener('blur', function () {
    var n = digitos(alvos.telefone.value);
    if (n.length === 11) alvos.telefone.value = '(' + n.slice(0, 2) + ') ' + n.slice(2, 7) + '-' + n.slice(7);
    else if (n.length === 10) alvos.telefone.value = '(' + n.slice(0, 2) + ') ' + n.slice(2, 6) + '-' + n.slice(6);
  });

  form.addEventListener('submit', function (evento) {
    evento.preventDefault();
    var invalidos = Object.keys(alvos).filter(function (nome) { return !checar(nome); });
    if (invalidos.length) {
      var primeiro = alvos[invalidos[0]];
      (primeiro.tagName === 'FIELDSET' ? primeiro.querySelector('input') : primeiro).focus();
      return;
    }

    var dados = new FormData(form);
    var primeiroNome = dados.get('nome').trim().split(/\s+/)[0];
    texto.textContent = 'Obrigado, ' + primeiroNome + '. Numa empresa de verdade, alguém ligaria '
      + 'no período da ' + dados.get('horario').toLowerCase() + ' para marcar a visita.';

    // Resumo do pedido, montado com textContent: nada do que foi digitado vira HTML.
    var plano = form.querySelector('[name="plano"]:checked').closest('label').textContent.trim();
    var linhas = [
      ['Nome', dados.get('nome').trim()],
      ['Telefone', dados.get('telefone')],
      ['Local', dados.get('bairro').trim()],
      ['Imóvel', dados.get('imovel')],
      ['Plano', plano],
      ['Horário', dados.get('horario')]
    ];
    resumo.replaceChildren();
    linhas.forEach(function (linha) {
      if (!linha[1]) return;
      var dt = document.createElement('dt'); dt.textContent = linha[0];
      var dd = document.createElement('dd'); dd.textContent = linha[1];
      resumo.append(dt, dd);
    });
    protocolo.textContent = String(Math.floor(1000 + Math.random() * 9000));

    form.hidden = true;
    confirmacao.hidden = false;
    confirmacao.focus();
  });

  deNovo.addEventListener('click', function () {
    form.reset();
    Object.keys(alvos).forEach(function (nome) {
      alvos[nome].removeAttribute('aria-invalid');
      document.getElementById('erro-' + nome).textContent = '';
    });
    confirmacao.hidden = true;
    form.hidden = false;
    alvos.nome.focus();
  });
})();
