# Decisões · Interface

> Tema, visual da quadra, navegação, densidade, ícones, emoji.
> Índice de todas as decisões e regra de registro em [README.md](README.md).

---

<a id="d-17"></a>
### D-17 · Tema claro é o padrão
**18/08/2026.** Claro por padrão; escuro e automático a um toque, por aparelho.
**Por quê:** o pior caso de leitura é celular no sol, em quadra descoberta — é nele que o app tem que
funcionar. Racha à noite escolhe o escuro em um toque.
**Onde:** RNF-08.5 · [Princípios](../produto/principios.md) (decisão 21) · verificado por teste visual nos dois temas.

<a id="d-23"></a>
### D-23 · Stats é a segunda aba, e Membros mora nos Ajustes
**28/08/2026.** A aba **Números** virou **📊 Stats**, logo depois de Racha: é a tela que a galera abre
entre uma semana e outra, e o nome antigo não dizia nada. Ganhou o retrato da liga no período (rachas,
partidas, gols, média, empates, maior goleada), forma recente e sequência de vitórias do jogador, e
rankings de sequência, goleiro menos vazado e melhor dupla. **Membros** (quem tem conta, com que papel)
vive no topo da aba **Jogadores** (ex-Patentes), acima da escada — é a mesma pergunta: "quem está aqui?".
**Onde:** `viewStats`, `statsLiga` (seq/best/ultimos/sofridos), `membrosCard`.

<a id="d-40"></a>
### D-40 · Visual da quadra: tinta, coletes e navegação embaixo
**28/08/2026.** Redesenho visual com foco em celular. Tema claro vira "quadra ao sol": fundo
`#E3E9D9`, tinta `#0F1F16`, botão principal em tinta (sem cor de destaque); escuro é o mesmo
sistema invertido. Times ganham cor de **colete** sólida (verde, vermelho, azul, amarelo) no
cabeçalho, no slot da próxima partida e no placar — o placar da partida ao vivo são dois coletes
com numeral de até 120 px. Fontes: Big Shoulders Display (display, botões, rótulos) e Archivo
(texto). As cinco abas saem do topo e viram **barra de navegação fixa embaixo** (`#nav`, ícones +
rótulo, 60 px + safe-area); a barra de ação (`#bar`) fica logo acima dela e `body.hasbar` abre
espaço no fim da página. O topo encolhe para 56 px, sticky. Alvos de toque mínimos de 44 px
(chips de presença 50 px, botões 48 px, barra 54 px). Sai a textura de ruído e a grade de giz do
fundo (custavam no celular e apareciam por entre os cartões).
**Por quê:** abas no topo ficavam fora do alcance do polegar; o lime brilhante sobre claro perdia
contraste no sol; os tons pastel dos times não se distinguiam a um braço de distância. Colete é o
que a pessoa já usa para saber o time dela.
**Descartado:** manter as abas no topo com ícones (polegar não chega); fundo escuro por padrão
(D-17 continua); desenho da quadra (linha do meio e círculo) atrás do conteúdo — vazava entre
os cartões e parecia defeito.
**Onde:** `index.html` (`<style>`, `NAV_TABS`, `setNav`, `drawApp`) · [Princípios](../produto/principios.md) (decisão 24)
· `scripts/visual.py` ignora `.nav` na checagem de sobreposição · RNF-08.

<a id="d-41"></a>
### D-41 · Menos contorno, menos texto
**28/08/2026.** Passada de limpeza depois do D-40. Chips, botões secundários, campos e blocos
internos deixam de ter contorno escuro e viram preenchimento suave (`--fill`); cartões perdem a
borda (sombra de 1 px). Os textos de instrução repetidos em cada tela (como arrastar, como a fila
gira, o que conta como partida, quem vê o quê) saem das telas de uso — presença, times, próxima
partida, partida ao vivo, Stats, Jogadores — e fica só uma linha curta quando ela orienta uma
ação ("Toque em quem chegou · 🧤 marca goleiro"). A explicação completa continua em Ajustes e
na documentação de produto.
**Por quê:** o usuário sentiu a tela poluída, e o motivo era texto demais: parágrafo explicativo
embaixo de cada bloco, lido uma vez e ignorado para sempre.
Na mesma passada, respiro entre texto e gráfico: anel de aproveitamento com o rótulo
afastado dos cartões, coluna de V/E/D que cabe "Derrotas", barras dos rankings a 8 px do
texto, presença em uma coluna até 460 px (nome inteiro em vez de "Jefferso…"), placar com o
"−" longe do nome do time.
**Descartado:** esconder as instruções atrás de um "?" por bloco — mais um alvo em cada tela.
**Onde:** `index.html` (`<style>`, `viewPresenca`, `viewTimes`, `viewProxima`, `viewJogo`,
`statsBlock`, `viewStats`, `viewRanking`) · smoke continua cobrindo os textos que importam.

<a id="d-78"></a>
### D-78 · Variação de nível da noite legível: seta colorida, uma por divisão, e o caminho escrito
**31/08/2026.** O bloco "Nível" do card do último racha usava 🔺/🔻 — os dois emojis são
**vermelhos**, então subir e cair pareciam a mesma coisa — e mostrava só a patente final, sem dizer
quanto a pessoa andou. Agora: seta de texto **▲ verde / ▼ vermelha**, repetida **uma vez por
divisão** (▲▲ = subiu duas; trava em três), o caminho escrito na linha (`Prata 1 → Prata 3 · 2
divisões`), a patente nova como badge colorido à direita, e quem andou mais aparece primeiro
(subidas, depois quedas). De quebra o bloco passou a respeitar `vePat` — com as patentes fechadas
para não-admin, os rótulos de nível não vazavam mais ali (era o único lugar da noite sem a
checagem).
**Ajuste no mesmo dia:** o caminho virou visual — badge da patente **anterior → badge da nova**
na direita da linha (`PRA 1 → Prata 3`), com "N divisões" no texto pequeno. E o teste do smoke que
exigia o "(esp. N%)" dos times ficou intermitente (o `pre` não cobre escalação com trecho curto
descartado, D-75) — passou a exigir só a "% V", que sempre sai; o commit anterior subiu com o
smoke vermelho por um `;` no lugar de `&&` no encadeamento, corrigido aqui.
**Descartado:** manter os emojis com cor no texto ao lado (a seta é o sinal — se ela não carrega a
cor, nada carrega); mostrar o delta de Elo cru (número não aparece para ninguém, D-52).
**Onde:** `cardsUmRacha` (IIFE do bloco Nível) em `index.html` · sem doc de produto nova (a [Stats](../produto/stats.md) já
descrevia "quem subiu/caiu de nível" sem prescrever a forma).

