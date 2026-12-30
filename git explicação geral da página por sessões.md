# Explicação geral da página por seções

O inventário técnico de pastas, arquivos, elementos e linhas atuais está em `mapa.md`.

## Blog com API Python e PostgreSQL — 09/12/2026

- `/blog` deixou de ser uma lista de resumos e abre a última notícia publicada no formato completo compartilhado com a matéria e o gestor. O leitor vê capa, imagem, texto e miniaturas anteriores sem edições. Atualização é automática conforme a data de publicação; rascunhos continuam privados e os permalinks /blog/slug são preservados.

- Publicação e gestor agora usam ArticleView.astro, com a mesma capa, imagem, textos, tags, galeria e matéria. A publicação não contém ferramentas de edição. As miniaturas deixaram de ser uploads independentes: vêm de notícias anteriores publicadas, usando a imagem principal e título de cada uma, com links para suas matérias. API ganhou /api/blog/anteriores; campo legado cards não é usado pela interface. Comparação de layout em 360/1440px confirmou medidas iguais na capa e ausência de editores na publicação. Novas fixtures de teste foram removidas, preservando o conteúdo real.

- Acesso de teste local simplificado a pedido do usuário. O campo aceita identificador de login, mantendo autocomplete=username. Credenciais alteradas apenas no banco local, senha continua em hash Argon2 e sessões anteriores foram encerradas; regras da CLI para usuários de produção não foram reduzidas.

- Seletor de cartões do Meu Blog ajustado à referência: faixa clara maior, cartões arredondados, títulos em cápsulas translúcidas e setas sobrepostas nas laterais. Rolagem por cartão com estados de limite, swipe no celular e cleanup do ResizeObserver; uploads e edição preservados.

- Corrigido o localhost após identificar duas instâncias de web-dev: a antiga na porta 4321 ainda respondia 404 para /blog, enquanto a atual estava em 4322. Ambas foram encerradas e uma única instância atual reiniciada em 4321. astro.config.mjs fixa a porta 4321 e strictPort para evitar troca silenciosa de porta. /blog, /meublog e /api/health validados nesse endereço.

- A pedido do usuário, criado um acesso simples apenas no PostgreSQL local para testes do painel. Senha armazenada como hash Argon2 e não versionada; nenhuma credencial de produção foi criada.

Implementado sem Docker dentro de src/blogglobal/api, com schema em database/001-inicial.sql. API FastAPI + PostgreSQL real, login Argon2/sessão HttpOnly, controle de origem, limitação de tentativas e consultas parametrizadas. Editor integrado a rascunhos, publicação, edição com versão e exclusão; imagens até 5 MB guardadas no PostgreSQL nesta etapa mínima. Blog público usa renderização sob demanda via adaptador Vercel e retorna apenas publicações.

A API local está em 127.0.0.1:8765; o frontend usa proxy /api e mantém /blog, /blog/[slug] e /meublog. Banco local privado separado do cluster do sistema. Comandos: npm run blog:migrate, npm run blog:admin, npm run blog:api e npm run dev. Criar o gestor permanente pelo terminal; não há senha padrão. API e banco testados com usuário temporário removido após o teste. Fluxo completo e responsividade 360/1440px validados; build e auditoria npm passaram. Instruções e arquitetura detalhadas em mapa.md.

Não foi realizado deploy nem contratado banco externo. Para produção, faltam configurar PostgreSQL remoto, variáveis de ambiente e validar o deploy Python/Vercel. Os registros abaixo descrevem a evolução histórica anterior à implementação da API.

## Histórico — organização por ordem do scroll — 09/12/2026

- As pastas blog/ e meublog/ foram reunidas dentro de src/blogglobal/, mantendo a separação entre página pública e editor. Dados compartilhados em blogglobal/lib/blog.ts; routes.mjs registra as mesmas URLs /blog, /blog/[slug] e /meublog no Astro. Não há mudança visual ou funcional no editor nem novas dependências. API/PostgreSQL seguem planejados.

- Editor da matéria em `/meublog`: botão + entre os blocos para inserir novos textos escolhendo formato/tamanho. Cada bloco tem seletor de tamanho com os presets responsivos já usados na página, pré-selecionados conforme o tipo original. Menus acessíveis por teclado, Escape e clique externo; foco no texto recém-inserido. Validado em 360/1440px, sem overflow ou erros JS. Não há API nem gravação persistente.

