# Interface — o que cabe na tela, em que ordem, e do que tamanho

> Parte da documentação do Raxa — índice em [docs/README.md](../README.md).
> Este guia é sobre **uso**: tamanhos, o que cabe numa tela de celular, a ordem das coisas e as
> regras para desenhar uma tela nova. Cor, fonte e acabamento ficam no CSS e nas decisões de
> [interface](../decisoes/interface.md); não são assunto aqui. O comportamento de cada tela está
> em [Fluxo do racha](fluxo-do-racha.md), [Confirmação de presença](confirmacao-de-presenca.md),
> [Stats](stats.md) e [Contas](contas-e-permissoes.md).
>
> **Referência de tamanho:** celular estreito de **360 × 780 px** (o pior caso que o app suporta) e
> celular comum de **390 × 844**. O `scripts/visual.py` confere as telas em 360 e 500 px e salva os
> prints em `scripts/.tmp/shots/` — são a referência visual de cada tela.

## 1. A tela: o que é fixo e o que rola

De baixo para cima, o que não sai do lugar:

| Faixa | Altura | O que é |
|---|---|---|
| **Navegação** (5 abas: Racha · Stats · Jogadores · Jogos · Ajustes) | 60 px + área segura do iPhone | Fixa embaixo, onde o polegar chega. Ícone em cima, rótulo de 12,5 px embaixo; **a aba ativa é um bloco em tinta cheia** (D-235). Ponto vermelho na aba Racha = racha ao vivo; ponto verde em Jogadores = opiniões pendentes. |
| **Barra de ação** (só quando há ação principal) | 54 px de botão + 10 px de folga em cima e embaixo | Logo acima da navegação. É onde vive a **ação primária** da tela: Iniciar racha, Montar times (N), Começar racha, Começar partida, Fim · placar, Encerrar racha. No máximo **dois botões** lado a lado (secundário à esquerda, primário à direita) mais, na partida, o ↩ de 62 px. |
| **Conteúdo** | o resto, rolável | Cards de 14 px de padding e 10 px entre eles, largura total até 640 px (no computador o app é uma coluna centrada). Folga de 12 px nas laterais. |
| **Filtro de Stats** (só na aba Stats) | 36 px por seletor + 6 px entre eles: 2 a 3 linhas (Jogador/Racha, período, e setas ‹ › com Linha/Gol na mesma linha) | Fixo no topo da aba enquanto o conteúdo rola (D-185). Por isso nenhum título repete o período: "Rankings", não "Rankings em 2026". |

Não existe cabeçalho fixo em cima: o nome da liga mora em Ajustes (D-137). O primeiro pixel da
tela é conteúdo. A exceção é a **lista de ligas** (e as telas de erro e de setup, que não têm
liga): ali fica um topo de 56 px com a marca, "Raxa" e "Níveis de quadra", com 4 px de folga até
o primeiro cartão (D-204). Cada liga é um cartão: inicial em bloco, nome em uma linha (reticências
se não cabe), "N jogadores · N rachas · N partidas" e, abaixo, uma linha com **o seu nível
naquela liga** (badge da patente do perfil vinculado a você, ou "⏳ 3/15" enquanto calibra; nada
se não há perfil vinculado ou a liga fecha os níveis, D-205) e, se o racha está rolando, o selo
"● ao vivo" / "● montando". Essa linha só existe quando tem algo a dizer — em 360 px nem o selo nem o
badge cabem ao lado dos números (D-204).

**Sobre o conteúdo, quando preciso:**

- **Folha** (sheet): sobe de baixo, até **88 % da altura**, com a alça de 40 px em cima; é onde
  ficam ações secundárias e formulários (ficha do jogador, novo jogador, autor do gol, vagas, quem sou).
  Fecha tocando fora, na alça ou em Cancelar.
- **Toast**: 1 linha, 84 px acima da navegação, some sozinho. É o único "feedback" escrito do app.
  Com uma folha aberta ele aparece **no topo**, para não tapar os nomes da folha (D-215).

## 2. Tamanhos que valem em toda tela