<a id="d-81"></a>
### D-81 · Chip de presença mostra o nível do papel de hoje (🧤 aceso = nível de goleiro)
**01/09/2026.** Em "Quem chegou", o badge ao lado do nome era sempre o nível **de linha** — quem
só tinha patente no gol (goleiro fixo) aparecia sem badge nenhum, e quem tinha as duas mostrava a
errada quando vinha de goleiro. Agora o badge é o do **papel em que a pessoa vai jogar hoje**:
🧤 aceso → nível de goleiro; apagado → nível de linha (`presBadge`). E troca **no lugar** ao tocar
no 🧤 ou ao marcar presença (que pode acender o 🧤 sozinho para quem costuma ir ao gol) —
`presBadgeUpd` substitui só o `<span class="pb">` do chip, porque redesenhar a lista reordenaria
embaixo do dedo (regra antiga da presença). Sem nível naquele papel, sem badge — igual à escada.
**Antes de marcar** não existe papel de hoje, então o chip mostra **o padrão da pessoa**: quem
"costuma ir ao gol" (cadastro) mostra o nível de goleiro, o resto o de linha; se o papel de
costume ainda não tem nível, vale o outro — é o que ela tem para mostrar. Ao marcar, passa a
valer o papel de hoje (e o 🧤 já acende para quem costuma).
**Descartado:** mostrar os dois badges (ocupa o chip inteiro em 360px e a informação relevante é
uma só: o papel de hoje); redesenhar a lista ao trocar (reordena embaixo do dedo).
**Onde:** `presBadge`/`presBadgeUpd`, `viewPresenca`, handlers `pres` e `presGk` (`index.html`) ·
[Fluxo do racha §1](../produto/fluxo-do-racha.md) · coberto pelo `smoke.py` (presença com goleiro marcado).

<a id="d-84"></a>
### D-84 · A escada só fala de nível: sem gols e sem bolinhas de forma na linha do jogador
**01/09/2026.** A linha da aba Jogadores tinha patente, V/E/D, ⚽ gols, calibrando, Elo (admin),
aviso de revisão (admin) e seis bolinhas das últimas partidas — informação demais para a pergunta
que a aba responde ("quem é de que nível?"). Saem os gols e as bolinhas; ficam patente, V/E/D e o
que é do admin. Gols e forma continuam na ficha e na aba Stats, que é onde se olha desempenho.
**Descartado:** tirar também o V/E/D (é o único número que justifica a posição para quem não vê
Elo). **Onde:** `viewEscada` (`index.html`) · [Patentes §1](../produto/patentes.md).

<a id="d-88"></a>
### D-88 · Presença densa no celular: duas colunas, chip menor, e ✕ na busca
**01/09/2026.** Cenário real: 50 cadastrados, achar os 18 que vieram. No celular estreito a
grade caía para UMA coluna de chips de 50px — ~12 nomes por tela, e marcar presença virava
rolagem e busca sem fim. Agora: **duas colunas sempre** (o media query que virava 1 coluna em
<460px saiu), chip de 42px, nome em 13px com reticências, badge e luva menores — cabe
aproximadamente o dobro de nomes por tela, com alvo de toque ainda acima de 40px. E a busca
ganhou o **✕** (aparece quando há texto): achou e marcou, limpa num toque e procura o próximo —
antes era apagar letra por letra no teclado.
**Descartado:** abreviar nomes por código ("Matheus B."): a reticência faz o mesmo sem inventar
apelido; lista corrida de uma coluna com fonte menor ainda (duas colunas rendem mais tela).
E o **arrasto rola a tela**: pintando presença com o dedo na borda (100px de cada ponta), a
página desce/sobe sozinha (`paintScroll`, via `requestAnimationFrame` + `scrollBy`) e continua
marcando quem passa sob o dedo — o `overflow:hidden` do modo pintura saiu (o `preventDefault` do
`touchmove` já segura a rolagem nativa; o hidden também travava o `scrollBy`). O ✕ da busca
ganhou `[hidden]{display:none}` (o `display:grid` da classe vencia o hidden do navegador).
O badge do chip virou **só cor + riscos** (o mini-badge dos times): escrever a patente comia o
nome do jogador — sobravam 4 letras. E o segurar-e-arrastar ficou menos "questão de timing":
espera de 180 → **150 ms**, tolerância de tremida de 12 → **20 px** (com 12, o polegar normal
cancelava o segurar), e a **linha inteira** (chip + luva + vãos) conta como área de pintura —
antes só o retângulo exato do chip marcava, e o arrasto pulava gente. O contador "12×" (rachas
que jogou) saiu do chip — a ORDEM por frequência fica (é o que acha a galera de sempre), o número
não precisava aparecer, e o espaço é do nome.
**Onde:** `.grid`/`.pchip`/`.gktog`/`.qwrap`/`.qclear`, `filterPlayers`/`limparBusca`,
`paintScroll`, `paintChipAt`, `presBadge`, `viewPresenca` (`index.html`) · conferido no
`visual.py` (tela 1, 360px) · [Fluxo do racha §1](../produto/fluxo-do-racha.md).

<a id="d-89"></a>
### D-89 · Menos densidade nos números: destaques recolhidos, V/E/D seco, duelos sem ruído, empate divide posição
**01/09/2026.** Quatro cortes de densidade, todos na direção "a tela responde uma pergunta":
**(1)** A aba Racha serve para iniciar racha; os destaques dos últimos 30 dias viraram um card
de UMA linha ("Destaques · últimos 30 dias · 3 rachas · 28 partidas ▾") que abre num toque
(`S.ui.destAberto`, lembrado) — e sem partidas no período o card nem aparece (antes ocupava a
tela explicando que não tinha nada). **(2)** Nas linhas de duelos e
parcerias, a barrinha V/E/D saiu — o "xVyEzD" ao lado já diz o mesmo (as três barras do HERÓI do
jogador ficam: primeiro tiramos as do herói por engano, o dono mandou voltar — a redundância era
nas linhas, não no painel). **(3)** Ainda em duelos e parcerias: a setinha ▲▼ por linha saiu
(o placar da linha conta a história); "Maior carrasco" e "Freguês" agora exigem,
além do mínimo de confrontos, **saldo de 3+** (2V×1D coroava freguês — ruído virando manchete;
a mesma régua vale para "Melhor dupla"); e os dois blocos ganharam a setinha de ordem dos
rankings (a lista lida do fim). **(4)** Em TODO ranking numerado, **empate no número divide a
mesma posição** (1, 2, 2, 4 — `posEmpate`): rankings de temporada (`rkBars`), +/− e times do
último racha, quem mais ganhou, melhores duplas.
**Descartado:** esconder os destaques atrás de uma aba (curiosidade boa quer um toque, não uma
navegação).
**Onde:** `statsBlock`/`toggleDestaques`, `.vednum`, `listaDuelo`/`carrasco`/`fregues`/`dupla`,
`posEmpate` e os cinco rankings numerados (`index.html`) · `scripts/test.py` (posEmpate) ·
[Stats](../produto/stats.md).

<a id="d-98"></a>
### D-98 · Montagem: times em duas colunas, um nome por linha
**02/09/2026.** No celular, os cartões de time empilhados com os nomes em chips soltos quebravam
em duas linhas por time e não cabiam quatro times na tela. Agora a montagem usa uma grade de
**duas colunas** (`.teamwrap.cols2`): cada time é um cartão vertical, um nome por linha (nome
longo corta com reticências), cabeçalho mais baixo. Toque e arraste continuam iguais. A
pré-partida (escalação por colunas) não muda.
O mesmo desenho vale para **quem está fora** na partida ao vivo e na pré-partida (`.foragrid`:
colunas por time de origem, um nome por linha) — os chips soltos com "TIME C" atrás do nome
quebravam em três linhas. E o **arrastar no toque** ganha a régua da presença (D-88): segurar
150 ms, 20 px de tolerância à tremida, e um `touchmove` não passivo que segura a rolagem
enquanto o arraste está ligado — `preventDefault` no `pointermove` não segura rolagem no toque,
então o navegador assumia o gesto, disparava `pointercancel` e o nome voltava no meio do caminho.
Ao vivo, o relógio cresce (58 px) e o placar encolhe na vertical; o botão **"Foi embora"** vira
alvo de arraste (`data-drop-zone="leave"`), com a mesma confirmação do toque.
**Descartado:** cartões na horizontal com rolagem lateral (esconde time); uma coluna com chips
menores (continuava quebrando); `touch-action:none` nos chips (impediria rolar a tela quando o
dedo começa em cima de um nome, que é quase sempre).
**Onde:** `viewTimes`/`timeCard`/`tpChip`, `viewJogo`/`viewProxima` (fora), CSS `.teamwrap.cols2`
e `.foragrid`, e os handlers de arraste (`pointerdown`/`touchmove`/`pointermove`) em
`index.html` · `scripts/visual.py` (telas 2, 3, 4) · [Fluxo do racha §2](../produto/fluxo-do-racha.md).