- `/meublog` recebeu uma matéria demonstrativa abaixo da capa para testar a leitura: fundo branco, coluna central de até 68ch, textos editáveis, subtítulos e citação. Scroll livre, sem pin/sticky, com âncoras para descer à matéria e retornar à capa. Exemplo somente local; sem API ou publicação no blog.

- Ajuste em `/meublog`: imagens principal e dos cartões sem filtro preto e branco, preservando as cores originais. Removidos os balões “Para inspirar” e “Para transformar” e seus estilos; seletores de imagem e edição dos demais textos preservados.

- Blog organizado em quatro arquivos: listagem (`blogglobal/blog/index.astro`), artigo (`blogglobal/blog/[slug].astro`), painel (`blogglobal/meublog/index.astro`) e consultas/tipos (`blogglobal/lib/blog.ts`). Não pertence às seções da landing. A fonte atual é vazia, e o blog só lista artigos publicados. O site continua estático, gerando páginas de artigos no build.
- `/meublog` agora é um protótipo visual editável em preto e branco, seguindo a referência: textos editáveis no lugar sem perder formatação, galeria com quatro cartões e imagem principal com seleção/remoção local. O desktop usa duas colunas e o celular empilha os elementos. Não há API nem publicação. Imagens usam URLs temporárias, validação de tipo/tamanho e decodificação; nenhuma é enviada ao servidor. Textos e imagens desaparecem ao recarregar. Login e persistência ficam para a próxima etapa.
- Verificado no navegador em 360/1440 px: edição de título, prévia de imagem principal/cartão, remoção e erro de arquivo inválido; sem overflow da página nem erros de JavaScript. Build concluído com o aviso preexistente em content.config.ts.

- A ação da seção 04 (`04-Manifesto.astro`) agora navega para `/blog`. A página `src/blogglobal/blog/index.astro` contém a abertura do blog da marca com fundo branco, fontes existentes e retorno à landing. Artigos aguardam cadastro. Alteração local na pasta web-dev/branch reestruturacao.

Arquivos ativos renomeados com prefixos 01–11 e nomes correspondentes ao conteúdo, conforme a tabela de `mapa.md`. Imports, nomes dos componentes e comentários de `index.astro` seguem essa ordem. FAQ e rodapé continuam separados, juntos em uma tela; assinatura permanece em outra. Nenhum estilo, conteúdo ou comportamento das seções foi alterado. O arquivo vazio TeacherRoutine.astro permanece sem número por não ser renderizado. Trabalho feito somente em web-dev/reestruturacao.

## 1. Hero

- Implementado em `src/sections/home/01-Hero.astro` e renderizado por `src/pages/index.astro`.
- Apresenta o título “Sua próxima aula ganha forma.”, a descrição, os links “Criar meu plano” e “Ver um exemplo” e a chamada “Experimente antes de criar seu plano”.
- Segue o print com fundo roxo quadriculado, título serifado, botão principal verde e botão secundário translúcido. A navegação fica para outra tarefa.
- Mantém os estilos específicos no próprio Hero e usa a mesma estrutura HTML em todas as larguras. No celular, os botões ocupam a largura disponível. A seção recorta eventuais decorações dentro dos seus limites.
- O Hero ocupa no mínimo a altura visível da tela e centraliza o bloco de conteúdo nos dois eixos. O espaçamento mínimo acima e abaixo é de 96 px no desktop e 64 px no celular; em telas baixas, a seção cresce para acomodar o conteúdo sem cortes.
- Centralização conferida no Chromium em 360 × 900, 1440 × 900 e 360 × 568: bloco no centro horizontal, espaços superior e inferior iguais e nenhuma rolagem lateral.
- O fundo roxo agora preenche toda a página, inclusive abaixo do Hero, sem as margens brancas padrão. `src/styles/global.css`, importado pela página inicial, define o fundo global e a textura quadriculada com células de 24 px e linhas claras sutis, seguindo a referência enviada. O Hero fica transparente para manter a continuidade da textura. Não há bloqueio de rolagem horizontal no body.
- Fundo verificado no Chromium em 360 × 900 e 1440 × 900: margem de 0 px, altura mínima de 900 px, textura de 24 px e nenhuma rolagem horizontal nas duas larguras.
- `src/styles/tokens.css` está vazio; por isso, os valores visuais são locais. A integração com os tokens depende da sua definição futura.
- Pendências: README ausente e imagens decorativas laterais indisponíveis em `src/assets`.
- Os links apontam para `#criar-plano` e `#demonstracao`, cujos destinos ainda precisam ser implementados nas tarefas correspondentes.
- Verificação: página respondendo HTTP 200 e conferida no Chromium em 360 px e 1440 px, sem rolagem horizontal (largura do documento igual à largura da viewport em ambos os casos).