| Elemento | Tamanho | Regra |
|---|---|---|
| Botão da barra de ação | 54 px de altura, fonte 17 px | uma ação = um toque; o rótulo diz o resultado ("Fim · Empate 1-1", "Montar times (14)") |
| Botão normal (`.btn`) | 48 px | primário (tinta cheia) ou secundário (`ghost`: fundo do card com **contorno de 1,5 px** em `--edge`, 3:1 — D-235); o raro e perigoso pode ser só texto sublinhado (`.btn.quiet`, ex.: Refazer times) |
| Botão pequeno (`.btn.sm`) | 38 px, fonte 13,5 px | dentro de cards e folhas; nunca é a ação principal da tela |
| Campo de texto | 48 px; nos Ajustes 40 px | fonte **16 px** sempre (abaixo disso o iPhone dá zoom ao focar) |
| Chip de nome (presença, quem sou) | 42 px, 2 colunas, 6 px de folga | nome em 13 px com reticências; badge compacto à direita; 🧤 de 38 × 42 ao lado |
| Chip da chamada | 32 px, 2 colunas, 4 px de folga | número à esquerda, badge à direita (D-168) |
| Linha da escada (Jogadores) | **44 px**, uma linha só | badge de divisão de 28 px, nome 14 px e, à direita, só o que muda: "⏳ 3/15" calibrando e o Elo do admin; seta › (D-175) |
| Linha de lista (ranking, contas) | 52 px | nome 15 px + uma linha de meta em 11 px; seta › à direita |
| Linha de racha (aba Jogos) | 60 px | data, jogadores, partidas, gols; faixa verde à esquerda quando "VOCÊ" jogou |
| Placar na partida | numeral 52 a 76 px (14 % da largura), bloco de 96 a 148 px | o bloco inteiro é o botão de gol |
| Título de seção (`.k`, `.k2`) | **15 px na fonte do placar**, maiúsculo, em tinta cheia (D-235) | em cima de cada bloco, sem texto de ajuda embaixo; dentro de campo (`label.f`) é texto de 12 px apagado |
| Unidade de número (tiles, rankings, ritmo) | 11,5 px, texto normal, só a 1ª letra maiúscula | "Partidas", "Gols do gol" — o número é o grande, a unidade não grita |
| Texto mínimo | **11 px** | nada abaixo disso; metadado de linha em 12,5 px |
| Segmentado (`.seg`) | 36 px | filtros de Stats e Linha/Gol |
| Interruptor (`.sw`) | trilha 46 × 28 px; área de toque 52 × 34 px (borda transparente) | só em folhas e Ajustes |
| Alvo de toque mínimo | **32 px** de altura (medido pelo `visual.py`) | 44 px para tudo que é da quadra (gol, presença, fim) |

## 3. O que cabe numa tela de 360 × 780

Descontando navegação (60) e barra de ação (74), sobram **~645 px** de conteúdo quando há barra e
**~720 px** quando não há. Contas de referência (a partir dos prints):

| Tela | O que cabe sem rolar |
|---|---|
| Presença | cabeçalho + busca + **14 chips** (7 linhas de 42 px em 2 colunas) — a galera de sempre |
| Chamada (aba Racha fora do dia) | data + o meu estado + Gol (2 + espera) + Linha (12) + espera + "Confirmar alguém" |
| Quem é você | rótulo + busca + **18 nomes** (9 linhas) + "criar meu jogador" |
| Montagem | cabeçalho com 2/3/4 times e Equilibrar + goleiros + **2 times de 4 lado a lado** por dobra; 4 times pedem uma rolagem |
| Partida ao vivo | relógio + 2 colunas (placar + goleiro + 4 de linha) + "entram no próximo" (2 linhas) + "depois" (1 linha) + gols do jogo; o placar fica na metade de cima e a barra Fim embaixo |
| Próxima partida | placar registrado + os dois lados + fila (entram / depois) + Chegou · Foi embora · Refazer |
| Jogadores | opinião pendente + Linha/Gol + **17 linhas** de escada (44 px cada) |
| Stats · Jogador | filtro fixo (2–3 linhas) + cabeçalho da pessoa + anel + 4 tiles + posições; a linha do tempo do nível (4 marcos) e o partida a partida rolam |
| Ajustes | liga com o código + Níveis (quem vê, nomes numa linha) + a Chamada inteira até a dobra; cada ajuste é **uma linha de 44–58 px** (rótulo à esquerda, controle à direita); Partida, Contestação, Aparência, Dados e Registro rolam |

Quando a tela é de 500 px de largura as colunas não aumentam de número; só o nome cabe inteiro.

## 4. A ordem de cada tela, de cima para baixo