<a id="d-106"></a>
### D-106 · Sem emoji no botão de iniciar; bolinha vermelha para gol contra
**03/09/2026.** "▶ Iniciar racha" virou "Iniciar racha" — emoji no botão principal passa sensação
de amador. Na Stats, "Partida a partida" mostrava ⚽ por gol e 🙈 por gol contra; agora é uma
bolinha por gol e **a mesma bolinha, vermelha**, por gol contra (`.gball`/`.gball.own`), inclusive
no título "Gol contra" do resumo do racha. Os ⚽ de título (Artilheiro, Artilharia) ficaram por
enquanto.
**Onde:** `viewRacha` (botão), `ppRow` e o resumo em `index.html` · [Stats §2](../produto/stats.md).

<a id="d-107"></a>
### D-107 · Gol volta a ser ⚽ na "partida a partida"; gol contra é o mesmo ⚽, vermelho
**03/09/2026.** A bolinha em CSS da D-106 ficou pior que o emoji: o ⚽ já aparece na mesma tela
("⚽ 0,44 gols a cada 10 min") e a linha de cada partida ficava destoando. Voltou o ⚽ por gol
e o gol contra é **o mesmo ⚽ tingido de vermelho** por `filter` (grayscale → brightness .75 →
sepia → saturate → hue-rotate −45°), porque emoji não aceita `color`. O `brightness` antes do
`sepia` é o que faz o branco virar vermelho e não rosa; conferido em print no Chrome/Windows,
onde o ⚽ é azulado. Mantida a regra geral de não usar emoji em botão e indicador novo — a
exceção é o ⚽, que é a marca do gol no app inteiro.
**Descartado:** silhueta via `text-shadow` (vira um disco liso, igual à bolinha de CSS);
`mix-blend-mode: multiply` sobre círculo vermelho (borda do glifo varia por aparelho).
**Onde:** `.gball`/`.gball.own` em `index.html`, `ppRow` e o título "Gol contra" do resumo do
racha · [Stats §2](../produto/stats.md). Sem teste automático de cor; `layout.py` cobre a estrutura.
**Ajuste no mesmo dia:** a primeira versão saiu com 11px e `vertical-align:-1px` — pequena e
caindo abaixo da linha no celular, porque o glifo do emoji desce da linha de base de um jeito
diferente em cada aparelho. Agora é 14px (tamanho do placar ao lado) e a célula (`.gcell`) é
`inline-flex` centralizado, sem `vertical-align`.
**Segundo ajuste, mesmo dia:** o pedido era a parte **azul** da bola ficar vermelha, não a
branca. Trocado o tingimento (sepia) por `hue-rotate(135deg)`, que gira só o que tem cor e
preserva branco e preto. Como no Android/iPhone o ⚽ é preto e branco e o giro não faz nada,
e o celular é o que importa, entra um segundo passo: `url(#gcred)`, filtro SVG inline
(`feColorMatrix`) que manda preto para vermelho e deixa branco branco. Resultado: no celular a
bola fica branca com gomos vermelhos; no Windows, o azul vira vermelho. Descartado o `drop-shadow`
vermelho (halo borrado em 14px, e não pinta os gomos).

<a id="d-119"></a>
### D-119 · Sem o botão "Carregar o racha de sábado"
**04/09/2026.** A tela de ligas oferecia, para quem ainda não tinha liga, um botão que criava a
liga de exemplo "Racha de sábado" com 19 nomes. Era resto do protótipo: em uso real, alguém que
toca nele por curiosidade cria uma liga inteira de gente que não existe na conta dele. O botão
saiu. A ação `A.demo` continua no código **sem botão**: é a massa de dados de `smoke.py`,
`layout.py`, `visual.py` e `sync.py`, que a chamam direto.
**Descartado:** mover a montagem do exemplo para os scripts (quatro cópias do mesmo seed, ou um
prelúdio compartilhado só para isso); apagar o exemplo e reescrever os quatro scripts.
**Onde:** tela inicial (`renderHome`) e `A.demo` em `index.html` · [Deploy §3](../tecnico/deploy.md).

<a id="d-120"></a>
### D-120 · O cartão de opinião cabe na tela do celular
**04/09/2026.** O cartão de "Minhas opiniões" (nome, cinco patentes, "Não sei", anterior/próximo)
passava da tela num celular: as descrições de cada patente tinham duas frases e quebravam em três
ou quatro linhas no 360 px, a linha com as opiniões dos outros e a contagem "3 de 16 · faltam 13"
empurravam tudo para baixo, e a pessoa rolava para achar o Ferro e o "Não sei". Medido em Chrome
headless a 360 px: o cartão terminava a **633 px** do topo da folha, e a folha tem 88% da altura
da tela (563 px num celular de 640 px). Agora termina a **550 px**: descrição de **uma frase** por
patente (12 px; uma linha no computador, duas no celular), "Não sei — nunca vi jogar", opções de
44 px em vez de 56, avatar e nome menores, a contagem saiu da folha (o seletor Linha/Gol já mostra
quantas faltam; fica só "faltam N" ao lado do título e a barra de progresso) e a linha com **o que
os outros opinaram saiu do cartão** — fica na ficha; aqui a pergunta é a sua. A contagem de
opiniões recebidas na lista de baixo **fica** (é o que diz quem ainda precisa de opinião).
**Descartado:** cortar o "Não sei" ou a navegação; esconder a régua e deixar só o badge (a frase é o
que corrige o olhar do drible, D-90); folha em duas páginas.
**Onde:** `A.opSheet` (`SIGNIF`, cabeçalho, cartão) e CSS `.opcard`/`.opopt`/`.opbar`/`.opnav` em
`index.html` · medida: Chrome headless a 360 px (`scripts/visual.py` cobre a estrutura) ·
[Patentes §8](../produto/patentes.md).
**Ajuste no mesmo dia:** o Diamante deixou de ser "o melhor da quadra" (relativo: em todo racha
alguém é o melhor) e virou "muda o patamar do time sozinho" — é o que a patente garante. A dica
abaixo do cartão parou em "Pense no que o time ganha com a pessoa em quadra"; o "não só no drible.
Tocar de novo tira" saiu. E com **todas as opiniões dadas** a folha abre no "✓ todas dadas", não
no cartão da primeira pessoa da lista (`OPV.i = -1`): o cartão por padrão dava a sensação de que
ainda faltava opinar. Tocar num nome da lista continua abrindo o cartão dele.

