# Mapa do código — MentorMind

## Versionamento

Esta cópia `mentormind-web-dev/` usa a branch `reestruturacao` do repositório `https://github.com/neocortexvisual/mentormind-landing.git`. A pasta `mentormind-web/` permanece na branch `main` como referência e não é alterada por esta implementação. O `.gitignore` exclui `node_modules/`, `dist/` e `.astro/`; o código, os assets, as regras e esta documentação são versionados.

Organização dos arquivos atualizada em 09/12/2026. Este mapa descreve o que existe no projeto agora; a implementação nos arquivos de código é a fonte de verdade. Os números de linha abaixo são pontos de partida para localizar elementos e devem ser conferidos novamente após cada edição.

## Como a página é montada

### Blog e API Python — implementação sem Docker

O código do blog permanece em `src/blogglobal`, com as URLs `/blog`, `/blog/[slug]` e `/meublog` preservadas:

```text
src/blogglobal/
├── blog/index.astro        # Listagem pública renderizada no servidor
├── blog/[slug].astro       # Artigo publicado, consultado a cada acesso
├── meublog/index.astro     # Login, editor e gestão dos artigos
├── lib/blog.ts             # Tipos, tamanhos e cliente HTTP; não acessa o banco
├── api/
│   ├── main.py             # FastAPI, roteadores, limite de corpo e erros
│   ├── auth.py             # Argon2, sessões opacas e controle de origem
│   ├── artigos.py          # Validação, CRUD e consultas públicas
│   ├── imagens.py          # Valida conteúdo, grava e serve imagens
│   ├── db.py               # Conexão PostgreSQL e migração
│   ├── manage.py           # CLI de migração e criação do gestor
│   ├── requirements.txt    # Dependências Python fixadas
│   ├── requirements-test.txt
│   └── test_api.py         # Testes com banco PostgreSQL separado
├── database/001-inicial.sql
└── routes.mjs
```

Arquivos de infraestrutura na raiz: `astro.config.mjs` (adaptador Vercel e proxy local), `api/index.py` (entrada Python para hospedagem), `requirements.txt` e `vercel.json`. A landing continua pré-renderizada; blog e artigos usam renderização sob demanda, sem rebuild a cada publicação. Configuração de produção preparada, mas não publicada/homologada nesta entrega.

#### Banco e autenticação

O campo de entrada do painel aceita um identificador ou e-mail. O acesso de teste local foi simplificado a pedido do usuário diretamente no banco exclusivo da máquina, com verificação de host/nome do banco; credenciais não foram inseridas no código e sessões antigas foram invalidadas. A CLI continua exigindo e-mail e senha de no mínimo 12 caracteres para novos gestores.

PostgreSQL guarda artigos em JSONB (metadados da capa, cartões, tags, blocos, formato e tamanho), rascunho/publicado, versões e datas. Gravações usam consultas parametrizadas. Versão otimista evita sobrescrever outra aba: conflito retorna 409. GET público nunca retorna rascunhos. O painel não tem cadastro público: o primeiro gestor é criado pela CLI.

Senhas usam Argon2; tokens de sessão são aleatórios, só seu hash fica no banco, com validade de 8 horas. Cookie HttpOnly, SameSite Strict, host-only e restrito a /api; Secure é padrão e só é desligado em .env.blog local. Toda mutação valida Origin contra BLOG_ORIGINS. Tentativas de login são limitadas por IP/identidade em janela de 15 minutos, usando estado persistente. Não há CORS aberto nem token de login em localStorage.

Imagens são guardadas no próprio PostgreSQL nesta versão mínima: no máximo 5 MB e 20 milhões de pixels por imagem, tipos reconhecidos pelo conteúdo (Pillow), nomes originais não controlam o armazenamento. GET usa UUID, MIME verificado e nosniff. Corpo total limitado a 6 MB, inclusive sem Content-Length. No futuro, armazenamento de objetos pode substituir BYTEA sem alterar o formato dos artigos. O limite da plataforma de hospedagem também deve ser respeitado na produção.

#### Editor e leitura

A entrada `/blog` mostra diretamente a notícia publicada mais recente usando o mesmo `ArticleView.astro` de `/blog/[slug]`. `getLatestPublishedArticle` consulta a listagem pública com limit=1 e carrega o documento completo; rascunhos não participam. As miniaturas usam as notícias anteriores à selecionada. Sem publicações, exibe estado vazio; falha da API sem artigo disponível retorna 503. Publicar nova notícia muda a abertura automaticamente no próximo acesso, sem rebuild. O layout foi comparado ao permalink em 360/1440px, sem controles de edição para visitantes.

`src/blogglobal/ArticleView.astro` é o template e CSS únicos usados tanto pelo gestor quanto por `/blog/[slug]`. Recebe `editable=true` no gestor; a publicação recebe o artigo salvo e não renderiza contenteditable, inputs de imagem, seletores de fonte, botões + ou controles de gestão. `lib/example.ts` preserva a matéria inicial apenas para o editor. A publicação agora mostra a capa completa (menu, título, resumo, tags, imagem/legenda), a galeria e o corpo da matéria, em vez do antigo layout simplificado. Medidas da capa comparadas no navegador em 360/1440px e confirmadas iguais, relativas ao início do template.

