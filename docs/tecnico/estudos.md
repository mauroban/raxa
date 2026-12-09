# Estudos — simulações com o motor real

> Parte da documentação do Raxa — índice em [docs/README.md](../README.md).

Todos os estudos importam o motor de verdade do `index.html` (`computeElo`, `updateRank`, `buildTeams`, `calibrando`) e o rodam no Node contra ligas simuladas: 20 pessoas com **habilidade verdadeira escondida** ~N(1500, 200), presença variável (13–18 por racha; quatro que vêm a cada 3 semanas), times montados pelo app pelo Elo atual, vencedor fica, remontagem em 25% dos rachas, 12 partidas curtas com gols Poisson (2 gols ou 7 min). Um racha por semana: 3 meses ≈ 13 rachas, 6 meses ≈ 26.

Três cenários de palpite de entrada: **bom** (todo mundo a ±1 divisão da verdade), **misto** (5 em 20 errados por uma patente inteira), **nada** (todo mundo em 1500, sem palpite).

Regra da casa: **qualquer mudança em K, margem, calibração ou no texto que compara duas pessoas passa por aqui antes** — a régua é o número medido, não a intuição.

## converge.py — as patentes convergem? (D-82, D-83)

`python scripts/converge.py [bom|misto|nada]`

Pergunta: com que rapidez e até onde a escada mostrada chega perto da verdade, em cada regra de K?