<a id="d-131"></a>
### D-131 · Ajustes enxutos: só o que se mexe
**Quando:** 2026-09-07.
**O quê:** a tela de Ajustes perdeu todo texto que explicava o óbvio ou repetia a documentação:
"Quem tiver esse código entra", "Definido na criação…", o parágrafo inteiro de "Como o nível anda"
(K, calibração, D-94), as frases sob "Quem vê os níveis", sob os nomes dos níveis, sob Aparência,
sob "Trecho mínimo" e sob Dados. Os cartões foram agrupados: **Liga** (formato, quem vê, nomes dos
níveis), **Partida** (gols, minutos e trecho mínimo numa linha; os três interruptores), Contestação
numa linha, Aparência, arquivados, Dados. A tela do admin caiu de ~10 telas de rolagem para ~3.
**Por quê:** "a tela de ajustes tem muito texto que não devia estar lá". O que precisa de explicação
mora em `docs/produto/`, não na quadra (mesma régua de D-129: não explicar o óbvio).
**Onde:** `viewCfg`, `viewCfgBody` em `index.html` · `scripts/visual.py` (tela 7 passa a ser a do admin).

<a id="d-133"></a>
### D-133 · O placar é o cabeçalho da coluna do time
**Quando:** 2026-09-07.
**O quê:** na partida ao vivo e na próxima partida, cada lado é **uma coluna na cor do time**
(`.esc2 .col.team`, moldura e fundo tingidos por `--tc`): o bloco do placar (toque = gol) ou o nome com a
chance é o cabeçalho, e os jogadores vêm logo abaixo, dentro da mesma moldura. Some o placar solto
acima da escalação e o "VS" do meio (ele estreitava as colunas). A fila fica fora das molduras, no
mesmo cartão. O aviso de gol sem autor e a tirinha do autor ficam logo abaixo das colunas.
**Por quê:** "os jogadores em campo podem estar mais ligados ao seu time, como uma continuação de
TIME A e TIME B — fica claro quem está em campo e quem está fora".
*Ajuste no mesmo dia:* a moldura ficou sem fundo tingido (o chip do jogador misturado com a cor do
time ficava estranho) — só a borda e o cabeçalho levam a cor; e o cartão dos lados abriu mão do
respiro (`.card.lados`, 8px) para as colunas ficarem mais largas no celular.
**Onde:** `escCol` (`extra.cls`), `viewJogo` (`placar(s)` como `head`), `viewProxima` em `index.html` ·
`scripts/visual.py` (telas 3, 4 e 15).

<a id="d-137"></a>
### D-137 · Sem cabeçalho de liga nas telas; a liga mora em Ajustes
**Quando:** 2026-09-10.
**O quê:** some o cabeçalho fixo de 56 px (marca, nome da liga, "N jogadores · N rachas · N partidas" e
a seta para a lista de ligas) que ficava no topo de todas as abas. Cada aba começa pelo próprio
conteúdo — na partida ao vivo, pelo relógio. O que o cabeçalho trazia foi para o **primeiro cartão de
Ajustes** (`.ligahdr`): inicial da liga, nome, os mesmos números e o botão **Trocar de liga** (mesma
ação `home`). `--toph` virou 0 (a barra de seleção da presença gruda no topo de verdade).
**Por quê:** "o cabeçalho com o nome da liga em cima está ocupando muito espaço inútil em todas as
telas". Trocar de liga é raro; o nome da liga a pessoa sabe. Uma tela inteira de celular na quadra vale
mais que 56 px de identidade.
**Descartado:** encolher o cabeçalho (continua sendo uma faixa parada); mostrar só na aba Racha (a
inconsistência confunde mais que ajuda); pôr o "Trocar de liga" no rodapé de navegação (é ajuste, não
aba).
**Onde:** `drawApp`, `viewCfg`, CSS `.ligahdr`/`--toph` em `index.html` · [Fluxo §3](../produto/fluxo-do-racha.md)
· [Contas e permissões](../produto/contas-e-permissoes.md) · `scripts/smoke.py` (passo "D-137").

<a id="d-138"></a>
### D-138 · O autor do gol se escolhe na coluna do time que marcou
**Quando:** 2026-09-10.
**O quê:**
1. O bloco do placar diz sempre **"＋ gol"** na linha de baixo; a chance de vitória foi para a linha do
   nome ("Time A · 52%"). Antes a linha de baixo mostrava a chance, e só "toque = gol" quando não havia
   chance — o bloco não parecia um botão.
2. Depois do toque, **um clarão na cor do time cobre a tela por um instante** (`#golflash`, 0,85 s),
   o celular vibra três vezes e **a folha "GOL!" sobe por cima de tudo** (`golSheet`): cabeçalho na cor
   do time com "GOL!", nome, minuto e **o placar no momento do gol** (só os gols até ele), com o número
   que subiu **entre colchetes** — "[2] - 1" — para exaltar o gol mesmo numa correção retroativa (pop); os nomes do lado (goleiro incluído)
   como chips grandes; o seletor **do time / contra** (a lista passa para o outro lado); **sem autor**;
   e **↶ Não foi gol** (`delGoal`), que tira o gol — o caminho do toque sem querer. A página rola para
   o topo. Fechar a folha pelo fundo deixa o gol sem autor. **A folha some sozinha** em 8 s (12 s no
   contra), com uma barra que esvazia no topo do cabeçalho (`.golhdr .tempo`): o usuário apontou que,
   sem isso, marcar o autor "se torna obrigatório" — e o D-101 já dizia que nunca bloqueia. Enquanto está aberta, o delta do realtime
   espera, como qualquer folha (`ocupado()`).
3. O aviso "N gols sem autor — toque para marcar" e o toque no nome do card **Gols** abrem a mesma folha.
   A tirinha `#scorer`/`showScorer` abaixo das colunas deixou de existir.
*Ajuste no mesmo dia:* a primeira versão fazia a **própria coluna do time** virar a escolha do autor
(nomes verdes, outro lado apagado). Foi descartada: "fica meio confuso, porque é o mesmo lugar e a
mesma ação de trocar o jogador" — e o gol precisava de um efeito mais impactante, para ninguém marcar
sem perceber. Daí a folha por cima, o clarão e o "Não foi gol".
**Por quê:** "não está muito intuitivo marcar um gol e seu autor: dá a sensação que tem que clicar no
nome de alguém para marcar gol, e o autor do gol está aparecendo muito longe, lá embaixo". A tirinha
ficava abaixo das duas colunas inteiras — com 5 nomes por lado, longe do dedo que acabou de tocar o
placar. Os nomes que a tirinha repetia já estavam na tela, na coluna certa.
**Descartado:** escolha do autor na própria coluna do time (confunde com a substituição, ver acima);
tirinha flutuante sobre a coluna (tampa nomes); folha que não fecha sem escolher (bloqueia — D-101);
esconder o aviso de gol sem autor enquanto a folha está aberta (ela pode ser fechada sem escolher e o
aviso tem que continuar lá).
**Onde:** `golFlash`, `golSheet`, `viewJogo` (`placar(s)`), `A.goal`, `A.scorerSide`, `A.goalScorer`,
`A.delGoal`, CSS `.golflash`/`.golhdr` em `index.html` · [Fluxo §3](../produto/fluxo-do-racha.md) ·
`scripts/smoke.py` (passo "D-138") · `scripts/visual.py` (tela 17 "gol": a folha aberta).