Miniaturas são automáticas: `GET /api/blog/anteriores?before=<id>` retorna até 12 notícias publicadas anteriores à matéria atual, com desempate por data de criação/UUID. Cada cartão herda `document.image`, título e slug da própria notícia e navega até ela; não herda a imagem da matéria que está sendo lida. Rascunhos, notícia atual e notícias mais recentes são excluídos. Para nova matéria/rascunho, o gestor vê as últimas publicadas. Não há upload ou edição manual por miniatura. O antigo campo cards é aceito pela API só por compatibilidade e ignorado pela interface.

`lib/blog.ts` contém a consulta e renderização segura dos cartões com textContent, além do controlador de setas compartilhado; o ResizeObserver é removido no cleanup. Estados sem notícias exibem uma mensagem, não cartões fictícios solicitando upload. Verificado com notícias temporárias de capas distintas; dados de teste removidos sem modificar notícias existentes.

O seletor `.gallery` segue a referência: faixa clara arredondada sobreposta à imagem principal, cartões quadrados com raio 22px, nomes em cápsulas translúcidas e setas brancas nas laterais, centralizadas verticalmente. Ao carregar imagem, o rótulo de seleção aparece apenas em hover/foco. No celular há swipe e alvos de 44px para as setas. Cada clique desloca um cartão; botões nos extremos são desabilitados, com atualização por scroll/ResizeObserver e cleanup ao desmontar. Scroll horizontal fica restrito à galeria.

/meublog apresenta login; o editor só é mostrado após confirmação da sessão e seus dados privados vêm exclusivamente de endpoints autenticados. Esconder a interface não é a proteção: autorização é aplicada na API. Usuários autenticados podem criar, reabrir, salvar rascunhos, publicar, despublicar (Salvar rascunho), excluir e sair.

A capa mantém seus textos editáveis e apenas um seletor da imagem principal colorida; a galeria deriva das notícias anteriores. A matéria fica abaixo com scroll nativo, coluna de até 68ch e botões + entre blocos. Presets: rótulo 12px, parágrafo 17–20px, introdução 20–26px, subtítulo 23–30px, citação 24–34px e título 32–52px. Seletores e valores dos blocos são persistidos. Imagens selecionadas são prévias até salvar: o envio precede a gravação do artigo. Troca de matéria e saída avisam sobre alterações não salvas.

O frontend exibe texto escapado, sem executar HTML do gestor. Tamanhos e formatos são listas fixas; não é possível enviar CSS arbitrário. Erros do banco não expõem credenciais. Artigos e imagens salvos sobrevivem ao reload.

#### Execução local

Ambiente já criado: Python em .venv, PostgreSQL exclusivo em .blog-data/postgres e socket privado em .blog-data/pgsocket (porta 55432), bancos mentormind_blog e mentormind_blog_test. Nenhum serviço PostgreSQL pré-existente foi modificado. A API usa a porta 8765 para preservar o serviço que já ocupava 8000. Frontend local atual: http://localhost:4321. Instâncias duplicadas antigas foram encerradas; a porta 4321 está fixada em astro.config.mjs com strictPort para não mudar silenciosamente de endereço.

```bash
# Em outro computador: criar venv, instalar dependências e configurar PostgreSQL.
python3 -m venv .venv
.venv/bin/python -m pip install -r src/blogglobal/api/requirements.txt
# Criar .env.blog a partir de .env.blog.example e preencher a URL do banco.
npm run blog:migrate

# Criar acesso permanente; senha é solicitada no terminal e nunca exibida.
npm run blog:admin

# Dois terminais: API e frontend.
npm run blog:api
npm run dev
```

Se o PostgreSQL local desta máquina estiver parado:

```bash
/usr/lib/postgresql/16/bin/pg_ctl -D .blog-data/postgres -l .blog-data/postgres.log -o "-h '' -k '$PWD/.blog-data/pgsocket' -p 55432" start
```

Não há cadastro público nem senha padrão no código. Após os testes automatizados, um gestor de testes locais foi criado a pedido do usuário; a senha não é registrada neste documento nem no repositório. Usuários/credenciais temporários dos testes automatizados foram removidos. .env.blog, .venv e .blog-data são ignorados pelo Git; apenas .env.blog.example é versionado. Em produção, criar acesso próprio, definir BLOG_DATABASE_URL, BLOG_ORIGINS com o domínio HTTPS exato e BLOG_SECURE_COOKIES=true na hospedagem. O socket local não serve como banco da Vercel; é necessário PostgreSQL acessível pela hospedagem com TLS/pooler do provedor.

#### Verificação auditável