## Execução local

- Astro 7.4.1 instalado após a autorização para colocar o projeto para rodar. `package.json` define os comandos `dev`, `build` e `preview`; `package-lock.json` registra as versões instaladas.
- `astro.config.mjs` usa a configuração padrão. `.gitignore` exclui dependências e artefatos gerados; `.nvmrc` seleciona o Node 22.22.3 já disponível na máquina.
- `src/pages/index.astro` inclui o documento em português, título e viewport para a visualização correta no celular, mantendo a composição com o Hero.
- Servidor local iniciado em `http://127.0.0.1:4321/`. Para iniciar novamente: entrar em `mentormind-web`, executar `nvm use` e `npm run dev`.
- A instalação foi concluída sem vulnerabilidades reportadas pelo npm. A verificação desta entrega cobre a página inicial em desenvolvimento; o build de produção e as páginas vazias do blog não foram validados.

## Personagens do Hero

- As três imagens fornecidas foram adicionadas como assets em `public/characters/`: leitor (`1.png`), personagem com caderno (`2.png`) e ciclista (`3.png`). Os arquivos foram copiados sem alteração.
- O Hero mantém o conteúdo e os estilos existentes; foram acrescentados somente os três elementos de imagem e regras de posicionamento. O leitor fica no alto à esquerda, a personagem com caderno à direita e a ciclista na base esquerda, como na referência. O cabeçalho da referência não foi implementado.
- As imagens são decorativas, sem texto alternativo para leitura em voz alta e sem capturar cliques. A seção recorta os trechos que ultrapassam seus limites.
- Conferido no Chromium em 360 px e 1440 px: os três PNGs carregam e a largura do documento corresponde à largura da tela, sem rolagem lateral.

## Seção 02

- `src/pages/index.astro` renderiza `02-Demonstracao.astro` após o Hero, com o marcador `<!-- Seção 02 -->`.
- Por enquanto, a seção é uma área vazia inteiramente branca, com no mínimo a altura da tela. Ela permite rolar após o Hero e serve como destino do link “Ver um exemplo” por meio de `#demonstracao`.
- Verificação no Chromium em 360 px e 1440 px: a Seção 02 começa após o Hero, tem fundo branco, mede 900 px numa janela de 900 px de altura e a página pode rolar até 1800 px, sem rolagem horizontal.
- A imagem `4.png` foi copiada sem alteração para `public/section-02-preview.png`. Ela é renderizada em `02-Demonstracao.astro`, centralizada horizontalmente e com o meio alinhado à fronteira entre o Hero e a Seção 02, conforme a referência. Em telas pequenas, sua largura é de 86% da viewport.
- O painel da imagem recebe fundo branco, cantos arredondados e uma sombra discreta para evitar que o PNG levemente translúcido revele os personagens do Hero através dele. A checagem no Chromium em 360 px e 1440 px confirmou carregamento, alinhamento à divisão das seções e ausência de rolagem lateral; no desktop, o centro visual considera os 15 px ocupados pela barra de rolagem.
- A imagem `5.png` foi copiada sem alteração para `public/section-02-coffee.png`. Abaixo do painel de prévia, a Seção 02 apresenta a xícara à esquerda e, à direita, o lettering “A rotina é real / Só tem quadro e papel? Dá para começar por aí.”, o texto de apoio e o CTA. O conjunto ocupa a largura central da área branca indicada na referência e empilha no celular. Os estilos foram acrescentados em `02-Demonstracao.astro`, preservando o código existente.
- O CTA “Experimentar com uma aula” aponta para `#criar-plano`, cuja funcionalidade pertence à futura demonstração interativa.
- Verificação no Chromium em 360 px e 1440 px: a xícara carrega, o lettering e o CTA permanecem dentro da Seção 02, o arranjo fica lado a lado no desktop e empilhado no celular, sem rolagem horizontal.

## Seção 03