**Aba Racha, sem racha** — 1. *Quem é você nesta liga?* (só sem perfil) · 2. *Próximo racha*:
data grande, **o meu estado ou Vou / Vou no gol** (confirmado por outro: "X confirmou você" + **Confirmo** / Não vou), lista Gol
(dentro, espera), lista Linha (dentro, espera), *+ Confirmar alguém* (quem lança), *Vagas deste
racha · Cancelar este racha* (admin). Barra: **Iniciar racha** (quem lança).

**Presença** — contador grande à direita · dica de uma linha (com "12 de 14 confirmados" quando há chamada) · *Marcar os N confirmados* (quando
há) · busca com ✕ · grade de chips (marcados primeiro, depois confirmados dentro, depois espera,
depois quem mais joga) · *+ Novo jogador*. Barra: **Cancelar · Montar times (N)**.

**Montagem** — cabeçalho (formato, veredito, barra de equilíbrio) · 2/3/4 times + Equilibrar + 🎲 ·
goleiros à parte (quando há) · times em 2 colunas com badge e contador n/n · quem ficou de fora.
Barra: **Voltar · Começar racha**.

**Partida ao vivo** — relógio + alvo + pausa/cancelar · duas colunas: **placar (botão de gol)**,
goleiro, linha — cada nome com o ⚽ dos gols desta partida, sem o nível (D-236) · aviso de gol sem autor (quando há) · fila: *entram no próximo* / *depois* ·
**Chegou · Foi embora** (46 px, meia largura cada) · *Refazer times* (texto, à direita) · gols do jogo (com ✕). Barra: **↩ com o lance escrito** (só quando há lance) **· Fim · resultado**.

**Próxima partida** — placar registrado + *Voltar a partida* · resumo de quem sai e entra · *Próxima partida* com **⇄ Trocar lado** à direita (espelha as colunas, do aparelho, D-218) · os dois
lados (chance, "fica", ▲ quem entra) · reserva de goleiro · fila · Chegou · Foi embora · Refazer ·
partidas de hoje + *Desfazer a última*. Barra: **Encerrar racha · Começar partida**.

**Jogadores** — *Minhas opiniões* (uma linha, quando há pendência; para quem é Jogador, cuja opinião ainda não vale, vai para o fim da aba, D-215) · Linha / Gol · escada por
patente (cabeçalho com o nome do nível e a contagem), cada linha: badge da divisão, nome, e à direita
só "⏳ 3/15" enquanto calibra (e o Elo cru para o admin) · *Sem nível ainda* · Pendências (admin).
Toque na linha abre a ficha em folha, onde mora a campanha V/E/D e o *Ver números de X ›*, que leva à aba Stats já na pessoa. Logo abaixo, a seção **Estilo de jogo** (D-230, D-231): para cada critério, uma legenda com o consolidado ("Posição: mais atrás · 3 votos" / "ninguém votou") e o **seu** voto num seletor de três — *Mais à frente · Misto · Mais atrás* e *Corre muito · Na média · Mais parado* (sem nada marcado = não votou). No cartão de *Minhas opiniões* (só na aba Linha) os dois seletores ficam empilhados sob o título "Estilo de jogo", entre o nome e a pergunta do nível, sem legenda — as opções se explicam. Em Stats › Jogador, o bloco tracejado **Falta a sua opinião** abaixo do nome (critérios de estilo e/ou atalho para o nível), só enquanto falta algo. A ficha **não tem Salvar**: cada controle grava no toque (D-215).

**Stats** — filtro fixo: Jogador / Racha · Último / Mês / Ano / Sempre · ‹ período › + Linha / Gol · painel.
Na aba Racha (Último, Mês, Ano), o painel abre com os números gerais (tiles) e logo abaixo o card do **Craque** (selo redondo de 46 px com a coroa à esquerda; título dourado, nome em 30 px — 22 px no empate —, o número em 21 px e, abaixo de um fio, 2º e 3º em chips de 13 px; D-213), depois o racha a racha / mês a mês, Níveis e os rankings. Numa linha de ranking, um marcador curto pode vir colado ao nome em 11 px — hoje só o **agora** vermelho e em negrito da Maior seca (D-225), para a seca que segue até hoje; ele cabe em 360 px porque o nome já corta com reticências. A Maior seca é a única linha de ranking com meta embaixo do nome (11 px, apagada — D-226): "12/09–24/10 · 4 rachas"; o padrão de 52 px (nome + uma linha de meta) já previa isso.
Folha do time do racha: escalação · rodízio · partidas do time · *Corrigir os times do racha* (admin).
Folha Times do racha: data e partidas · um bloco por time (chips) · Rodízio de goleiros · Estava no
racha, sem time · *+ alguém do cadastro* · Fechar. Toque no nome: *Era de que time?* com um botão por
time, Rodízio de goleiros, Não era de time nenhum · Voltar.