```bash
.venv/bin/python -m pip install -r src/blogglobal/api/requirements-test.txt
# BLOG_TEST_DATABASE_URL deve apontar para banco separado cujo nome termine em _test.
.venv/bin/python -m unittest src.blogglobal.api.test_api -v
npm run build
npm audit --omit=dev
```

Testes com PostgreSQL real: autorização, origem/CSRF, sessão expirada, rate limit, criação/edição/publicação/despublicação/exclusão, rascunhos ocultos, upload válido/inválido/excessivo, tamanho total de requisição e conflito de versão. No navegador: login, imagem, bloco novo/tamanho, gravação, publicação, reload persistente, despublicação, exclusão e logout. Editor testado em 360/1440px sem overflow e sem erros JS. Build passou; npm audit reportou zero vulnerabilidades conhecidas após patches compatíveis e overrides. Aviso preexistente em content.config.ts permanece fora do escopo.

`src/pages/index.astro` compõe os componentes na ordem do scroll. Os nomes dos arquivos ativos começam com dois dígitos e o nome real da seção:

| Ordem | Seção | Arquivo |
| --- | --- | --- |
| 01 | Hero | `src/sections/home/01-Hero.astro` |
| 02 | Demonstracao | `src/sections/home/02-Demonstracao.astro` |
| 03 | ComoFunciona | `src/sections/home/03-ComoFunciona.astro` |
| 04 | Manifesto | `src/sections/home/04-Manifesto.astro` |
| 05 | EditorDemonstrativo | `src/sections/home/05-EditorDemonstrativo.astro` |
| 06 | Depoimentos | `src/sections/home/06-Depoimentos.astro` |
| 07 | Planos | `src/sections/home/07-Planos.astro` |
| 08 | ChamadaFinal | `src/sections/home/08-ChamadaFinal.astro` |
| 09 | FAQ | `src/sections/home/09-FAQ.astro` |
| 10 | Rodape | `src/components/site/10-Rodape.astro` |
| 11 | Assinatura | `src/components/site/11-Assinatura.astro` |

As seções 01–08 estão no `main`. FAQ (09) e rodapé (10) permanecem separados, compartilhando `.page-ending`. A assinatura (11) ocupa sua própria tela. `TeacherRoutine.astro` está vazio e não é renderizado; fica sem número porque não participa do scroll.

O CSS de `src/styles/global.css:1–14` define o fundo roxo quadriculado no `html` e remove a margem padrão do `body`. Cada seção mantém seus estilos no próprio arquivo `.astro`. `src/styles/tokens.css` está vazio: as cores, fontes e medidas atuais estão escritas localmente nas seções.

## Árvore de pastas e arquivos

```text
mentormind-web/
├── mapa.md                             ← este inventário e roteiro de auditoria
├── git explicação geral da página por sessões.md  ← histórico descritivo por seção
├── rules/
│   ├── 1.md                           ← regras de escopo e entrega
│   └── 2.md                           ← regras de arquitetura e responsividade
├── public/                             ← arquivos servidos diretamente pela URL
│   ├── characters/
│   │   ├── reader.png                  ← personagem leitor da seção 01
│   │   ├── writer.png                  ← personagem com caderno da seção 01
│   │   └── cyclist.png                 ← personagem na bicicleta da seção 01
│   ├── section-02-preview.png          ← imagem 4 usada na seção 02
│   ├── section-02-coffee.png           ← xícara da seção 02
│   ├── section-03-card.png             ← forma branca reutilizada nos três conteúdos da seção 03
│   ├── section-04-background.png       ← cópia da imagem 7, atualmente sem uso
│   ├── section-04-monitor.png          ← imagem 8, pessoa sobre monitor na seção 04
│   ├── favicon.svg                     ← vazio
│   └── robots.txt                      ← vazio
├── src/
│   ├── pages/
│   │   └── index.astro                 ← documento e ordem das seções
│   ├── blogglobal/
│   │   ├── blog/
│   │   │   ├── index.astro             ← lista pública /blog
│   │   │   └── [slug].astro            ← artigo /blog/[slug]
│   │   ├── meublog/
│   │   │   └── index.astro             ← editor /meublog
│   │   ├── lib/
│   │   │   └── blog.ts                 ← tipos e consultas compartilhadas
│   │   └── routes.mjs                  ← registro de URLs no Astro
│   ├── sections/home/
│   │   ├── 01-Hero.astro                  ← seção 01
│   │   ├── 02-Demonstracao.astro           ← seção 02
│   │   ├── 03-ComoFunciona.astro            ← seção 03
│   │   ├── TeacherRoutine.astro        ← vazio
│   │   ├── 04-Manifesto.astro         ← seção 04, manifesto com monitor central
│   │   ├── 05-EditorDemonstrativo.astro        ← seção 05, lettering e demonstração interativa
│   │   ├── 06-Depoimentos.astro               ← seção 06, cartão de depoimento demonstrativo
│   │   ├── 07-Planos.astro                   ← seção 07, planos para sua rotina
│   │   ├── 08-ChamadaFinal.astro              ← seção 08, encerramento roxo com confetes
│   │   └── 09-FAQ.astro           ← seção 09, perguntas expansíveis
│   ├── layouts/
│   │   ├── SiteLayout.astro            ← vazio
│   │   └── ArticleLayout.astro         ← vazio
│   ├── components/
│   │   ├── ui/                          ← vazio; componentes visuais futuros
│   │   └── site/
│   │       ├── 10-Rodape.astro          ← seção 10, rodapé
│   │       └── 11-Assinatura.astro      ← seção 11, assinatura
│   ├── features/
│   │   ├── lesson-demo/                ← vazio; interação futura
│   │   └── coffee-scene/               ← vazio; cena futura
│   ├── content/blog/                   ← vazio; artigos futuros
│   ├── assets/                         ← vazio; assets importados futuros
│   ├── styles/
│   │   ├── global.css                  ← fundo e margem da página
│   │   └── tokens.css                  ← vazio
│   ├── config/site.ts                  ← vazio
│   └── content.config.ts               ← vazio
├── astro.config.mjs                    ← configuração padrão do Astro
├── package.json                        ← scripts e dependências Astro e GSAP
├── package-lock.json                   ← versões instaladas
├── .nvmrc                              ← Node 22.22.3
└── .gitignore                           ← ignora node_modules, dist e .astro
```