- `src/pages/index.astro` renderiza `03-ComoFunciona.astro` após a Seção 02, com o marcador `<!-- Seção 03 -->`.
- A nova seção é uma área vazia inteiramente branca, com altura mínima de uma tela, pronta para receber o conteúdo seguinte. A página agora permite rolar além da Seção 02.
- Verificação no Chromium em 360 px e 1440 px: a Seção 03 começa logo após a Seção 02, tem 900 px de altura numa janela de 900 px, fundo branco e nenhuma rolagem horizontal.
- A Seção 03 contém um painel azul centralizado na área branca, com proporção e largura próximas à referência. O raio das bordas é de 18 px, igual ao painel de prévia da Seção 02. A forma é feita em CSS e não exige imagem ou dependência nova.
- Conferido no Chromium em 360 px e 1440 px: o painel fica centralizado nos dois eixos, mantém o raio de 18 px e não cria rolagem lateral.
- A imagem `6.png` foi copiada sem alteração para `public/section-03-card.png` e adicionada no centro do painel azul. O tamanho é proporcional ao painel e a imagem é decorativa.
- Conferido no Chromium em 360 px e 1440 px: a imagem carrega, permanece centralizada dentro do painel e não cria rolagem lateral.
- A imagem 6 agora aparece três vezes dentro do painel azul, em três colunas com espaçamento responsivo, reutilizando o mesmo arquivo PNG.
- Conferido no Chromium em 360 px e 1440 px: as três instâncias carregam e permanecem inteiras dentro do painel, sem rolagem lateral.
- O gradiente azul original foi restaurado no painel após a comparação com o roxo do Hero.
- A frase “Da sua primeira ideia ao plano de aula, com espaço para ensinar do seu jeito.” foi colocada no canto superior esquerdo do painel em Arial, em branco. As três imagens foram deslocadas para abrir espaço. Até 600 px, o painel fica um pouco mais alto para preservar a leitura.
- Verificação no Chromium em 360 px e 1440 px: a frase não encobre as imagens e não há rolagem lateral.
- A frase passou a usar o mesmo Arial, peso normal, tamanho responsivo e entrelinha da descrição do Hero. A largura foi ajustada para três linhas em 360 px e 1440 px; as imagens continuam separadas do texto, sem rolagem lateral.
- O padding interno do painel e o recuo da frase agora usam o mesmo valor responsivo (`--panel-inset`), de 16 px no celular e cerca de 50 px em 1440 px. Verificado em 360 px e 1440 px: a frase segue em três linhas, sem tocar nas imagens ou criar rolagem lateral.
- As três formas internas exibem a imagem original branca `section-03-card.png`. Cada aba mostra “DESENVOLVIMENTO DE NEGÓCIOS” em Courier New verde claro `#e3ee88`, sem sombra. No celular, as formas ficam empilhadas.
- Conferido no Chromium em 360 px e 1440 px: as três imagens carregam e permanecem dentro do painel azul, sem rolagem lateral.
- Na branch `reestruturacao`, a Seção 03 anterior foi substituída por uma experiência em largura e altura total. Uma timeline GSAP/ScrollTrigger fixa a cena e vincula a abertura, três artigos e as camadas verde/roxo, roxo/laranja e azul à posição do scroll. Os trechos de leitura e transição estão concentrados em `TIMING` dentro de `03-ComoFunciona.astro`; a coluna numérica e o alcance do laranja são controlados por CSS local. Em movimento reduzido, a seção mostra os três artigos em fluxo normal sem pin. A frase de abertura e o asset branco `section-03-card.png` foram preservados. `package.json` e `package-lock.json` receberam GSAP 3.15.1. A página `index.astro` continua apenas compondo as seções.
- Conferido no Chromium em 1440 × 900, 360 × 900 e 360 × 640 px: as etapas e os fundos avançam e retrocedem com o scroll, o laranja ocupa uma área ampla à direita e embaixo, o azul preenche o final e não há rolagem lateral. Redimensionar durante a etapa laranja mantém a etapa visível e recalcula a largura. Com movimento reduzido, não há pin e os três artigos seguem em fluxo normal.

## Seção 04