<a id="d-139"></a>
### D-139 · Ajustes e Jogadores com menos tamanho: campo do tamanho do conteúdo
**Quando:** 2026-09-10.
**O quê:** em **Ajustes**, o formato ("5v5 · Várias curtas") deixa de ser título de 22 px e vira linha de
16 px (é informação fixa, não ação); o código de convite cai de 26 para 20 px; todos os campos do admin
(`.cfgc input`) ficam com 40 px de altura em vez de 48 — nomes dos níveis, gols, minutos, trecho,
contestações — e o botão "Ao atingir" acompanha. A fonte dos campos continua em 16 px, porque abaixo
disso o iPhone dá zoom ao focar. Em **Jogadores**, a linha da pessoa cai de 66 para ~57 px (nome 15 px,
respiro 9 px, meta mais colada) e o badge só de divisão encolhe (32 px, fonte 12) para pesar menos que o
nome: 15 nomes por tela em vez de 13.
**Por quê:** "a fonte na tela de ajustes não está desproporcionalmente grande?" e "e na tela de
jogadores?". O que desproporcionava era a caixa, não a letra: cinco campos de 48 px de largura total para
"Ferro", "Bronze"…, e um título display para o formato.
**Descartado:** fonte dos campos abaixo de 16 px (zoom no iOS); dois nomes de nível por linha (o campo
fica curto para "Diamante" com o ponto de cor); linhas de 48 px em Jogadores (o meta de duas informações
começa a apertar).
**Onde:** CSS `.cfgc`, `.rank`, `.rank .nm`, `.rank .meta`, `patDivOnly`, `viewCfg`, `viewCfgBody` em
`index.html` · `scripts/visual.py` (telas 5 e 7).

<a id="d-167"></a>
### D-167 · A aba Racha fora do dia é só a chamada: saem "Próximo passo" e "Destaques · últimos 30 dias"
**Quando:** 2026-09-14.
**O quê:** fora do racha, a aba Racha mostra apenas **Quem é você nesta liga?** (quando falta perfil)
e **Próximo racha** (D-165). O cartão "Próximo passo · Começar um racha" e o cartão recolhido
"Destaques · últimos 30 dias" (D-89) saíram, com o CSS do pódio (`.dest`). O motor `destaques()`
fica (testado; alimenta o que voltar a precisar dele).
**Por quê:** "Iniciar racha" já mora na barra — o cartão explicava o óbvio; e com a chamada no topo,
os destaques viravam um terceiro assunto numa tela que é sobre o próximo racha. Números moram em Stats.
**Descartado:** manter os destaques recolhidos abaixo da chamada (ninguém abria; a linha só ocupava).
**Onde:** `viewRacha` em `index.html` · `scripts/visual.py` (tela 10 removida) ·
[Confirmação de presença §2](../produto/confirmacao-de-presenca.md) · [Stats §3](../produto/stats.md).

<a id="d-168"></a>
### D-168 · Lista da chamada mais densa: chips de 32 px, número à esquerda, badge da patente à direita
**Quando:** 2026-09-14.
**O quê:** os nomes das listas Linha e Gol passam a chips baixos (`.pchip.cham`, 32 px, folga de 4 px,
nome em 12,5 px) em duas colunas, com o número da vez à esquerda e, à direita, o **badge compacto da
patente** do papel daquela lista (cor + riscos, o mesmo da presença, D-88; some com os níveis
fechados). O "por mauro" saiu do chip e foi para a folha do nome ("confirmado por mauro").
**Por quê:** 14 nomes mais os goleiros e a espera não cabiam numa tela com chips de 42 px; e o nível
é a informação que a galera olha na lista ("quem vem hoje?"). O nome de quem confirmou é assunto de
quem lança, e a folha é dele.
**Descartado:** três colunas (não cabe nome + badge em 360 px); escrever o nome da patente (D-88).
**Onde:** `chamadaCard` (chip/lista) e `A.chamadaChip` em `index.html`; CSS `.grid.cham`, `.pchip.cham` ·
`scripts/smoke.py` (badge no chip, "confirmado por" na folha) · `scripts/visual.py` tela 22 ·
[Confirmação de presença §2](../produto/confirmacao-de-presenca.md).

<a id="d-169"></a>
### D-169 · Gol antes da linha; confirmados na frente da grade de presença; Ajustes sem cards colados
**Quando:** 2026-09-14.
**O quê:** (1) no cartão da chamada, no contador e no texto para o grupo, a lista do **Gol vem antes
da Linha**. (2) **Iniciar racha** com a lista aberta guarda a chamada mesmo fora do dia: a grade de
presença põe **quem confirmou na frente** (marcados, depois os de dentro, depois a espera, depois o
resto); a marcação automática continua só no dia. (3) Em Ajustes, o embrulho `.cfgc` dos ajustes do
admin não é card, e o `.card+.card` olha o DOM: o primeiro card de dentro e o card seguinte ao
embrulho ganham os mesmos 10 px (`.card+.cfgc>.card:first-child,.cfgc+.card`) — o código de
convite colava na Liga e o último card no Tamanho da liga.
**Por quê:** o gol é a lista curta e a que decide se o racha fecha — é a primeira coisa que se olha.
Na presença, quem confirmou é quem se procura primeiro. Os cards colados eram um bug de seletor.
**Onde:** `chamadaCard`, `textoChamada`, `A.startRacha`, `viewPresenca` (ordem), CSS `.cfgc` em
`index.html` · `scripts/test.py` [20] · `scripts/smoke.py` (ordem das listas; grade fora do dia) ·
`scripts/visual.py` telas 7 e 22.

<a id="d-173"></a>
### D-173 · Guia de interface: tamanhos, o que cabe na tela e a ordem de cada tela, num documento só
**Quando:** 2026-09-14.
**O quê:** [`docs/produto/interface.md`](../produto/interface.md) reúne o que já valia espalhado por
decisões e CSS: faixas fixas (navegação 60 px, barra de ação 54 px), tamanhos de botão, campo, chip,
linha e placar, o que cabe numa tela de 360 × 780 por tela, a ordem de cima para baixo de cada tela,
nove regras para tela nova e uma lista de sugestões ainda não feitas. Cor, fonte e acabamento ficam
fora de propósito. Toda mudança de layout atualiza esse guia no mesmo commit (regra em `CLAUDE.md`).
**Por quê:** UX é o requisito mais importante do produto (RNF-01) e o padrão de layout só existia
como jurisprudência — quem desenhasse uma tela nova tinha que inferir do CSS. Cosmético não decide
uso; tamanho, densidade e ordem decidem.
**Descartado:** guia de estilo com paleta e tipografia (não muda como se usa); prints versionados
no repositório (o `visual.py` gera em segundos).
**Onde:** [Interface](../produto/interface.md) · `docs/README.md` · `CLAUDE.md`.

<a id="d-174"></a>
### D-174 · Três pequenas do guia: "N de N confirmados" na presença, "Sem racha marcado", folha de leitura na chamada
**Quando:** 2026-09-14.
**O quê:** (1) a linha de dica da grade de presença ganha "· 12 de 14 confirmados" (quantos dos que
estavam dentro da chamada já estão marcados), atualizada no lugar como o contador. (2) A aba Racha
sem racha, sem chamada e sem "quem é você" mostra "Sem racha marcado" em vez de tela em branco.
(3) O jogador comum, ao tocar num nome da chamada que não é o dele, abre a folha só de leitura:
posição e linha do tempo, sem Tirar/Passar.
**Por quê:** as três estavam na lista de sugestões do guia de interface (D-173) e custam pouco:
uma diz de cara quem falta, outra evita cara de tela quebrada, a terceira dá ao jogador a mesma
informação que quem lança já via.
**Onde:** `confTxt`, `confDentro`, `presCount`, `viewPresenca`, `viewRacha`, `A.chamadaChip` em
`index.html` · `scripts/smoke.py` · [Interface §4 e §6](../produto/interface.md) ·
[Confirmação de presença §4 e §6](../produto/confirmacao-de-presenca.md).