`README.md` não existe. As pastas vazias não contêm implementação oculta. A navegação/header, os layouts, o blog e as features ainda não estão montados na página.

## Índice de elementos por seção

Os intervalos indicam a localização atual, não uma API estável. Para encontrar um elemento depois de mudanças, procure também pelo seletor ou pelo texto indicado.

### Seção 01 — Hero (`src/sections/home/01-Hero.astro`, linhas 1–227)

| Elemento | HTML atual | Estilo atual | Seletor ou texto de busca |
| --- | --- | --- | --- |
| Limite da seção e título acessível | 1–21 | 24–40 | `.hero`, `hero-title` |
| Bloco central | 2–17 | 43–48 e 156–159 | `.hero__content` |
| Selo “Planejamento de aula” | 3 | 50–63 | `.hero__eyebrow` |
| Título principal | 4 | 65–73 | `#hero-title` |
| Descrição | 5–7 | 75–81 | `.hero__description` |
| Grupo de ações | 8–15 | 83–118 | `.hero__actions`, `.hero__button` |
| Estados dos botões | 9–14 | 120–127 | `:hover`, `:focus-visible` |
| Nota abaixo dos botões | 16 | 129–133 | `.hero__note` |
| Leitor, escritora e ciclista | 18–20 | 161–226 | `.hero__character` |
| Ajustes de celular | — | 135–154 e 208–226 | `@media` |

Assets ligados ao Hero: `public/characters/reader.png`, `writer.png` e `cyclist.png`. As imagens são decorativas (`alt=""`) e o Hero recorta a decoração com `overflow: hidden` **na própria seção**. “Ver um exemplo” aponta para `#demonstracao` (seção 02); “Criar meu plano” aponta para `#criar-plano`, ainda sem destino implementado.

### Seção 02 — Demonstração/rotina (`src/sections/home/02-Demonstracao.astro`, linhas 1–139)

| Elemento | HTML atual | Estilo atual | Seletor ou texto de busca |
| --- | --- | --- | --- |
| Seção branca | 2–13 | 16–21 | `#demonstracao`, `.section-02` |
| Janela cruzando a fronteira com o Hero | 3 | 23–41 | `.section-02__preview` |
| Grade do conteúdo | 4–12 | 43–53 e 123–130 | `.section-02__story` |
| Xícara | 5 | 55–61 e 131–133 | `.section-02__coffee` |
| Coluna do texto | 6–11 | 63–66 | `.section-02__copy` |
| Selo “A rotina é real” | 7 | 68–76 | `.section-02__eyebrow` |
| Título | 8 | 78–85 | `.section-02__copy h2` |
| Descrição | 9 | 87–92 | `.section-02__description` |
| CTA | 10 | 94–121 e 135–137 | `.section-02__action` |

Assets: `public/section-02-preview.png` e `public/section-02-coffee.png`. A janela tem raio de **18 px** (`02-Demonstracao.astro:31`) e fica centralizada sobre a divisão das seções por `top: 0`, `left: 50%` e `transform: translate(-50%, -50%)`. A grade fica em duas colunas no desktop e uma coluna até 700 px. O CTA aponta para `#criar-plano`, ainda sem destino implementado.

### Seção 03 — Jornada controlada pelo scroll (`src/sections/home/03-ComoFunciona.astro`, linhas 1–458)