O que ficou: **K decrescente por incerteza** (sem palpite 64 → 16, com palpite 32 → 16, ao longo de 45 partidas; depois piso 20) foi a melhor ou empatada em todos os cenários — misto 75% / bom 85% / sem palpite 74% dentro de ±1 divisão em 40 rachas. K fixo 32 corrói o palpite bom (73% de patente certa no 1º racha → 57% no 30º). Bônus de sequência e K por surpresa perdem em tudo. Um jogador errado por uma patente inteira numa liga bem calibrada leva ~6 meses para chegar a uma divisão do lugar; esporádico (1 em 3 rachas) não converge com dados — só correção humana. Cansaço ficou fora do rating até a D-227, que o pôs na expectativa com o valor medido em partidas reais (ver `cansaco.py` abaixo). Detalhe e números completos em [D-82](../decisoes/motor-de-patente.md#d-82) e [D-83](../decisoes/motor-de-patente.md#d-83).

**Palpite ruim (cenário `ruim`, 04/09/2026):** todo mundo entra com uma patente **sorteada**, sem relação com a verdade, e a saída ganha a linha *sobra da entrada* (inclinação do erro de hoje sobre o erro do palpite: 1 = o erro inteiro ainda está lá, 0 = as opiniões deixaram de importar). `python scripts/converge.py ruim 120 40`, motor atual: sobra **95% no racha 3 · 68% no 20 · 37% no 40 · 15% no 60 · ~0% no 80** — as opiniões deixam de ser lidas no nível por volta do racha 60–80 (15–18 meses de racha semanal). Mas o estrago fica: no racha 120 a liga que começou com palpite sorteado está em **44% ±1 div, erro 155 pts**, contra **71–77% e 66–80 pts** da liga sem palpite nenhum (que já está aí no racha 40) e 66–79% da liga com palpite bom. Motivo: a expectativa é do time, então o erro de um entra na atualização dos outros quatro; o palpite errado "vaza" para todo mundo e o ruído que ele semeia sobrevive muito depois de a correlação sumir. Palpite bom: sobra 82% no racha 3 · 42% no 20 · 23% no 40 · ~10% do 60 em diante — a entrada certa também some, mas enquanto está lá segura a liga em 85–89% nos primeiros meses. Leitura: **palpite ruim é pior que nenhum, e por muito tempo** — quando as opiniões não são confiáveis, deixar sem nível (K alto, sem viés) vence de longe; e uma entrada grosseiramente errada só se corrige rápido pela mão do admin na ficha.

## confianca.py — dá para dizer quem está na patente certa? (D-113)

`python scripts/confianca.py [bom|misto|nada] [rachas] [ligas]`

Pergunta: existe um sinal observável (volume de partidas, circulação na patente, distância à borda) que separe quem está na patente certa de quem não está — para acender um "calibrado com confiança"?

O que ficou: **não.** Quem já calibrou está a ±2 divisões da verdade em 97% (bom) / 92% (misto); a ±1, 80% / 69%; na patente exata, 71% / 66%. Nenhum sinal muda o ±1 nem o ±2; 150 partidas acertam o mesmo que 15. Decisão: nenhum símbolo além do "calibrando". A mesma rodada mediu pares: quando A aparece **d divisões acima** de B num retrato, A é de fato mais forte em d=1: 72% / 66% · d=2: 87% / 81% · **d=3: 96% / 91%** · d=4: 99% / 97%; a diferença real é de uma patente inteira em só um terço dos pares a d=3. [D-113](../decisoes/motor-de-patente.md#d-113).

## consistencia.py — e se a diferença se mantém por um trimestre? (D-115)

`python scripts/consistencia.py [bom|misto|nada] [meses1] [meses2] [ligas]`

Pergunta: depois de 3 meses de racha, mais 3 meses; se ao longo do 2º trimestre a **menor** diferença mostrada entre A e B foi de X divisões, A é mais forte? É uma patente inteira melhor?

O que ficou (bom / misto / nada): A é mais forte — X=1: **88% / 80% / 78%** · X=2: **96% / 90% / 88%** · X=3: **99% / 95% / 94%** · X=4: 100% / 98% / 97%. Uma patente inteira melhor — X=1: 14% / 18% / 34% · X=2: 32% / 31% / 49% · X=3: **55% / 48% / 64%** · X=4: 77% / 67% / 78% · X≥5: 97% / 91% / 92%. Leitura: **um trimestre de consistência vale cerca de uma divisão a mais no retrato** (1 mantida ≈ 2 no retrato, 2 mantidas ≈ 3, 3 mantidas ≈ 4). A ordem pode ser afirmada a partir de 2 divisões mantidas; "uma patente inteira melhor" continua sem garantia (3 mantidas dão cara ou coroa; precisa de 5). Dobrar o período rende 3–5 pontos, não mais — o ruído é do dado (um resultado 5v5 dividido entre dez), não da amostra. [D-115](../decisoes/motor-de-patente.md#d-115).

## forca.py — time montado à mão: que diferença de média diz "mais forte"? (pergunta de 04/09/2026)

`python scripts/forca.py [bom|misto|nada] [rachas] [ligas]`

Pergunta: enquanto os times são montados à mão, olhando a escada, que diferença entre as **médias mostradas** dos dois lados garante que um é mais forte de verdade? Liga do `converge.py` no racha 20, 30 ligas, milhares de 5v5 sorteados; 1 divisão = 67 pts.

O que ficou (bom / misto / sem palpite — % em que o lado mostrado é o mais forte de verdade): **até meia divisão: 59–62%** (cara ou coroa) · meia a 1: 75–83% · 1 a 1,5: 88–95% · 1,5 a 2: 95–99% · **2 a 3: 99–100%** · 3 ou mais: 100%. "Uma divisão inteira melhor de verdade" só a partir de 3 divisões mostradas (93–100%); com 2–3 mostradas, 83–93%. E a chance real de vitória do lado mais forte: 2–3 div ≈ **66–71%**, ≥3 div ≈ 75–79% — favorito, nunca barbada. Leitura: **2 divisões de diferença na média é "mais forte com certeza"** em qualquer cenário; abaixo de 1 divisão é ruído e vale como equilibrado. Régua para montar à mão: somar o degrau de cada um (Ferro 1 = 1 … Diamante 3 = 15) e comparar a média — diferença de 1 no degrau médio é aceitável, de 2 é desequilíbrio certo.

## cansaco.py — o cansaço muda o resultado? Quanto descontar? (D-227)

`python scripts/cansaco.py liga1.json [liga2.json ...]` (exports das ligas, Ajustes → Exportar)

Não é simulação: lê partidas **reais**, refaz o histórico com o motor e compara cada resultado com a chance sem cansaço (o Elo de largada). Mede o efeito dos minutos **seguidos** (com várias formas de descanso: zera, linear, meia-vida), dos minutos **totais**, os dois juntos, e quanto cansaço cada pessoa carrega a mais que o adversário. As linhas "→" dizem `CANS_REC` e `CANS_ELO_MIN` a usar: o menor limite inferior (2σ) entre as formas que os dados não distinguem da melhor.

O que ficou (274 partidas, Racha de sábado + Fut de 2ª, 2026-12-09): minuto seguido −1,11 pt de % de vitória (±0,67; z 3,3) ≈ −7,7 Elo; totais sem efeito separável (−0,12 ± 0,83 junto com os seguidos); formas de descanso rápidas indistinguíveis (z 2,9–3,3); **certo: 2,2 Elo por minuto seguido**. Na simulação (`converge.py bom 60 80 47 0,0.5,1` — o 5º argumento é o cansaço por partida seguida, o 6º as frações corrigidas; a saída ganhou a linha *inclinação · erro dos 5 melhores*), corrigir 0/50/100% dá 86/84/83% na patente certa no racha 40 e 82/79/78% no 60: sem ganho de convergência, custo pequeno. A mesma simulação, sem cansaço, mostra a escada **esticando** com o tempo (inclinação 1,27 e os 5 melhores ~60 pts acima da verdade no racha 60) — a investigar à parte.

## Como acrescentar um estudo

Um script em `scripts/`, com docstring dizendo a pergunta e o uso; uma seção aqui com pergunta, comando, o número que ficou e o link da decisão; a decisão (D-NN) no arquivo de tema em `docs/decisoes/` com os números completos. Guardar saídas em `scripts/.tmp/` (fora do git).