<a id="d-175"></a>
### D-175 · Escada de Jogadores em uma linha por pessoa: sem V/E/D, 44 px, 17 nomes por tela
**Quando:** 2026-09-14.
**O quê:** a linha da escada perde a segunda linha de meta. Fica: badge da divisão, nome (com 🧤 e a
marca de papel quando couber) e, à direita, só o que muda a leitura — "⏳ 3/15" enquanto calibra e o
Elo cru para o admin — mais a seta. O calibrando é só o número ("⏳ 3/15", `calNum`; a palavra
"partidas" fica no title e na nota de rodapé), para o nome nunca abreviar em 360 px. Altura de 52
para 44 px (`.rank.um`); de 15 para 17 nomes numa tela de 360 × 780. Nome em 14 px e badge de
28 px (riscos de 9 px): um ponto menores que no resto do app, porque aqui são 17 por tela. "Sem nível ainda" segue o mesmo desenho, com a contagem à direita.
**Por quê:** o V/E/D ao lado do nome era contabilidade numa tela que é identidade (princípio 1): a
escada diz quem está em que nível, e a campanha mora na ficha e em Stats. Menos texto por linha,
mais nomes por tela, e a leitura por seção (Ferro, Bronze…) fica limpa.
**Descartado:** badge compacto de cor + riscos no lugar do badge de divisão (a seção já diz a
patente; o badge de divisão "I/II/III" já é pequeno e continua alinhado com a ficha); duas colunas
(nome de 15 px não cabe com badge em 180 px).
**Onde:** `viewEscada`, CSS `.rank.um`, `.rank .lado` em `index.html` · `scripts/smoke.py` ·
[Interface §2 a §4](../produto/interface.md) · [Patentes §1](../produto/patentes.md).

<a id="d-185"></a>
### D-185 · Filtro de Stats fixo no topo; os títulos deixam de repetir o período
**Quando:** 2026-09-14.
**O quê:** `.sfilt` (Jogador/Racha, período, setas ‹ ›, Linha/Gol) é `position:sticky` no topo da
aba Stats, com o fundo da página, e as setas de período e o Linha/Gol dividem a mesma linha
(`.linha2`) para não passar de três linhas (≈124 px). Com o filtro sempre à vista, saiu o período
dos títulos: "Você · em 2026" → "Você", "Posição nos rankings em 2026", "Partida a partida · em
2026", "O racha em 2026", "Rankings em 2026", "Níveis desde sempre" ficam só com o nome. `rotPer`
continua nas folhas (duelo, ranking aberto), que cobrem o filtro.
**Por quê:** trocar o período é a ação mais frequente de Stats e acontecia lá em cima depois de
rolar; e com o filtro à vista, o "em 2026" em seis títulos era a mesma informação sete vezes.
**Descartado:** fixar só a linha do período (o Jogador/Racha muda a página inteira e é tão usado
quanto); recolher o filtro numa linha ao rolar (mais código para ganhar 40 px).
**Onde:** `viewStats`, CSS `.sfilt`, `.linha2` em `index.html` · `scripts/smoke.py` ·
[Interface §1 e §4](../produto/interface.md) · [Stats §1](../produto/stats.md).

<a id="d-186"></a>
### D-186 · Textos de ajuda parados saem de sete telas
**Quando:** 2026-09-14.
**O quê:** removidos: "Toque em quem chegou · 🧤 marca goleiro" (presença; ficam só os contadores
"3 no gol · 12 de 14 confirmados"), as duas frases da montagem ("4 de linha + goleiro do rodízio
por time. Os dois primeiros começam…" e "Não são de time nenhum…"), "Todo mundo em quadra" (fila
vazia), "toque no nome para corrigir o autor" (card Gols da partida), "Para corrigir gols… use a
aba Jogos" (partidas de hoje), "N jogadores com nível… toque para abrir a escada" e os subtítulos
"divisões ganhas/perdidas no período" (painel), "Pense no que o time ganha com a pessoa em quadra"
e "— toque para ir" (minhas opiniões), "Toque no seu nome." (quem é você). O `rkSec` continua
aceitando `hint` para os rankings com piso ("mín. N de M rachas"), que é informação, não ajuda.
**Por quê:** a maioria usa no celular e cada linha dessas custa uma linha de nomes; quem já usou
uma vez não lê, e quem nunca usou descobre tocando (o chip é um botão, a barra da escada é um
botão). A regra 3 do guia já dizia isso; a tela não cumpria.
**Descartado:** esconder depois do primeiro uso (estado a mais para uma linha de texto); mover para
um "?" (ninguém abre).
**Onde:** `viewPresenca`, `viewTimes`, `golsCard`, `cardPartidasHoje`, painel (`Níveis`, `rkSec`),
`opSheet`, `quemSouCard` em `index.html` · `scripts/smoke.py` (regex dos textos) ·
[Interface §5, regra 3](../produto/interface.md).

<a id="d-187"></a>
### D-187 · Painel de Stats sem os títulos "O racha", "Níveis" e "Rankings"
**Quando:** 2026-09-14.
**O quê:** os três cards do painel (aba Racha de Stats) perdem o título: os tiles já têm rótulo
("gols por partida", "subiram", "caíram"), a barra de níveis tem a legenda das divisões, e cada
ranking tem o próprio título ("Quem mais ganhou", "Artilheiros"). Saiu também o "toque para abrir"
do card Racha a racha / Mês a mês / Ano a ano (a linha é um botão, D-186).
**Por quê:** com o filtro fixo (D-185) e sem o período nos títulos, "O racha" e "Rankings" viraram
uma palavra em cima de um conteúdo que se explica; cada uma custava uma linha no celular.
**Descartado:** título só no primeiro card (inconsistente); juntar os três cards num só (a rolagem
por card ajuda a achar o ranking).
**Onde:** `viewStats` (`cardNiveis`, `cardsRacha`, card dos rankings) em `index.html` ·
`scripts/smoke.py` · [Stats §2](../produto/stats.md).