| Elemento | HTML atual | Estilo atual | Seletor ou texto de busca |
| --- | --- | --- | --- |
| Área em largura total e cena | 2–66 | 69–100 e 251–261 | `#secao-03`, `.section-03__scene` |
| Três camadas de degradê | 5–9 | 92–120 | `.section-03__color--green`, `--orange`, `--blue` |
| Título de abertura | 11–14 | 128–160 | `.section-03__opening` |
| Coluna numérica | 18–22 | 162–167 e 280–292 | `.section-03__numbers` |
| Três artigos de conteúdo | 24–64 | 169–249 e 294–312 | `.section-03__stage` |
| Forma branca original | 31–35, 44–48, 57–61 | 211–249 | `.section-03__card` |
| Ajustes para celular | — | 317–382 | `@media (max-width: 700px)` |
| Timeline e ScrollTrigger | — | 384–458 | `TIMING`, `scrollTrigger`, `media.add` |

A seção agora ocupa toda a largura e pelo menos uma tela. O título preserva a frase “Da sua primeira ideia ao plano de aula, com espaço para ensinar do seu jeito.”; os três artigos apresentam ideia, contexto e plano. O arquivo `public/section-03-card.png` continua como forma decorativa dentro de cada artigo. O fundo é formado por três degradês CSS independentes: verde/roxo, roxo/laranja e azul. Os valores locais em `03-ComoFunciona.astro:70–75` reutilizam as cores já usadas no site; `tokens.css` permanece vazio. A área laranja cresce pela direita e por baixo, ocupa aproximadamente metade da composição e desaparece antes do azul final.

O script usa GSAP + ScrollTrigger em uma timeline com pin e scrub, sem loop automático. Para alterar o ritmo, edite `TIMING.read`, `TIMING.transition` e `TIMING.scrollScreens` em `03-ComoFunciona.astro:402`; para mover a coluna numérica, altere `--section-03-number-center` em `03-ComoFunciona.astro:75`; para mudar a proporção da mancha laranja, ajuste o degradê em `03-ComoFunciona.astro:112–116`. As camadas, o título, os números e os artigos têm animações separadas. Com `prefers-reduced-motion: reduce` (ou sem JavaScript), os três artigos aparecem em fluxo normal, sem pin. `package.json` e `package-lock.json` incluem GSAP 3.15.1. O marcador `<!-- Seção 03 -->` permanece em `src/pages/index.astro:24`.

### Seção 04 — Manifesto com monitor (`src/sections/home/04-Manifesto.astro`, linhas 1–159)

| Elemento | HTML atual | Estilo atual | Seletor ou texto de busca |
| --- | --- | --- | --- |
| Área preta de pelo menos uma tela | 2–14 | 17–30 | `#secao-04`, `.section-04` |
| Coluna de texto à esquerda | 3–9 | 32–37 | `.section-04__copy` |
| Rótulo “Quem ensina importa” | 4 | 39–47 | `.section-04__eyebrow` |
| Título serifado e laranja | 5 | 49–60 | `#section-04-title`, `.section-04__highlight` |
| Descrição e frase em negrito | 6–7 | 62–73 | `.section-04__description`, `.section-04__emphasis` |
| Chamada sublinhada do blog | 8 | 75–81 | `.section-04__callout` |
| Monitor ampliado à direita | 11–13 | 83–102 | `.section-04__figure`, `.section-04__figure img` |
| Empilhamento no celular | — | 104–130 | `@media (max-width: 800px)` |
| Pausa curta no scroll | — | 133–159 | `HOLD_SCREENS`, `ScrollTrigger.create` |

A Seção 04 começa após a Seção 03 e mantém fundo preto sólido `#000`, com texto branco `#fff`, sem grade. A coluna esquerda reúne o novo rótulo “QUEM ENSINA IMPORTA”, o título em três linhas, a descrição, “Valorizamos quem ensina.” e a chamada do blog. O título usa Georgia; “humano.”, inclusive o ponto, usa o laranja `#cb5230` do tênis. Os textos de apoio usam Arial e o rótulo usa Courier New. O monitor original `public/section-04-monitor.png` aparece ampliado à direita e é recortado pela própria seção; a figura enquadra as margens transparentes do PNG. Até 800 px, texto e imagem ficam empilhados na mesma estrutura HTML, sem rolagem lateral. A chamada “Confira a matéria completa no blog ↗” permanece texto visual, sem link nesta etapa. A cópia `public/section-04-background.png` permanece no projeto sem uso. O marcador `<!-- Seção 04 -->` está em `src/pages/index.astro:26`.

Ao chegar ao topo, a Seção 04 fica fixada por uma distância adicional de scroll equivalente a 45% da altura da tela no desktop ou 20% no celular. Ajuste esses valores em `HOLD_SCREENS` (`04-Manifesto.astro:142`). O script usa o GSAP/ScrollTrigger já instalado; `refreshPriority: -1` faz a medição ocorrer depois da Seção 03. Com `prefers-reduced-motion: reduce`, não há fixação.

### Seção 05 — Lettering e demonstração interativa (`src/sections/home/05-EditorDemonstrativo.astro`, linhas 1–329)