**Jogos** — contestadas (quando há) · Todas / Só as minhas · lista de rachas (60 px cada); dentro
do racha: cabeçalho, *Resumo do racha* | *Destaques do racha ›* (o resumo, com Compartilhar, só depois que o racha acabou — D-219), bloco Chamada (quando há), partidas.

**Revisar partida** (folha, admin) — placar · linha de contexto · os dois times lado a lado · Linha do
tempo (aberta; gol é botão) · Trechos · Efeito no nível · *Corrigir gols, escalação e trocas* ·
**Manter · Anular · Apagar**. Sem botões de resultado: o placar define (D-198).

**Ver partida** (folha, qualquer membro — D-233) — a mesma folha, só leitura: placar · contexto · os dois
times · Linha do tempo (gol não é botão) · Trechos. Sem Efeito no nível (é Elo cru) e sem botão de
correção. Na linha da partida, o membro vê *⚑ Contestar · Ver partida*; o admin, *⚑ Contestar · Revisar*.

**Corrigir partida** (folha, rascunho) — placar · "venceu X · mexa à vontade" · linha do relógio
(*Começou às 11:03 · durou 0'06 ›*) · mudanças para salvar (quando há) · Começaram A / B (chips,
*+ pôr alguém*) · Gols e trocas (uma linha por evento, gol com
placar corrido, tudo toca) · *+ gol · + troca* (meia largura cada) · Como fica · **Salvar N · Descartar**.
Folha do gol: Gol do (segmentado A/B) · Quando (−30s · mm:ss · +30s) · Quem fez (do time / contra +
chips de quem estava em quadra, *sem autor*) · **Adicionar / Salvar gol** · Apagar este gol · Cancelar.
Folha Quando foi: Começou às (−10 min · −1 · campo de hora · +1 · +10 min) · janela livre ou aviso
vermelho "Em cima de outra partida" · Durou (−1 min · −10s · mm:ss · +10s · +1 min) · "termina às" ·
**Aplicar** (apagado quando há choque) · Cancelar. Pôr alguém / era outra pessoa: chips em dois blocos,
*Estava no racha* e *Não estava no racha*.

**Ajustes** (D-189) — um card por assunto, e dentro dele **uma linha por ajuste**: rótulo (com a
nota pequena embaixo, quando precisa) à esquerda e o controle à direita — interruptor para sim/não,
campo curto de 74 px na fonte de placar para número, campo de hora, segmentado de largura inteira
para escolha entre 2 ou 3 (numa linha própria). Ordem: liga (nome, números, *Trocar de liga*, e o
código de convite com *Enviar link* / *Novo* no mesmo card) · Níveis (quem vê; os cinco nomes numa
linha recolhida, "Ferro · Bronze · … ›", que abre os campos com a cor de cada um, D-215) · Confirmação de presença (interruptor no título; dias, hora, vagas na linha / no gol,
a lista abre N dias antes / às) · Partida (formato no título; gols, minutos, trecho mínimo; vencedor
fica, autor do gol, evitar repetir) · Contestação (quantas; só sinaliza / suspende) · Aparência ·
arquivados · Dados (Exportar / Importar / Apagar ou Sair) · Tamanho da liga · Registro (admin).
Quem não é admin vê o mesmo card de cima e, em vez dos controles, **linhas só de leitura** (formato,
partida, níveis, confirmação), Aparência e *Sair da liga*.

## 5. Regras para desenhar uma tela nova

1. **A ação principal vai para a barra de baixo**, com o resultado escrito no botão. Nunca no meio
   do conteúdo, nunca exigindo rolagem (RNF-01.7).
2. **Um toque grava.** Confirmação só no que não tem volta (encerrar, cancelar com presença marcada,
   apagar). Tudo que é repetido durante o racha (gol, presença, confirmar alguém) não pergunta nada
   e não fecha a folha.