<a id="d-189"></a>
### D-189 · Ajustes em linhas: rótulo à esquerda, controle à direita
**Quando:** 2026-09-15.
**O quê:** a tela de Ajustes passa a ter **uma gramática só**: cada ajuste é uma linha `.trow` (a
mesma da ficha) — rótulo com nota pequena embaixo, e o controle à direita. Sim/não vira o
**interruptor** `.sw` (no lugar dos botões "Sim"/"Não"); número vira um **campo curto** de 74 px,
centrado, na fonte de placar (`.cfgn`, sem as setinhas do navegador); hora, um campo na largura
dela (`.cfgt`); escolha entre 2 ou 3 vira o **segmentado** `.seg` de largura inteira, numa linha
própria (quem vê os níveis, ao atingir as contestações, aparência). A liga e o código de convite
moram num card só (o código em 26 px espaçado, com *Enviar link* / *Novo* ao lado). Os cinco nomes
dos níveis ficam numa lista com a cor de cada um. A chamada perde as duas linhas de campos lado a
lado ("Vagas", "A lista abre") em favor de quatro linhas simples. O card "Liga" (que mostrava o
formato) virou "Níveis"; o formato foi para o título do card Partida. Quem não é admin vê linhas
só de leitura em vez dos controles. A trilha do interruptor continua 46 × 28, mas ganhou uma borda
transparente de 3 px: área de toque 52 × 34, acima dos 32 px que `visual.py` exige.
**Por quê:** "o visual da página de ajustes pode melhorar muito": eram três estilos de controle
(botões pri/ghost em par, campos com rótulo em cima em fileiras de três, botão de alternar) com
margens diferentes em cada card. Uma linha por ajuste é o padrão que qualquer pessoa reconhece
(ajustes do celular) e alinha todos os controles numa coluna à direita.
**Descartado:** cards recolhíveis para Chamada e Partida (sugestão 3 do guia): a tela do admin com
dois dias de chamada tem ~3 telas de rolagem, e um estado a mais de abrir/fechar não pagava; fica
em aberto. Interruptor de 32 px de altura (mudaria a trilha em toda folha).
**Onde:** `viewCfg`, `viewCfgBody`, `cfgChamadaCard`; CSS `.card.cfg`, `.cfgn`, `.cfgt`,
`.patnames`, `.sw` em `index.html` · `scripts/smoke.py` (passos "D-165" e "D-188") ·
`scripts/visual.py` (tela 7) · [Interface §3–4](../produto/interface.md).

<a id="d-204"></a>
### D-204 · Lista de ligas com o topo de volta e o selo "ao vivo" em linha própria
**Quando:** 2026-09-21.
**O quê:** a lista de ligas (e as telas de erro e de setup, que usam o mesmo `.hdr`) volta a ter um
topo de 56 px com a marca, "Raxa" e "Níveis de quadra", e 4 px de folga até o primeiro cartão. No
cartão da liga, o selo "● ao vivo" / "● montando" sai da linha dos números e ganha uma linha própria.
**Por quê:** "a página inicial onde a gente escolhe qual liga abrir está com o visual um pouco
bugado". D-137 zerou `--toph` para as telas da liga, mas `.hdr` media a altura por essa variável e
ficou com 0 px: a marca e o "Raxa" ficavam esmagados atrás do primeiro cartão. E em 360 px
"19 jogadores · 0 rachas · 0 partidas · ● ao vivo" não cabe: quebrava no meio, com um "·" solto.
**Descartado:** reaproveitar `--toph` (é das telas da liga, onde a barra de seleção gruda no topo de
verdade); tirar o topo da lista também (sem liga aberta, a tela precisa dizer que app é este);
segurar o selo com a última palavra (`nowrap`) — o "0 partidas" ainda descia sozinho.
**Onde:** CSS `.hdr` e `renderHome` em `index.html` · `scripts/visual.py` (tela 0, só o estado
vazio) · [Interface §1](../produto/interface.md).

<a id="d-205"></a>
### D-205 · O seu nível em cada liga, na lista de ligas
**Quando:** 2026-09-21.
**O quê:** cada cartão da lista de ligas mostra o nível do perfil vinculado a você naquela liga:
o badge da patente (`patBadge`) na função do cadastro (goleiro lê a escada de gol, o resto a de
linha), ou "⏳ 3/15" com a contagem enquanto calibra. Nada aparece sem perfil vinculado, nem quando
a liga deixa os níveis só para o admin (`vePat`). Vai numa linha própria abaixo dos números, junto
do selo ao vivo; a linha só existe quando tem algo a dizer.
**Por quê:** "o usuário logado ver o rank dele em cada liga na página inicial também é
interessante". O nível é a identidade do app; quem joga em duas ligas quer ver de relance onde
está em cada uma, sem abrir.
**Descartado:** badge à direita do cartão, antes da seta (em 360 px espremia "N jogadores · N
rachas · N partidas" em duas linhas); posição numérica na escada (a escada não numera — a divisão
com histerese é o rótulo público, D-57/D-80); ler a função pelo tempo jogado (`papelJogador`
precisa das estatísticas do período; o cadastro basta para um cartão).
**Onde:** `meuNivelHome` e `renderHome` em `index.html` · `scripts/smoke.py` (passo "D-205") ·
[Patentes](../produto/patentes.md) · [Interface §1](../produto/interface.md).

<a id="d-215"></a>
### D-215 · Revisão de UX das telas: ficha grava no toque, "Ver números", resumo para o grupo, toast no topo com folha aberta
**Quando:** 2026-09-24.
**O quê:** uma passada por todas as telas (prints do `visual.py`) e o que saiu dela:
- **Stats sem "NaN":** na primeira vez na aba (sem período guardado) `statsPeriodo` devolvia a
  string `'ano'` e a linha ‹ › escrevia "NaN". Agora vale o ano atual.
- **Toast com folha aberta desce do topo:** embaixo ele tapava os nomes da folha GOL! (o autor)
  justo na hora de tocar neles. Regra de CSS `.sheet.on~.toast`.
- **"Ver números de X ›" na ficha:** tocar num nome (escada, ranking, craque) abre a ficha, e a
  ficha não levava aos números da pessoa — a aba Stats só se alcançava por "Trocar". O botão abre
  Stats → Jogador já nela.
- **Compartilhar no resumo do fim:** o resumo "é o que vai para o grupo", mas só tinha Fechar.
  Agora Compartilhar | Fechar; o texto (liga, data, números, times, artilheiros, quem mais ganhou,
  quem subiu/caiu) sai da mesma conta da folha (`RESUMO_TXT`) e vai pelo compartilhar do celular
  (ou copiado).
- **A ficha grava no toque:** "Costuma ir ao gol", permissão e conta valem na hora; nome e
  descrição ao sair do campo. O par Cancelar/Salvar no meio da folha saiu. Só pergunta antes o
  que tira poder sem volta: deixar de ser admin você mesmo, desvincular a conta de outra pessoa.
  Se a checagem recusa (nome repetido, liga sem admin), a folha volta ao que está gravado.
- **"Minhas opiniões" de quem ainda não vale (Jogador)** sai do topo da aba Jogadores e vai para
  o fim, depois da escada: era um pedido de 18 ações sem efeito no lugar mais nobre da aba.
- **Ajustes · Níveis:** os cinco nomes das patentes ficam recolhidos numa linha
  ("Ferro · Bronze · … ›", toca e abre). Mudam uma vez na vida e empurravam a Confirmação de
  presença para fora da primeira dobra.
- Menores: a lista de ligas sem nome de conta não escreve mais "Conectado como —"; o time que
  fica com o goleiro diz "fica com o 🧤" em vez de "fica · 🧤 fica".
**Por quê:** "revise cada página e cada fluxo de navegação — existem ganhos claros de UX?". São
os que tinham defeito visível ou caminho faltando; nenhum muda regra de produto.
**Descartado:** folha de ficha em duas (ver × editar) — o toque que grava resolve sem folha nova;
esconder "Minhas opiniões" de vez para Jogador (ele pode opinar antes de virar Lançador, D-121);
recolher o card inteiro da Confirmação (o admin mexe nele toda semana).
**Onde:** `statsPeriodo`, CSS `.toast`, `pSheet`/`pdSave`/`pStats`, `resumoRacha`/`resumoShare`,
`viewRanking` (ordem do `opCard`), `viewCfg` (`cfgNomes`), `renderHome` em `index.html` ·
`scripts/smoke.py` (ficha grava no toque e "Ver números"; resumo compartilhável; Stats sem NaN) ·
[Interface](../produto/interface.md) · [Fluxo do racha §4](../produto/fluxo-do-racha.md) ·
[Contas §7](../produto/contas-e-permissoes.md).