| Elemento | HTML atual | Estilo atual | Seletor ou texto de busca |
| --- | --- | --- | --- |
| Área branca de pelo menos uma tela | 2–31 | 34–41 | `#secao-05`, `.section-05` |
| Rótulo roxo | 4 | 48–57 | `.section-05__eyebrow` |
| Título serifado | 5 | 59–68 | `#section-05-title`, `.section-05 h2` |
| Descrição | 6 | 70–78 | `.section-05__description` |
| Marcador do layout | 8 | — | `<!-- layout demonstrativo -->` |
| Abas interativas | 10–16 | 95–135 e 254–329 | `.section-05__demo-tabs`, `role="tab"`, `showPage` |
| Área de prévia cinza | 17–21 | 137–168 | `#section-05-demo-panel` |
| Faixa informativa inferior | 22–29 | 170–207 | `.section-05__demo-footer` |
| Chamada roxa abaixo do layout | 30 | 209–216 | `.section-05__callout` |
| Ajustes para celular | — | 218–252 | `@media (max-width: 520px)` |

A Seção 05 vem após a Seção 04, com fundo branco e altura mínima de uma viewport. No topo, mostra “SUA AULA, SUAS ESCOLHAS” em Courier New roxo `#6913bf`, “A aula ganha forma com você.” em Georgia e a descrição em Arial. O layout demonstrativo substitui a imagem 4 nesta seção e tem largura máxima de 820 px. A faixa preta das abas agora alcança as bordas laterais da moldura (`05-EditorDemonstrativo.astro:98`). As cinco abas são botões: JavaScript local troca o texto e o número da prévia cinza, o destaque da aba e a faixa inferior para cada etapa. Setas esquerda/direita, Home e End também navegam entre elas. Abaixo aparece “Criar meu plano” em roxo; nesta etapa é texto, sem ação de clique. A imagem 4 continua em `public/section-02-preview.png` para a Seção 02. O marcador `<!-- Seção 05 -->` está em `src/pages/index.astro:28`.

### Seção 06 — Comentários de professores (`src/sections/home/06-Depoimentos.astro`, linhas 1–141)

| Elemento | HTML atual | Estilo atual | Seletor ou texto de busca |
| --- | --- | --- | --- |
| Área branca de uma tela | 2–28 | 31–40 | `#secao-06`, `.section-06` |
| Cartão central | 4–27 | 42–58 | `.section-06__card` |
| Rótulo e aspas | 6–7 | 60–78 | `.section-06__eyebrow`, `.section-06__quote-mark` |
| Comentário demonstrativo | 10–12 | 80–87 | `.section-06__quote` |
| Círculo roxo e identificação | 15–21 | 89–114 | `.section-06__avatar`, `.section-06__author-copy` |
| Pontos decorativos | 24–26 | 116–132 | `.section-06__dots` |
| Ajuste para celular | — | 134–140 | `@media (max-width: 520px)` |

A Seção 06 vem após a Seção 05, com fundo branco e altura mínima de uma viewport para continuar o scroll. Um cartão branco com borda sutil fica centralizado na seção. O círculo de perfil é roxo sólido `#6913bf`; não há imagem de avatar. O texto e a identificação são demonstrativos, explicitamente marcados no código para substituição por um depoimento autorizado. Os três pontos reproduzem a referência visual e não têm ação de navegação. Cada bloco de HTML e CSS da seção contém comentários que explicam sua função. O marcador `<!-- Seção 06 -->` está em `src/pages/index.astro:30`.

### Seção 07 — Planos para sua rotina (`src/sections/home/07-Planos.astro`)

| Elemento | HTML atual | Estilo atual | Seletor ou texto de busca |
| --- | --- | --- | --- |
| Abertura e título | 2–8 | — | `.section-07__header` |
| Três cartões de planos | 10–15 | — | `.section-07__plans`, `.section-07__plan` |
| Plano destacado | 14 | — | `.section-07__plan--featured` |
| Notas de preço | 18–20 | — | `.section-07__notes` |

A Seção 07 vem após a Seção 06, com fundo verde claro sólido `#e3ee88`. Apresenta três planos, destaca o plano Rotina com fundo lilás e borda roxa, inclui botões de compra visuais, benefícios com marcações verdes e notas de preço. O espaçamento e a altura mínima dos cartões foram compactados para a composição caber em uma viewport desktop; os cartões empilham abaixo de 760 px.

### Seção 08 — Encerramento com confetes (`src/sections/home/08-ChamadaFinal.astro`)

As seções 07 (07-Planos.astro) e 08 (08-ChamadaFinal.astro) possuem pin ScrollTrigger independente. `HOLD_SCREENS` em cada script controla 0,35 viewport extra no desktop e 0,15 no celular. Quando o conteúdo excede a altura disponível, a fixação começa em bottom bottom para permitir leitura integral. Movimento reduzido desativa o pin; matchMedia é revertido em before-swap, unmount e HMR. Prioridades -1,25 e -1,5 mantêm a ordem após seção 04 e antes do encerramento FAQ/rodapé.

A amplitude pode ser ajustada nas propriedades `x` e `y` do tween GSAP (desktop: 26/38 px; celular: 10/16 px). `duration` controla a velocidade e a rotação é relativa à inclinação inicial. Movimento confirmado no navegador pela mudança do `transform` ao longo do tempo.