- `src/pages/index.astro` renderiza `04-Manifesto.astro` após a Seção 03, com o marcador `<!-- Seção 04 -->`.
- A Seção 04 tem no mínimo a altura da tela. O fundo agora é cinza escuro sólido `#292929`, com a mesma grade branca discreta de 24 px usada no Hero. A imagem 7 não é usada como fundo e permanece no projeto apenas como arquivo sem referência.
- Conferido no Chromium em 360 px e 1440 px após a troca para cinza: a grade cobre os 900 px de altura da seção e não há rolagem lateral.
- A Seção 04 agora usa fundo preto sólido e apenas o lettering da referência: título “O futuro da educação continua humano.” em Georgia; “Valorizamos quem ensina.”, os textos de apoio e a chamada sublinhada em Arial; “CONTINUE ESSA CONVERSA” em Courier New. A imagem central da referência não foi adicionada. A chamada do blog é texto visual, sem link nesta etapa.
- Conferido no Chromium em 360 px e 1440 px: título e blocos permanecem dentro da seção, que tem 900 px de altura numa janela de 900 px, sem rolagem horizontal.
- O padding superior da Seção 04 foi reduzido para aproximar o título do topo. O subtítulo, os textos de apoio, o rótulo em Courier New e a chamada sublinhada ficaram menores. Conferido no Chromium em 360 px e 1440 px, sem rolagem lateral.
- O título principal da Seção 04 foi reduzido levemente, de `clamp(48px, 7.5vw, 128px)` para `clamp(46px, 7.1vw, 120px)`. Os demais textos mantêm o tamanho anterior. Conferido no Chromium em 360 px e 1440 px, sem rolagem lateral.
- O fundo da Seção 04 passou para `#F3EBDD` e todo o texto para preto. A tipografia, o posicionamento e os tamanhos permanecem como estavam. Conferido no Chromium em 360 px e 1440 px, sem rolagem lateral.
- O fundo da Seção 04 passou para cinza claro sólido `#F1F1F1`, aproximado do tom da amostra enviada. Os textos continuam pretos e o layout foi preservado. Conferido no Chromium em 360 px e 1440 px, sem rolagem lateral.
- O fundo da Seção 04 foi alterado para branco sólido `#fff`; o texto permanece preto. Conferido no Chromium em 360 px e 1440 px, sem rolagem lateral.
- A imagem original `8.png` foi copiada para `public/section-04-monitor.png` e inserida no centro da Seção 04. A área transparente lateral é enquadrada pelo componente, sem editar o arquivo. No desktop, a base do monitor fica alinhada à base dos blocos de texto inferiores; no celular, imagem e textos ficam empilhados. Conferido no Chromium em 360 px e 1440 px: a imagem carrega, a seção cresce quando necessário e não há rolagem lateral.
- No título da Seção 04, apenas a palavra “humano” passou a usar o verde claro `#e3ee88` do Hero; o ponto final e o restante do texto continuam pretos. Conferido no Chromium em 360 px e 1440 px, sem rolagem lateral.
- A palavra “humano” passou do verde para o laranja `#cb5230`, amostrado do tênis da imagem 8. O ponto final e o restante do título continuam pretos. Conferido no Chromium em 360 px e 1440 px, sem rolagem lateral.
- O fundo da Seção 04 voltou ao preto sólido `#000`. Título, textos inferiores e chamada ficaram brancos; somente “humano” mantém o laranja `#cb5230`. A imagem do monitor e o layout foram preservados.
- Conferido no Chromium em 360 px e 1440 px: fundo preto, textos brancos, “humano” laranja, monitor carregado e nenhuma rolagem lateral.
- Na branch `reestruturacao`, a Seção 04 foi reorganizada conforme a nova referência: rótulo “QUEM ENSINA IMPORTA”, título em três linhas, descrição, frase em negrito e chamada do blog na coluna esquerda; monitor ampliado à direita. O ponto final de “humano.” acompanha o laranja. No celular, a mesma estrutura empilha o monitor após o texto. Conferido no Chromium em 360 px e 1440 px: imagem carregada, texto legível e ausência de rolagem lateral.
- A Seção 04 ganhou uma pausa curta ao chegar ao topo: ScrollTrigger fixa a seção por 45% de uma tela no desktop e 20% no celular, com ajuste em `HOLD_SCREENS`. A fixação não é aplicada em movimento reduzido. Conferido no Chromium em 360 px e 1440 px: entrada, permanência, saída e retorno funcionam sem prender a rolagem ou criar rolagem lateral; a Seção 05 permanece acessível.

## Seção 05

