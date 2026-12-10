# Quadras — achar onde jogar, perto da maioria

> Parte da [produtização](README.md). **Proposta (2026-12-09).** Fase 3. Estar no mapa é grátis;
> **publicar horários (e receber pedidos) é o que a quadra paga** (D-232). Dinheiro nunca passa pelo app (D-229). Retoma a seção 1 das
> [ideias futuras](../produto/ideias-futuras.md) e o endereço desfeito na D-183.

## 1. As peças

- **Estabelecimento** — o lugar: nome, endereço e ponto no mapa vindos do **Google Places** (o
  `place_id` do Google é a identidade), telefone/WhatsApp, fotos, comodidades (vestiário,
  estacionamento, bar, churrasqueira) e regras (cancelamento, chegada).
- **Quadra** — cada campo dentro do estabelecimento: nome ("Quadra 2"), **piso** (grama sintética,
  futsal, areia, grama), coberta ou não, **formatos que cabem** (5v5, 6v6, 7v7, 11v11 — o mesmo
  formato da liga) e foto.
- **Horário** — um pedaço da agenda de uma quadra: dia, início, duração, preço e situação
  (livre para avulso, livre para fixo, ocupado).

## 2. Quadra sem dono e reivindicação

O problema de todo app de quadra é começar com o mapa vazio. O Raxa não começa vazio, porque **os
rachas já jogam em algum lugar**:

- Quando o organizador põe **onde** é o racha na chamada ([organizador §6](organizador.md#6-quadra-e-horário-do-racha)),
  escolhe um lugar do Google. Se aquele lugar ainda não existe no Raxa, nasce um **estabelecimento
  sem dono**: endereço, ponto no mapa e a nota do Google, sem horários e sem preço.
- O mapa mostra essas quadras desde o primeiro dia, com o que se sabe: "**3 rachas jogam aqui**".
- O dono ou gerente **reivindica** o estabelecimento — como o perfil sem dono que alguém assume na
  liga. A posse é verificada por um código enviado ao telefone que o Google tem do lugar, ou, sem
  isso, por conferência manual (documento do estabelecimento). Reivindicado, ele edita o lugar e as quadras
  (grátis) e, com o Plano Quadra, publica horários e preço.
- Cada racha do app que joga ali é um argumento para a reivindicação: o convite para o dono vem
  do próprio organizador ("Chame a quadra para o Raxa" no cartão da chamada manda um link pelo
  WhatsApp).

Quadra **não aparece com nome de liga** para ninguém de fora: "3 rachas jogam aqui", nunca quais.

## 3. Horários: a quadra só mantém a agenda em dia se o app for a agenda dela

> É a parte paga: a grade, os horários livres e os pedidos são do **Plano Quadra**
> ([monetização §3](monetizacao.md#3-assinatura-da-quadra)).

Horário livre desatualizado é o que mata esse tipo de busca: o organizador liga, e o horário não
existe. A resposta é o app servir de **agenda de verdade** para a quadra — onde ela marca **todos**
os horários, inclusive os clientes que nunca vão usar o Raxa — e não um anúncio que ela lembra de
atualizar.

- **Grade semanal por quadra**: a quadra desenha a semana uma vez (abre 8h, fecha 23h, horários de
  1 h) e marca o que está ocupado. Cada horário ocupado pode ter um nome ("Racha do Zé — fixo",
  "Aniversário") que só a quadra vê.
- **Fixo e avulso**: racha é quase sempre **horário fixo semanal** (mensalista da quadra). A
  quadra diz, por horário, se aceita **fixo**, **avulso** ou os dois. A busca do organizador
  procura principalmente fixo.
- **Preço por faixa**: um preço base por quadra e faixas ("seg–sex depois das 18h: R$ 280";
  "sáb manhã: R$ 200"); preço de fixo pode ser diferente (desconto do mensalista). Preço é
  opcional — "consulte" é permitido, mas fica atrás na busca.
- **Exceções**: feriado, manutenção, evento — bloqueia um dia sem mexer na grade.
- **Frescor à vista**: o horário livre mostra quando a quadra mexeu na agenda pela última vez. Se
  ela não mexer em 14 dias, os horários livres aparecem como **a confirmar** e caem na ordem da
  busca; a quadra recebe um aviso ("Sua agenda ainda vale?" com **Sim, vale** de um toque).
- O que vem do próprio app se marca sozinho: reserva aceita pelo app ocupa o horário (§6).

## 4. O modo Quadra: o que o gerente faz

Navegação própria ([contas §2](contas.md#2-dois-perfis-de-uso-uma-conta)): **Agenda · Pedidos ·
Quadras · Painel · Ajustes**.

- **Agenda** — a semana, quadra por quadra, com os horários coloridos (livre, fixo, avulso,
  bloqueado). Um toque num horário: marcar ocupado (com nome), liberar, mudar preço só daquele.
- **Pedidos** — pedidos de reserva vindos do app, com o nome do racha, quantos jogadores, desde
  quando a liga existe e com que frequência ela joga (o que a quadra quer saber de um mensalista
  novo). Aceitar, recusar ou propor outro horário.
- **Quadras** — dados, fotos, piso, formatos, preços.
- **Painel** — o que o app fez pela quadra no mês: **em quantas buscas ela apareceu**, quantas vezes
  foi aberta, quantos pedidos chegaram, quantos viraram horário, ocupação da grade. É o número que
  vende a assinatura ([monetização §3](monetizacao.md#3-assinatura-da-quadra)); a quadra grátis vê
  as aparições e o que perdeu por não ter horários publicados.
- **Ajustes** — gerentes, estabelecimento, assinatura.

O modo Quadra existe nos apps e **na web** (balcão, computador).

## 5. A busca do organizador: perto da maioria

**Ligas → Ajustes → Quadra → Procurar quadra** (ou do cartão da chamada, quando não há quadra
definida).

### 5.1 O que o organizador diz

- **Quando**: dia(s) da semana e faixa de horário ("qui, entre 19h e 21h"); já vem da chamada.
- **Fixo ou uma vez**.
- **Formato**: já vem da liga (5v5 procura quadras onde cabe 5v5).
- Opcional: preço máximo, coberta, piso.

### 5.2 Quem é "a maioria"

- **O núcleo da liga**: quem esteve em pelo menos metade dos últimos 8 rachas (o "quem costuma
  ir"). Sem histórico, quem confirmou na última lista.
- **De onde cada um sai**: o **bairro ou CEP** que a pessoa informou, se informou. É opcional,
  perguntado uma vez, com o porquê numa linha ("para achar quadra perto da galera — ninguém vê o
  seu"). Guardado como ponto **aproximado** (o centro do bairro/CEP), nunca a localização exata do
  telefone. **Ninguém vê o ponto de ninguém**, nem o admin: só os números agregados.
- Com menos de 5 pessoas do núcleo com bairro informado, a busca ordena pela distância da quadra
  atual da liga (ou do organizador) e diz isso.

### 5.3 A conta

Para cada quadra candidata, o **tempo de viagem** de cada pessoa do núcleo até ela, **no horário do
racha** (trânsito de quinta 19h não é o de domingo 9h), de carro por padrão.

- **Nota de distância** = quantos do núcleo chegam em **até 20 min** (o admin pode mudar para 15 ou
  30); desempate pela **mediana** do tempo.
- O cartão diz isso em uma linha: **11 de 14 a até 20 min · mediana 13 min**.
- Para não pagar a conta de distância para todas as quadras da cidade, primeiro se filtra pela
  linha reta (as ~10 mais perto do centro do núcleo com horário compatível), e só essas vão para o
  cálculo de rota.

### 5.4 A ordem da lista

1. Horário que bate (fixo livre no dia e faixa pedidos) antes de "a confirmar" e de "sem horários
   publicados".
2. Nota de distância.
3. Nota da quadra e preço como desempate — e como filtros, não como ordem principal.

### 5.5 O que aparece

**Mapa** (Google Maps) com os pinos e, embaixo, a **lista** em cartões: nome, foto, **★ 4,6** (e de
onde vem a nota, §7), a linha de distância, piso e coberta, **preço do horário** e o horário livre
("qui 20h · fixo · R$ 240"). Ações no cartão: **Pedir horário** (quadra com Plano) ou
**WhatsApp da quadra** (qualquer uma), e **Como chegar**.

## 6. Pedido de reserva

- O organizador escolhe o horário e manda **Pedir horário** (fixo: a partir de qual semana).
- A quadra recebe push e responde: **aceita**, **recusa** ou **propõe outro horário**. Sem resposta
  em 24 h, o pedido expira e o organizador é avisado (e a quadra perde ponto de "responde rápido").
- **Aceito**: o horário fica ocupado na agenda da quadra e a chamada da liga ganha quadra e hora
  sozinha (o dia e a hora do racha passam a ser os da reserva).
- **Cancelar** segue a regra que a quadra escreveu (por exemplo, "até 24 h antes"); o app mostra a
  regra antes do pedido.
- **O dinheiro da reserva fica fora do app** (a quadra cobra como cobra hoje). O preço do horário
  aceito vem preenchido no **preço da quadra** da liga, que continua sendo o admin quem define
  ([financeiro §2](financeiro.md#2-o-admin-configura-uma-vez)) — o preço publicado pela quadra é
  referência, o da liga é o que o racha paga de fato.

## 7. Notas (estrelas)

Duas fontes, sempre com o nome de cada uma:

- **Google**: nota e número de avaliações do Places, com a atribuição que o Google exige. Existe
  desde o primeiro dia para qualquer quadra.
- **Raxa**: só avalia **quem jogou lá** — esteve na presença de um racha naquela quadra. Estrelas
  de 1 a 5 e, opcionais, piso, iluminação, vestiário, atendimento. Uma avaliação por pessoa por
  quadra, que ela pode mudar. Aparece quando houver pelo menos 5.

A nota Raxa vale mais que a do Google para o organizador (vem de quem joga racha), e é a que entra
na ordem quando existe.

## 8. Mapas e Google — o que se usa

| Para | O quê |
|---|---|
| Escolher a quadra (autocompletar) e os dados do lugar | Places API (busca com sugestão e detalhes, pedindo só os campos necessários) |
| Mostrar o mapa | Maps SDK para Android e para iOS |
| Tempo de viagem de muitos para muitos | Routes API (matriz de rotas, com horário de saída) |
| Bairro/CEP da pessoa | Geocoding, uma vez, no cadastro |
| Como chegar | Abre o app de mapas do telefone (sem custo) |

O que se guarda do Google segue os termos dele: o `place_id` pode ser guardado; nota, fotos e
detalhes se buscam de novo quando a tela abre (com cache curto). Custo por busca a medir antes da
fase 3 ([arquitetura §8](arquitetura.md#8-custos-a-medir)).

## 9. Requisitos (rascunho)

- **QD-01** Estabelecimento identificado pelo `place_id`, com quadras (piso, coberta, formatos).
- **QD-02** Escolher a quadra do racha pelo Google Places; lugar novo vira estabelecimento sem dono.
- **QD-03** Reivindicar estabelecimento com verificação (código no telefone do lugar ou manual).
- **QD-04** Grade semanal por quadra, fixo/avulso por horário, preço por faixa, exceções.
- **QD-05** Frescor: livre vira "a confirmar" após 14 dias sem mexer; aviso de um toque para a quadra.
- **QD-06** Busca por dia, faixa, fixo/avulso e formato; ordem por horário que bate, depois
  distância do núcleo, depois nota e preço.
- **QD-07** Bairro/CEP opcional por pessoa, guardado aproximado, nunca mostrado a ninguém; só agregados.
- **QD-08** Distância = quantos do núcleo chegam em até N min, desempate pela mediana, no horário do racha.
- **QD-09** Pedido de reserva com aceitar/recusar/propor, expira em 24 h; aceito ocupa a agenda e
  preenche a chamada.
- **QD-10** Nota Google com atribuição; nota Raxa só de quem jogou lá, visível a partir de 5.
- **QD-11** Painel da quadra: aparições em busca e aberturas (grátis); pedidos, conversão, ocupação
  (Plano Quadra).
- **QD-13** Grade, horários livres, preço por horário e pedidos de reserva só com o Plano Quadra;
  mapa, dados do lugar, nota e WhatsApp grátis.
- **QD-12** Modo Quadra no app e na web.