`08-ChamadaFinal.astro` é renderizado após a Seção 07 com o marcador `<!-- Seção 08 -->`. A composição usa o roxo principal `#6913bf`, título centralizado e botão verde claro para criar o primeiro plano. Dezoito retângulos HTML ficam distribuídos pelas bordas, com `aria-hidden="true"` e `pointer-events: none`, mantendo o centro livre. GSAP anima os confetes apenas quando a seção está visível via `IntersectionObserver`, pausando fora da viewport e destruindo observer/tweens no evento `astro:unmount`. Em telas menores, oito confetes são ocultados e a amplitude é reduzida; com `prefers-reduced-motion`, permanecem estáticos.

### Seção 09 — Perguntas frequentes (`src/sections/home/09-FAQ.astro`)

A tela conjunta `.page-ending` usa pin ScrollTrigger. O ritmo é ajustado em `HOLD_SCREENS` no script do FAQ (desktop 0,35 viewport; celular 0,15). Se a altura exceder a tela, a fixação só começa quando o rodapé chega ao fim da viewport, preservando a leitura. Abrir/fechar respostas recalcula os limites. Movimento reduzido desativa o pin; cleanup reverte o matchMedia.

FAQ e Footer agora são compostos juntos após o main pelo wrapper `.page-ending` no index. O wrapper tem altura mínima de uma tela; `--faq-min-height: 0px` remove a exigência de uma tela exclusiva do FAQ, e seu flex absorve o espaço restante. `--faq-title-padding` compacta o cabeçalho. Se o conteúdo exceder a viewport (celular ou respostas abertas), a altura cresce naturalmente.

O título `#section-09-title` exibe FAQ em Georgia branca. A seção tem altura mínima de 100svh (fallback 100vh), com fundo #101010. O cabeçalho flexível ocupa o espaço livre acima das perguntas, mantendo as linhas compactas. As cores usam nth-of-type para não mudar a ordem após a inclusão do título.

Renderizada após `FinalCta` no `index.astro`, com o comentário `<!-- Seção 09 -->`. `questions` reúne os textos; `.section-09__question` é um botão real com `aria-expanded`/`aria-controls`. `.section-09__panel` contém a resposta, hidden/inert quando fechada. Fundo preto #101010 e Arial 16–18 px; linhas fechadas de aproximadamente 64 px, com altura automática em perguntas multilinha.

`.section-09__color` revela a paleta #C4E7A5, #1764F5, #7011BE, #FF863B, #FFFFFF, #101010 por clip-path. Uma cópia visual aria-hidden/inert, sem controles, revela junto as letras com o contraste correto. O controle original permanece acessível abaixo. `setOpen` centraliza estado, GSAP e cancelamento de timelines. Cliques/toques definem a origem; teclado usa o centro. Somente um item abre; o sexto usa uma linha branca discreta. `prefers-reduced-motion` zera a duração. Cleanup cancela eventos via AbortController e mata timelines em before-swap, unmount e HMR. Para auditar: conferir seis botões fechados, alturas, um único aria-expanded=true, cliques rápidos, teclado, 360 px e movimento reduzido. Rodapé preservado.

### Seção 10 — Rodapé (`src/components/site/10-Rodape.astro`)

Largura: `.site-footer` usa `width: 100%` com `box-sizing: border-box`, e `.site-footer__inner` ocupa toda a área interna sem `max-width`. O padding lateral preserva o respiro do conteúdo sem restringir o fundo.

O `Footer` é composto após o `main` pelo `index.astro`. `.site-footer__top` agrupa marca e navegação; `.site-footer__bottom` agrupa direitos e cookies. Estilos ficam locais ao componente. As âncoras levam às seções 03/07 e à rota `/blog/`; informações institucionais e preferências de cookies aguardam implementação. Para auditar, localizar `#secao-10`, conferir os destinos das âncoras e a composição responsiva abaixo de 600 px.

### Seção 11 — Assinatura (`src/components/site/11-Assinatura.astro`)

Renderizada após `.page-ending`, em tela própria: `#secao-11` tem altura mínima de 100svh (fallback 100vh), fundo escuro e assinatura/logo centralizadas. FAQ e Footer continuam em arquivos separados, compartilhando somente a tela anterior. O asset original 9.png foi copiado para `public/neocortexvisual-logo.png`; `object-fit: cover` recorta somente o respiro vertical na exibição de 220 × 32 px. O arquivo original é preservado. Para auditar: conferir que DesignCredit fica fora de `.page-ending`, o src/alt da imagem e a altura mínima de uma viewport.

## Como separar os elementos daqui para frente

