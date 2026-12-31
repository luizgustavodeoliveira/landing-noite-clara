# Noite Clara

Landing page de demonstração de uma empresa **fictícia** de câmeras e segurança eletrônica.
HTML, CSS e JavaScript puros, sem build: basta abrir `index.html`.

## Andamento

- [x] Etapa 1: cena da casa com rolagem
- [x] Etapa 2: seções "Como funciona", planos, perguntas frequentes e contato simulado
- [ ] Etapa 3: acabamento, acessibilidade, desempenho, Open Graph, favicon e README completo (**próximo passo**)

## Contato simulado

O formulário de `#contato` valida os campos e mostra uma confirmação, tudo em `js/contato.js`.
Nada é enviado nem guardado: não há requisição, cookie nem armazenamento local.

## Ilustração

Os SVGs de `img/cena/` já estão prontos. Só para redesenhar a casa: `python3 ferramentas/gerar_cena.py`
(o script imprime as posições das câmeras usadas em `css/estilo.css`).