<a id="d-218"></a>
### D-218 · "Trocar lado": a tela espelha a quadra
**Quando:** 2026-09-24.
**O quê:** o cabeçalho da pré-partida ("Próxima partida") ganha o botão **⇄ Trocar lado**. Ele
inverte a ordem das duas colunas na tela, na pré-partida e na partida ao vivo, até ser tocado de
novo. É só espelho: lado 0/1, quem fica (D-71), goleiros, fila, trechos e placar não mudam. A
escolha é **do aparelho**, por liga (`S.ui.espelho`), porque depende de onde está quem segura o
celular; ela não sobe para o servidor e dois celulares podem estar virados cada um para um lado.
**Por quê:** "deixar os times do lado certo pode ajudar a marcar quem está jogando onde". Com o
time da esquerda da tela jogando no gol da direita, cada gol e cada troca pedem uma tradução
de cabeça.
**Descartado:** trocar os lados de verdade no estado do racha (`nextPair` ao contrário) — mexe no
goleiro que fica, no "fica" do vencedor e na regra de lado (D-71), e trocaria a tela do outro
celular também; botão na partida ao vivo (o lado se acerta antes do apito; a escolha vale para a
partida inteira).
**Onde:** `espelho`, `trocaLado`, CSS `.esc2.inv`/`.foragrid.inv`, `viewProxima`, `viewJogo` em
`index.html` · `scripts/smoke.py` (passo "D-218") · `scripts/visual.py` (tela 30) ·
[Fluxo do racha §3](../produto/fluxo-do-racha.md) · [Interface §4](../produto/interface.md).

<a id="d-235"></a>
### D-235 · Leitura no sol: contraste medido, borda onde se toca, título na fonte do placar
**Quando:** 2026-12-14.
**O quê:** passada de contraste nos dois temas, sem trocar a identidade (quadra ao sol, coletes,
Big Shoulders Display + Archivo). Tokens: fundo `#DCE4D0` (o card branco descola, 1,3:1), tinta
`#0B1A12`, `--mute` `#46564C` (7,8:1 no card, 6,0:1 no fundo), `--mute2` `#56655C` (6,2:1 / 4,7:1),
verde `#17703A`, vermelho `#B42318`, ouro `#8A5E00`, e um token novo, `--edge` (`#7F8C83`; escuro
`#6E7D73`), o contorno de 3:1 de campo e botão secundário. Escuro: `--mute` `#AAB9AF` (8,4:1),
`--mute2` `#8A998F` (5,7:1) e coletes verde/vermelho/azul fechados (`#17803F`, `#D03A22`,
`#2A62CF`) para o nome branco passar de 4,5:1. Hierarquia: botão principal em tinta cheia;
secundário com fundo do card e contorno de 1,5 px; o raro vira texto (`.btn.quiet`). Cards com
borda fina no lugar da sombra quase invisível, raio 16 px. Chips de lista com borda; presença
marcada com borda verde de 2 px e nome em negrito. Títulos de seção (`.k`, `.k2`) na fonte do
placar, 15 px, em tinta cheia; unidades de número (tiles, ritmo, rankings) em texto normal de
11,5 px com a 1ª maiúscula; nada abaixo de 11 px. Aba ativa da navegação vira bloco de tinta.
Na coluna do time, o nome fica à esquerda e não passa mais por baixo do "−" em 360 px.
**Por quê:** medição antes da mudança: `--mute2` dava 2,3–2,9:1 no claro e 3,5:1 no escuro
(reprova AA); `--mute` sobre o fundo da página, 4,6:1; nome branco no colete verde escuro, 3,3:1;
botão, chip e campo eram cinza sobre branco a 1,1:1 — no sol não se via onde um botão terminava,
e o campo de texto não tinha borda nenhuma. Os rótulos de 11 px maiúsculos e cinza, iguais para
título e para unidade, apagavam a hierarquia: tudo pesava o mesmo.
**Descartado:** trocar a paleta ou as fontes (a identidade funciona; o problema era de contraste
e de peso); contorno de 3:1 em todo chip (pesado demais numa grade de 18 nomes — chip leva borda
leve, campo e botão a de 3:1); a barra fina em cima da aba ativa (some no sol).
**Onde:** `index.html` (`:root`, `:root[data-theme="escuro"]` e o bloco "Leitura no sol (D-235)"
no fim do `<style>`) · [Interface §2 e regra 10](../produto/interface.md) · `scripts/visual.py`
(sem sobreposição nem estouro em 360/500 px) · contraste medido à mão (sem teste automático).

<a id="d-236"></a>
### D-236 · Partida ao vivo: o gol no nome, o ↩ diz o que desfaz, o raro fica pequeno
**Quando:** 2026-12-14.
**O quê:** três mudanças na tela onde se registra tudo. (1) Na partida ao vivo, o chip de cada
jogador (em quadra e na fila) mostra os **gols desta partida** — ⚽ por gol, ⚽ vermelho no gol
contra (D-107), e de 4 em diante ⚽ e o número — e **não mostra o nível**. (2) O ↩ da barra
escreve o lance que desfaz (`Gol Igor`, `Contra Igor`, `Troca Mauro`, `Entra X`, `Sai X`,
`Gol: X`, `Pausa`, `Retomada`) e só aparece quando a partida tem lance; o toast diz "Desfeito:
…". (3) `＋ Chegou` e `Foi embora` viram dois botões de 46 px lado a lado; **Refazer times** desce
para um texto sublinhado à direita.
**Por quê:** foco em quão fácil é registrar e conferir. O gol marcado ia para a lista "Gols", lá
embaixo, atrás da barra do Fim — quem marcou não via o que entrou. O ↩ era um ícone mudo, e numa
partida sem lance ele oferecia apagar a anterior. O nível (o badge "I" cinza em 18 nomes) não
serve para marcar gol nem trocar alguém e era o maior ruído da tela; no lugar dele entra a
informação da partida, então o chip não fica vazio. Refazer times é raro e mexe em tudo, e tinha
o mesmo peso de Chegou e Foi embora.
**Descartado:** lista de gols dentro de cada coluna, sob o placar (aperta 146 px de coluna e
repete o que o ⚽ no nome já diz); número de posição na fila no lugar do nível (o corte "entram no
próximo" já diz o que importa — D-129); menu "⋯" só para o Refazer times (um alvo a mais para uma
ação só).
**Onde:** `golsNoNome`, `lanceTxt`, `escCol` (`extra.noDot`, `extra.gols`), `viewJogo`, `barFor`
(o ↩), `A.undo` (toast), CSS `.pg`, `.acts2`, `.actsq`, `.btn.quiet`, `.bar .btn.undo` em
`index.html` · [Fluxo do racha](../produto/fluxo-do-racha.md) · [Interface §4 e regra 11](../produto/interface.md)
· `scripts/smoke.py` cobre o desfazer (pela ação, sem depender do botão); a tela entra no
`scripts/visual.py` (tela 3).
