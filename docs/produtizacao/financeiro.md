# Financeiro da liga — chave Pix, comprovante conferido e caixa

> Parte da [produtização](README.md). **Proposta (2026-12-09), simplificada pelo dono no mesmo dia
> ([D-229](../decisoes/produto-e-negocio.md#d-229)).** Hoje o protótipo não tem nada de pagamento
> ([chamada §7](../produto/confirmacao-de-presenca.md)).

## 1. A regra que organiza tudo

**O app não toca no dinheiro.** Ele mostra a chave Pix da liga, recebe o comprovante, confere o
comprovante e guarda quem pagou. O dinheiro vai do banco do jogador direto para a conta da chave,
como já vai hoje. Não há QR gerado pelo app, cobrança dinâmica, instituição de pagamento nem taxa
por Pix. O que deixa de existir é o caderno, a planilha e o "acho que você não me pagou semana
passada".

Como o resto do app: **só fatos vão para o banco** — cobrança criada, comprovante enviado,
pagamento confirmado ou recusado, despesa lançada. **Saldo, "x/y pagaram" e quem falta são
derivados** (princípio 17, D-16). Nada se apaga; corrigir é estornar com motivo, e fica no log.

Quem administra o dinheiro são **os admins da liga** (qualquer um deles confirma). Não há papel
novo.

## 2. O admin configura uma vez

Em **Ajustes → Pagamentos** (só admin):

- **Chave Pix** e o **nome de quem recebe** (o jogador confere antes de pagar).
- **Confirmar pelo comprovante** — desligado por padrão: tudo fica na mão do admin. Ligado, o
  comprovante que bate vira pago sozinho (§4.2).
- **Preço da quadra**, por racha. É o admin quem diz quanto o racha custa; o app não depende da
  quadra estar cadastrada.
- **Diária** (avulso) — o app sugere a partir do preço da quadra (§5); o admin aceita ou digita.
- **Mensalidade** (mensalista), se a liga usa, com o dia de vencimento.
- **Goleiro paga?** (muito racha não cobra goleiro).

## 3. As cobranças nascem sozinhas

- **Avulso**: ao encerrar o racha, cada avulso **que esteve na presença** ganha a cobrança da
  diária daquele racha, com o valor do dia (mudar a diária depois não muda o passado).
- **Mensalista**: no vencimento, a cobrança do mês.
- **Manual**: o admin cria uma cobrança para uma ou várias pessoas (camisa, confraternização).
- **Perfil sem dono também deve.** Quem não tem o app paga como sempre, e o admin marca (§4.3).

## 4. Pagar e conferir

### 4.1 O jogador

Na aba Racha, quando há algo em aberto: **Você deve R$ 18 · racha de qui 12/09**. Tocar abre a
folha com a **chave Pix** (**Copiar**), o nome de quem recebe e o valor, e embaixo:

- **Paguei** — um toque. A cobrança passa a **informado** e vai para os admins. Dá para anexar o
  comprovante, se quiser.
- Com **confirmar pelo comprovante** ligado na liga, o botão vira **Enviar comprovante**: foto, PDF
  ou **Compartilhar → Raxa** direto do app do banco (o app é destino de compartilhamento do
  sistema; o comprovante cai na cobrança em aberto, ou pergunta qual). **Paguei em dinheiro**
  continua ao lado e vai para o admin.

Um pagamento pode quitar várias cobranças de uma vez (três rachas atrasados, ou a própria e a de um
amigo).

### 4.2 Quem confirma

Entre amigos, golpe é raro; o que acontece é engano (Pix de valor errado, para a chave antiga,
comprovante mandado duas vezes). Por isso a liga escolhe:

**Desligado (padrão) — tudo na mão do admin.** Nada vira pago sozinho. Os admins têm **A conferir**:
quem tocou em Paguei, com o valor e a miniatura do comprovante, se veio. **Um toque confirma**,
deslizar recusa, e **Confirmar todos** resolve a lista de uma vez para quem confia no grupo.
Recusado volta para em aberto e o jogador é avisado.

**Ligado — confirmar pelo comprovante.** O app lê o comprovante no próprio aparelho (o
reconhecimento de texto do sistema: ML Kit no Android, Vision no iOS — sem custo, sem serviço de
fora) e confere quatro coisas:

| Checagem | Pega |
|---|---|
| Valor ≥ o que estava em aberto | Pix de valor errado |
| Recebedor = nome/chave da liga | Pix para a chave antiga ou para outra pessoa |
| Data depois da abertura da lista daquele racha | Comprovante antigo mandado por engano |
| **ID da transação** (o código Pix de 32 caracteres que começa com "E") e imagem nunca usados na liga | O mesmo comprovante enviado duas vezes |

Tudo bate → **pago**, com o selo "pelo comprovante"; o admin pode desfazer. Algo não bate, ou a
leitura falhou → vai para **A conferir**, com o motivo em uma linha ("valor R$ 15, aberto R$ 18").

Nos dois modos o admin vê tudo e pode desfazer qualquer confirmação. A prova de verdade continua
sendo o extrato de quem recebe; o app não tenta ser mais que isso.

### 4.3 Dinheiro e quem não tem o app

Na cobrança de qualquer pessoa, o admin tem **Marcar como pago** (dinheiro, Pix sem comprovante,
perfil sem dono). Na tela do fim do racha, a lista de quem jogou e está em aberto permite marcar
vários em sequência — o pessoal que paga ali na hora.

### 4.4 Lembrete

Push para quem está em aberto: no fim do racha ("Racha de hoje: R$ 18") e, se seguir em aberto,
um lembrete 3 dias depois. Nunca mais de um por semana por pessoa. **O app cobra para que o admin
não precise cobrar.**

## 5. Diária sugerida

O admin diz o preço da quadra; o app faz a conta:

> Quadra R$ 250 + Plano Raxa R$ 29,90 ÷ 4 rachas no mês = R$ 257,48 por racha · 15 pagantes →
> R$ 17,17 · **sugerido R$ 18** · sobram R$ 12,50 por racha para o caixa.

- **Pagantes**: a média dos últimos rachas (sem histórico, as vagas da chamada menos os isentos).
- A sugestão **arredonda para cima** (real inteiro, ou múltiplo de R$ 2/R$ 5, à escolha do admin).
- Ao lado do valor, uma linha: quanto sobra por racha, e quanto disso é o app (~R$ 0,50 por pessoa
  no exemplo).
- **Mensalidade sugerida** = diária × rachas do mês, que o admin ajusta (mensalista costuma ter
  desconto).

## 6. Caixa

**Caixa = o que entrou − o que saiu.** Transparente para todos; dívida de cada um, privada.

- **Entradas**: pagamentos confirmados (sozinhos) e entradas avulsas (saldo inicial, doação).
- **Saídas**: a **quadra**, lançada sozinha a cada racha encerrado com o preço que o admin definiu
  (editável naquele racha); o **Plano Raxa**, lançado sozinho no mês; e as manuais — bola, colete,
  goleiro pago, confraternização, outros — com valor, data e foto opcional.
- **A tela, de cima para baixo**: **Saldo** (número grande) · **A receber** (quanto, e de quantas
  pessoas) · o mês: entrou, saiu, por categoria · os **rachas, cada um com "12/15 pagaram"** · as
  saídas, uma por uma.

### Quem vê o quê

| | Jogador | Admin |
|---|---|---|
| O que **eu** devo e paguei | Sim | Sim |
| **x/y pagaram** em cada racha e no mês | Sim | Sim |
| **Quem falta**, por nome | Não | Sim |
| Saldo, entradas e saídas do mês, saídas uma por uma | Sim | Sim |
| Comprovantes | Só os meus | Todos |

O texto para o grupo diz **"12/15 pagaram"**, nunca os nomes: quem falta recebe o lembrete do app,
e o admin sabe quem é. Expor dívida no grupo é humilhação (princípio 11).

## 7. Requisitos (rascunho)

- **FN-01** Chave Pix, nome do recebedor, confirmar pelo comprovante (padrão desligado), preço da
  quadra por racha, diária, mensalidade e vencimento, goleiro paga — por liga, só admin.
- **FN-02** Cobranças geradas ao encerrar o racha (avulso presente) e no vencimento (mensalista);
  manual para uma ou várias pessoas; valor congelado na criação.
- **FN-03** Folha de pagamento com a chave (copiar), recebedor e valor; **Paguei** em um toque
  (comprovante opcional); um pagamento pode quitar várias cobranças.
- **FN-04** Desligado: nada vira pago sozinho; A conferir com um toque por nome, deslizar recusa e
  Confirmar todos; recusa avisa o jogador.
- **FN-05** Ligado: Enviar comprovante (inclusive compartilhado do app do banco); leitura no
  aparelho; checagens de valor, recebedor, data e ID/imagem inéditos na liga; tudo bate = pago,
  senão A conferir com o motivo.
- **FN-06** O admin desfaz qualquer confirmação, nos dois modos.
- **FN-07** Admin marca como pago (dinheiro, sem app), em sequência no fim do racha.
- **FN-08** Lembrete de pagamento por push, no máximo um por semana por pessoa.
- **FN-09** Diária sugerida = (quadra + plano ÷ rachas do mês) ÷ pagantes, arredondada para cima,
  com a sobra à vista.
- **FN-10** Caixa: quadra e plano lançados sozinhos, saídas manuais, saldo, a receber, x/y por racha.
- **FN-11** Todos veem x/y e o caixa; só admins veem nomes de quem falta e comprovantes alheios.
- **FN-12** Saldo e dívida derivados dos fatos; correção é estorno com motivo e log.
- **FN-13** Comprovantes com acesso restrito (quem enviou e admins), apagados 12 meses depois de
  confirmados; o ID da transação fica (é o que impede reuso).