- `src/pages/index.astro` renderiza `05-EditorDemonstrativo.astro` após a Seção 04, com o marcador `<!-- Seção 05 -->`.
- A Seção 05 é uma área inteiramente branca, com altura mínima de uma tela, permitindo rolar além da Seção 04. Ainda não contém outros elementos visíveis.
- Conferido no Chromium em 360 px e 1440 px: a Seção 05 começa imediatamente após a Seção 04, tem 900 px de altura numa janela de 900 px, fundo branco e nenhuma rolagem horizontal.
- O topo da Seção 05 recebeu o lettering “SUA AULA, SUAS ESCOLHAS / A aula ganha forma com você.” e a descrição “Revise, adapte e acrescente suas ideias. O plano acompanha o seu jeito de ensinar.”, usando Courier New, Georgia e Arial. O conjunto fica centralizado e se adapta à largura da tela.
- A imagem 4 foi reutilizada do arquivo existente `public/section-02-preview.png`, centralizada abaixo do lettering. Logo abaixo aparece “Criar meu plano” em roxo, como texto visual nesta etapa. Conferido no Chromium em 360 px e 1440 px: a imagem carrega, o texto permanece visível e não há rolagem lateral.
- A imagem 4 foi removida da Seção 05 e substituída por um layout demonstrativo em HTML e CSS, marcado no código com `<!-- layout demonstrativo -->`. A composição segue a referência com cinco abas escuras, área central cinza, moldura em gradiente e faixa escura inferior; os textos das abas e da faixa foram adaptados ao planejamento de aula. “Criar meu plano” permanece em roxo abaixo. Conferido no Chromium em 360 px e 1440 px, sem rolagem lateral.
- A barra escura agora alcança as bordas internas da moldura. As cinco abas (Objetivo, Tempo, Recursos, Turma e Plano) paginam o conteúdo demonstrativo com JavaScript, atualizando título, descrição, contador, faixa inferior e estado selecionado. As teclas de seta, Home e End também navegam pelas abas. Conferido no Chromium em 360 px e 1440 px: todas as páginas abrem, o teclado funciona e não há rolagem lateral.

## Seção 06

- `src/pages/index.astro` renderiza `06-Depoimentos.astro` após a Seção 05, com o marcador `<!-- Seção 06 -->`.
- A Seção 06 é uma área inteiramente branca e vazia, com altura mínima de uma tela para permitir continuar o scroll.
- Conferido no Chromium em 360 px e 1440 px: a Seção 06 começa imediatamente após a Seção 05, tem fundo branco e 900 px de altura numa janela de 900 px, sem rolagem horizontal.
- A Seção 06 recebeu um cartão central de comentários, inspirado na referência. O cartão tem rótulo, aspas verdes, texto demonstrativo, identificação e um círculo roxo sólido no lugar da foto de perfil. Os pontos inferiores são apenas visuais. O código da seção inclui comentários sobre cada elemento e seus estilos; o depoimento demonstrativo deve ser substituído por um comentário autorizado antes da publicação.

## Seção 07

- `src/pages/index.astro` renderiza `07-Planos.astro` após a Seção 06, com o marcador `<!-- Seção 07 -->`.
- A Seção 07 agora apresenta os planos “Inicial”, “Rotina” e “Completo”, com o plano central destacado em lilás e roxo, botões de compra visuais, lista de benefícios e observações de crédito. O fundo continua usando o verde claro `#e3ee88`.
- Os cartões ficam lado a lado no desktop e empilhados no celular. Os comentários no código identificam abertura, grade, destaque, notas e responsividade.
- O espaçamento da Seção 07 foi reduzido para que a composição desktop caiba em uma tela comum, mantendo os cartões empilhados no celular para leitura.

## Seção 08

- Flutuação verificada no navegador por comparação de matrizes CSS em instantes diferentes. Amplitude ajustada para 26 px na horizontal e 38 px na vertical no desktop; no celular, 10 px e 16 px. A rotação varia apenas 10 graus a partir da inclinação original, com ciclos suaves de ida e volta.

- `src/pages/index.astro` renderiza `08-ChamadaFinal.astro` após a Seção 07, com o marcador `<!-- Seção 08 -->`.
- A seção usa o roxo `#6913bf`, título centralizado “Que bom que você chegou até aqui!” e o botão “Criar meu primeiro plano →”.
- Dezoito confetes são elementos HTML decorativos nas cores azul elétrico, lilás, verde claro e laranja, posicionados nas bordas para deixar o centro livre.
- O script usa GSAP e `IntersectionObserver`: a flutuação começa quando a seção entra na tela, pausa ao sair e remove observer/animações no `astro:unmount`. `prefers-reduced-motion` mantém os confetes estáticos; no celular, a quantidade e a amplitude diminuem.