1. **Página compõe.** Mantenha `src/pages/index.astro` como índice de imports e ordem das seções. Ao adicionar outra seção, inclua um marcador numerado, o componente e uma entrada neste mapa. Evite pôr o conteúdo visual diretamente na página.
2. **Seção apresenta.** Mantenha HTML, textos e CSS específico no `.astro` da própria seção. Nomeie classes pelo prefixo da seção (`hero__...`, `section-02__...`, `section-03__...`) para localizar estilos sem afetar outras áreas.
3. **Elemento compartilhado exige uso real.** Só mova botão, selo, cartão ou outro elemento para `src/components/ui/` ou `src/components/site/` quando houver pelo menos dois usos com comportamento e aparência compatíveis. Registre no mapa quais seções o importam.
4. **Interação é feature.** Quando a demonstração de aula ou a cena da xícara ganhar estado/controles, implemente em `src/features/lesson-demo/` ou `src/features/coffee-scene/` e mantenha na seção apenas a apresentação e o ponto de montagem. As duas pastas estão vazias hoje.
5. **Global é global.** `src/styles/global.css` deve conter apenas regras da página inteira. Quando `tokens.css` ganhar valores aprovados, documente os nomes e substitua gradualmente valores repetidos; não invente tokens antes de existirem.
6. **Assets têm dono identificável.** Use nomes que indiquem a seção e a função, como `section-02-coffee.png`. Registre o caminho e o uso neste mapa; mantenha os arquivos originais enquanto forem a referência visual.

Essa separação é uma convenção para futuras edições; não implica criar agora os arquivos vazios ou refatorar o código que já funciona.

## Como filtrar, verificar e auditar

Execute os comandos abaixo na raiz da cópia `mentormind-web-dev/`, branch `reestruturacao`. Use `rg -n` para obter o número de linha atual, pois os números deste documento mudam quando o código muda.

```bash
# Localizar as seções e sua ordem na página
rg -n 'import (Hero|DemoSection|HowItWorks|EditorPreview|TeacherStories|Pricing|Faq|FinalCta)|Seção 0[12345678]|<(Hero|DemoSection|HowItWorks|EditorPreview|TeacherStories|Pricing|Faq|FinalCta) />' src/pages/index.astro src/sections/home

# Localizar exatamente um elemento e todos os seus estilos
rg -n 'hero__button|section-02__coffee|section-03__stage|section-03__color' src/sections/home

# Auditar IDs e links internos; todo href="#..." deve ter um id correspondente
rg -n 'href="#[^"]+"|id="[^"]+"' src

# Listar referências a assets e confirmar que os arquivos existem
rg -n 'src="/' src/sections/home
rg --files public

# Conferir quais arquivos continuam vazios
python3 -c 'from pathlib import Path; print("\n".join(str(p) for p in Path("src").rglob("*") if p.is_file() and p.stat().st_size == 0))'

# Conferir as linhas atuais de cada seção
rg -n '^<section|^  <|^  \.|^  @media' src/sections/home/{Hero,DemoSection,HowItWorks,EditorPreview,TeacherStories,Pricing}.astro
```

Para auditar a origem das imagens, compare os hashes SHA-256 abaixo com `sha256sum public/characters/*.png public/section-02-*.png public/section-03-*.png public/section-04-*.png`. Um hash diferente indica que o arquivo mudou, não necessariamente um problema; investigue antes de atualizar o registro.

| Asset | SHA-256 nesta versão |
| --- | --- |
| `public/characters/reader.png` | `8dad8a0c582d99013a543a8b379ceab1c3a6f4a18842bc118e76016480c4536b` |
| `public/characters/writer.png` | `98a3b93021cb63caad30f3c576ad45ec56c24dc0303ec667a429e8bd9fac9e7f` |
| `public/characters/cyclist.png` | `f5ab57812a8422e40338a1c175c6bcec49a43621cf311caf6588cc4f69bb1564` |
| `public/section-02-preview.png` | `544a2c9b66fbe690f356a6e67cb5cae6a379b729d4caf395c12096915f70a308` |
| `public/section-02-coffee.png` | `b8f3848ad94aef93560f41b02335a7ed1182dd0e7230ee71657a33a00a965d82` |
| `public/section-03-card.png` | `932cd979b83175b9d070702e2d92d14329d54a5dfb8020ab83556777299657c9` |
| `public/section-04-background.png` | `e934f6bfea09790a6329b19ddf1da9e6e0fe1b1b0707f308e227f84aa5a6ad2d` |
| `public/section-04-monitor.png` | `26bf908ba48532fde0a6353ee1fecc7531f207ec581fd9cfe7556eb2e8ce9f1e` |

Ao revisar uma mudança, confirme: **(a)** seção/elemento afetado e arquivo responsável, **(b)** linhas e seletores atualizados, **(c)** assets e hashes alterados, **(d)** links com destino existente, **(e)** resposta HTTP e ausência de rolagem horizontal em 360 px e 1440 px, **(f)** atualização deste mapa e da explicação por seções. O projeto não tem teste automatizado de interface; essa revisão visual continua necessária para mudanças de layout. O diretório `mentormind-web/` não é atualmente um repositório Git, então não presuma que `git diff` ou `git status` funcionem nele.
