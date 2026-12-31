# Noite Clara

Landing page de demonstração de uma empresa **fictícia** de câmeras e segurança eletrônica.
A página abre com um sobrado ilustrado à noite: em cerca de 4 segundos, as quatro câmeras acendem
uma a uma e a casa fica toda iluminada. Cada câmera pode ser vista de perto tocando no seu marcador. Depois vêm como funciona, planos, perguntas frequentes e um contato simulado.

HTML, CSS e JavaScript puros, sem dependências nem etapa de build.

## Como abrir

Basta abrir `index.html` no navegador. Para testar como num site de verdade, sirva a pasta:

```bash
python3 -m http.server 8000
```

e acesse `http://localhost:8000`.

## Estrutura

```
index.html              página única
css/estilo.css          todo o visual
js/cena.js              cena da casa: sequência automática das câmeras e marcadores
js/contato.js           validação e confirmação do contato simulado
img/cena/               camadas SVG da ilustração (versões larga e alta)
img/compartilhar.jpg    imagem de compartilhamento (Open Graph, 1200x630)
img/favicon.svg         ícone; favicon.ico e img/apple-touch-icon.png são as versões em bitmap
fontes/                 Archivo (títulos) e Source Sans 3 (texto), com as licenças OFL
ferramentas/            script que redesenha a ilustração
```

## Seções

1. **Cena da casa** (`#inicio`): ao abrir a página, portão, garagem, quintal e porta de entrada acendem
   um de cada vez, e um contador mostra o andamento. Depois, tocar num marcador acende só aquela câmera
   e mostra a legenda (Esc ou um novo toque fecha). "Ver de novo" repete a sequência.
   A cena ocupa uma tela; a rolagem é a normal do navegador.
2. **Como funciona** (`#como-funciona`): visita técnica, instalação e acesso pelo celular.
3. **Planos** (`#planos`): Casa, Comércio e Monitorada, sem preço (o orçamento sai na visita).
   "Quero este" já escolhe o plano no formulário.
4. **Perguntas frequentes** (`#duvidas`): respostas que abrem e fecham, com `<details>`.
5. **Contato simulado** (`#contato`): veja abaixo.

## Contato simulado

O formulário valida nome, telefone (10 ou 11 dígitos, com DDD) e tipo de imóvel, mostra o erro ao lado
de cada campo e leva o foco ao primeiro problema. Ao enviar, aparece uma confirmação no lugar do formulário.

Nada é enviado nem guardado: não há requisição, cookie nem armazenamento local. Sem JavaScript,
o botão fica desativado e um aviso explica o motivo.

## Acessibilidade

- A cena só anima quando o navegador permite movimento (`prefers-reduced-motion`) e a tela tem
  pelo menos 440 px de altura. Caso contrário, ou sem JavaScript, a casa aparece já iluminada e as
  legendas ficam em lista, todas legíveis.
- A sequência automática termina em menos de 5 segundos e para assim que alguém toca num marcador.
  Numa aba aberta em segundo plano, ela espera a pessoa chegar.
- Link "Pular para o conteúdo" no primeiro Tab e foco visível em todos os elementos interativos.
- Contraste de texto de pelo menos 4,5:1. O laranja sobre fundo claro (3,4:1) aparece só em
  números grandes e ícones, onde o mínimo é 3:1.
- Campos com rótulo, erros ligados por `aria-describedby` e marcados com `aria-invalid`.
- Alvos de toque com pelo menos 44 px.

## Desempenho

- Ilustração em SVG; a versão alta só é baixada em telas retrato.
- As duas fontes são `woff2`, pré-carregadas, com `font-display: swap`.
- Scripts com `defer`; a animação usa só `transform` e `opacity`, sem ouvir a rolagem.

## Publicação

O site é estático e pode ir para o GitHub Pages (Settings → Pages → branch `main`, pasta raiz).
Os metadados Open Graph em `index.html` já apontam para
`https://luizgustavodeoliveira.github.io/landing-noite-clara/`. Se publicar em outro endereço,
troque `og:url` e `og:image`, que precisam ser absolutos.

A página tem `<meta name="robots" content="noindex">` por ser uma demonstração.

## Ilustração

Os SVGs de `img/cena/` já estão prontos. Só para redesenhar a casa:

```bash
python3 ferramentas/gerar_cena.py
```

O script imprime as posições das câmeras usadas em `css/estilo.css`.

## Créditos

- Fontes [Archivo](https://github.com/Omnibus-Type/Archivo) e
  [Source Sans 3](https://github.com/adobe-fonts/source-sans), sob a SIL Open Font License
  (textos em `fontes/`).
- Ilustração gerada por `ferramentas/gerar_cena.py`.

## Andamento

- [x] Etapa 1: cena da casa (primeiro com rolagem, depois trocada pela sequência automática)
- [x] Etapa 2: seções "Como funciona", planos, perguntas frequentes e contato simulado
- [x] Etapa 3: acabamento, acessibilidade, desempenho, Open Graph, favicon e README completo