## Seção 09

- A tela conjunta FAQ/rodapé recebe uma breve fixação no scroll via GSAP ScrollTrigger: 35% de uma tela no desktop e 15% no celular. `HOLD_SCREENS` no script do FAQ controla a distância. Respostas abertas atualizam os limites; conteúdo mais alto pode ser lido antes de fixar. Movimento reduzido desativa a fixação; o cleanup remove o pin.

- FAQ e rodapé dividem uma única tela pelo wrapper `.page-ending` no `index.astro`. O FAQ ocupa o espaço restante acima do rodapé, sem exigir uma viewport própria. Conteúdo longo e respostas abertas continuam crescendo no fluxo normal.

- A seção ocupa no mínimo uma tela, com fundo #101010. O espaço superior é preenchido pelo cabeçalho FAQ em Georgia branca, alinhado às margens das perguntas; as linhas continuam compactas e expansíveis.

- `09-FAQ.astro` contém o FAQ preto `#101010`, Arial 16–18 px, seis botões inicialmente fechados e linhas de aproximadamente 64 px no desktop. No celular, a altura cresce com a quebra de linha.
- GSAP revela a cor de cada item a partir do clique/toque; pelo teclado, a origem é o centro da linha. Uma cópia visual inacessível mantém o contraste do texto durante o recorte. Apenas um painel abre por vez, com altura/opacidade em 350 ms; cliques rápidos cancelam a timeline anterior.
- Botões reais usam `aria-expanded` e `aria-controls`; respostas fechadas ficam hidden/inert. Movimento reduzido abre imediatamente. Eventos e timelines são removidos em before-swap, unmount e hot reload. Rodapé preservado.
- `index.astro` apenas importa e renderiza o componente após a Seção 08. A área fica em fluxo normal para continuar o scroll.

## Seção 10 — Rodapé

- O rodapé ocupa 100% da largura com `box-sizing: border-box`; o conteúdo interno não tem limite de largura, mantendo apenas o espaçamento lateral responsivo.

- `src/components/site/10-Rodape.astro` contém a marca, assinatura, colunas Explore/Informações e linha de direitos/cookies, com fundo preto e fontes existentes. Em telas pequenas, a marca ocupa a primeira linha e as duas colunas ficam abaixo.
- Renderizado após o `main` no `index.astro`. Como funciona e Pacotes apontam às seções 03 e 07; Blog aponta à rota existente `/blog/`.
- Os quatro destinos institucionais ainda são textos sem links; o botão de cookies fica desabilitado até existir um gerenciador de preferências.

## Seção 11 — Assinatura

- `11-Assinatura.astro` ocupa uma tela própria após o rodapé, com assinatura “Design e desenvolvimento por” e logo neocortexvisual centralizadas vertical e horizontalmente.
- `public/neocortexvisual-logo.png` é uma cópia original de 9.png, sem edição. O index renderiza DesignCredit fora de `.page-ending`; FAQ e Footer continuam em componentes separados e juntos na tela anterior.

## Versionamento

- Republicado em 13/11/2026 com fixações nas seções 07/08: deployment `dpl_4bHam4eXGTijgC3trbgEuKWVXSce`, estado READY, em https://mentormind-landing.vercel.app. Fonte: pasta web-dev, branch reestruturacao; main preservada.

- Seções 07 e 08 receberam fixação breve no scroll (desktop 0,35 viewport; celular 0,15), com GSAP existente. Cada script expõe `HOLD_SCREENS`; conteúdo longo permanece acessível antes de fixar. Movimento reduzido desativa a permanência e o cleanup reverte as instâncias.

- Publicação em produção na Vercel em 13/11/2026, a partir de `mentormind-web-dev` na branch `reestruturacao`, sem alterar main. Projeto existente `mentormind-landing`; URL https://mentormind-landing.vercel.app. Deployment `dpl_9Av1Rwx7j9f5hDYQKGciH75N3pEY`, estado READY. Verificação pública: HTTP 200 com MentorMind, FAQ e assinatura presentes. Publicação via CLI do estado local, sem commit/push automático.

- `mentormind-web/` passa a ser a raiz do repositório Git `https://github.com/neocortexvisual/mentormind-landing.git`, preservando o estado das seções 01 a 07 antes da reestruturação.