3. **Nenhum texto de ajuda parado.** Nem "Toque em quem chegou", nem "toque para abrir", nem a
   frase que explica a regra embaixo do card (D-186). Dica só no meio de um gesto (dentro de uma
   folha, num toast), de uma linha, dizendo o próximo passo. Se precisa explicar, a tela está errada.
   O que fica embaixo de um título é só o que muda a leitura: contadores ("3 no gol · 12 de 14
   confirmados"), não explicações.
4. **Lista de gente é em duas colunas**, chip de 42 px (tocar em quadra) ou 32 px (ler uma lista).
   Nome com reticências, nunca quebra de linha. Três colunas não cabem nome mais badge em 360 px.
5. **Quem importa primeiro.** Toda lista tem uma ordem que responde "quem eu procuro": marcados,
   confirmados, quem mais joga; depois alfabético. Marcar alguém não reordena a lista embaixo do dedo.
6. **Cada tela tem um número grande** que diz o estado: presentes, placar, data do racha, cronômetro.
7. **Secundário vai para folha**, não para outra tela. Folha abre e fecha em um toque; formulário
   tem Cancelar e Salvar no pé.
8. **Admin e lançador veem mais, no mesmo lugar.** O que o papel não pode fazer não aparece — sem
   botão desabilitado e sem cadeado.
9. **Testar em 360 px** antes de considerar pronto: `python scripts/visual.py` e olhar o print.
10. **Contraste de sol (D-235).** Texto ≥ 4,5:1 contra o fundo em que está (card, fill e fundo da
    página), nos dois temas; contorno de campo e de botão secundário ≥ 3:1. Use `--mute` para
    texto apagado e `--mute2` só para o que pode sumir sem perda — os dois passam. Onde se toca
    tem borda; fundo cinza sozinho não separa nada no sol.
11. **Mostre o que o toque fez, no lugar do toque.** O gol aparece no nome de quem marcou; o ↩
    diz o que desfaz; o toast repete. Ação que não diz o que faz não entra na quadra (D-236).

## 6. Sugestões de melhoria (não feitas — para decidir)

1. **Chamada: colapsar a lista de quem já está dentro quando está cheia.** Com 12 + 3 dentro e 4
   na espera, quem abre a tela quer ver **a espera e o próprio estado**; os 15 nomes de dentro
   poderiam vir recolhidos numa linha ("12/12 · ver") quando a pessoa já está confirmada. Mais
   nomes por tela nos dias cheios.
2. **Partida ao vivo: a fila "depois" poderia ser uma linha só** ("depois: Juliano, Mauro, Igor, +2")
   em vez de chips. Ganha 2 linhas para o placar e os gols, que são o que se olha a cada 30 s.
3. **Ajustes ganhou altura:** com dois dias de chamada, Partida e Contestação saem da primeira
   dobra. O card de Partida poderia ser recolhível (título + resumo em uma linha, abre ao tocar),
   como o admin só mexe nele uma vez. (Os nomes dos níveis já recolheram, D-215.)

Feitas em 2026-09-24 (D-215): Stats sem "NaN" na primeira abertura; toast no topo com folha
aberta; *Ver números* na ficha; *Compartilhar* no resumo do fim; ficha sem Salvar; *Minhas opiniões*
de quem é Jogador no fim da aba; nomes dos níveis recolhidos nos Ajustes. E (D-217) aprovar pedido
já com o perfil e o cargo.

Feitas em 2026-09-14 (D-174): o contador "12 de 14 confirmados" na presença, "Sem racha marcado" na
aba Racha vazia e a folha só de leitura ao tocar num nome da chamada como jogador comum. E (D-175) a
escada de Jogadores em uma linha por pessoa, sem V/E/D. (D-178) "Você vai na linha" sem a posição;
quem foi confirmado por outro vê **Confirmo** / Não vou no lugar de ir para o gol / Não vou. (D-181) a
linha de contadores embaixo da data saiu: "Gol 2/3" e "Linha 12/12" já estão no título de cada
lista, e a espera passou a mostrar o número dela ("Espera · 1"). (D-186) saíram os textos de ajuda
parados: "Toque em quem chegou · 🧤 marca goleiro", as duas frases da montagem (como os times entram
e o que os goleiros do rodízio fazem), "Todo mundo em quadra", "toque no nome para corrigir o
autor", "use a aba Jogos", "toque para abrir a escada", "divisões ganhas/perdidas no período",
"Pense no que o time ganha", "toque para ir" e "Toque no seu nome". (D-187) no painel de Stats, os
títulos "O racha", "Níveis" e "Rankings" saíram (o conteúdo se rotula sozinho), e o "toque para
abrir" do Racha a racha também.
