# Monetização — o caixa paga o app, a quadra paga para mostrar os horários

> Parte da [produtização](README.md). **Proposta (2026-12-09); preço do plano e "o app não toca no
> dinheiro" decididos pelo dono ([D-229](../decisoes/produto-e-negocio.md#d-229)).** Substitui, quando decidida, a lista
> de hipóteses das [ideias futuras §4](../produto/ideias-futuras.md); as regras de lá continuam
> valendo (abaixo).

## 1. As regras que não se negociam

Já estavam nas ideias futuras e continuam:

- **Nunca atrás de pagamento**: nível, chamada, montagem, partida ao vivo, Stats. É o que traz o
  grupo para o app; sem isso não há quem pague nada.
- **Não cobrar por jogador** e **não cobrar do jogador comum** o que o app já faz de graça.
- **Sem anúncio genérico** nas telas do dia, **sem vender dado** de ninguém.
- E uma nova: **a busca de quadra é honesta.** A ordem é horário que bate e distância do grupo
  ([quadras §5.4](quadras.md#54-a-ordem-da-lista)); quadra **não paga para subir**. Se o
  organizador desconfiar que a lista é anúncio, a busca perde o valor para os dois lados.

## 2. Plano da liga

**R$ 29,90 por mês, por liga. Quem paga é a liga, com o dinheiro do caixa.** O jogador não paga o
app; ele paga a diária, e a diária sugerida já embute o plano ([financeiro §5](financeiro.md#5-diária-sugerida)). O plano aparece no
caixa como uma saída da categoria **Raxa**, à vista de todos, como a bola e a quadra.

### O que o plano liga

| Grátis (sempre) | Plano da liga |
|---|---|
| Chamada, push de lista aberta e de "entrou na lista" | **Financeiro**: chave Pix, cobranças automáticas, Paguei, confirmação (admin ou comprovante), x/y pagaram |
| Montagem, sorteio, partida ao vivo, nível, Stats | **Caixa** e diária sugerida |
| Procurar quadra e pedir horário | **Lembrete de pagamento** e **lembrete de quem não respondeu** |
| Texto do grupo | **Mensalista/avulso**, **frequência e faltas**, "furo vai para o fim" |

A linha que separa: **o que o grupo usa para jogar é grátis; o que o organizador usa para
administrar é pago.** E o que é pago se paga sozinho: quem usa o financeiro tem o caixa para
pagar o plano.

### Quanto

| Racha | Diárias no mês | Plano por diária |
|---|---|---|
| Semanal, 15 pagantes | 60 | **R$ 0,50** |
| Semanal, 12 pagantes | 48 | R$ 0,62 |
| Duas vezes por semana, 15 pagantes | ~120 | R$ 0,25 |

Meio real por pessoa por racha some no arredondamento da diária: na conta do
[financeiro §5](financeiro.md#5-diária-sugerida), quadra de R$ 250 com o plano dá R$ 17,17 e a
diária sugerida é R$ 18 — o app custa menos que o arredondamento, e ainda sobra caixa.

- **Teste grátis** de 2 meses para toda liga — o bastante para o caixa juntar o primeiro pagamento.
- **Uma liga, um preço**, sem faixa por número de jogadores.
- O plano é **da liga**, não de quem pagou: se o admin muda, o plano continua.
- Pela loja, a comissão (~15% no programa de pequenos desenvolvedores) deixa perto de R$ 25,40 por
  liga por mês; pela web com Pix, quase tudo.

### Como se cobra o plano — regras das lojas

Assinatura de funções do app é **compra digital**, e as lojas têm regra sobre isso. O que se sabe
em 2026-12 (verificar antes de construir, as regras mudam):

- **Apple**: desde junho de 2026, por um acordo com o CADE, apps distribuídos no Brasil podem
  oferecer **pagamento alternativo e link para pagar no site**, ao lado da compra pela Apple. Há
  taxa da Apple também nesse caminho (o percentual final precisa ser conferido) e restrições para
  menores de 18 anos.
- **Google Play**: até a última verificação, o programa de **escolha de faturamento não incluía o
  Brasil**; o caminho padrão dentro do app é o faturamento do Google Play.
- **Recomendação**: vender o plano **pela compra da loja** (simples, confiável, ~15% no programa de
  pequenos desenvolvedores) **e** pela **web com Pix**, onde a regra deixar linkar. O problema
  prático da compra pela loja é que ela fica presa à conta Apple/Google de quem comprou — se o
  admin sai da liga, o plano vai com ele. A web com Pix resolve isso e é o que combina com "o caixa
  paga": um admin paga o plano com o dinheiro do caixa.
- **O que não é compra digital** e não passa pela loja: o dinheiro entre jogadores, a diária, o
  aluguel da quadra, a reserva — são pagamentos de serviço físico.

## 3. Assinatura da quadra

**A quadra só paga para disponibilizar os horários** ([D-232](../decisoes/produto-e-negocio.md#d-232)).
Todo o resto da presença dela no app é grátis.

| Grátis | Plano Quadra (preço a definir) |
|---|---|
| Estar no mapa (inclusive sem dono, criada pelos rachas) | **Publicar horários livres**: a agenda, fixo/avulso, preço por horário |
| Reivindicar e editar o lugar: dados, fotos, quadras, piso, contato | Aparecer nas buscas **com o horário que bate** ("qui 20h · fixo · R$ 240") |
| Nota Google e Raxa | **Receber pedidos de reserva** pelo app (aceitar, recusar, propor outro) |
| Botão de WhatsApp no cartão | Vários gerentes e atendentes na agenda |
| Painel: em quantas buscas apareceu, quantas vezes foi aberta | |

- **Por que só isso**: horário livre é a informação que o organizador procura e que só a quadra
  tem. É por ela que vale pagar; cobrar para simplesmente aparecer no mapa esvaziaria o mapa.
- **A busca continua honesta.** Quadra com horário publicado aparece antes de quadra sem horário
  porque responde à pergunta do organizador ("tem horário qui 20h?"), não porque pagou; **entre as
  que têm horário, a ordem é a distância do grupo** ([quadras §5.4](quadras.md#54-a-ordem-da-lista)),
  sem posição à venda.
- **O painel vende o plano**: a quadra grátis vê "sua quadra apareceu em 38 buscas para qui à
  noite este mês; sem horários publicados, os organizadores só viram o WhatsApp".
- Um horário fixo de racha vale algo como R$ 1.000 por mês para a quadra; um fixo novo por ano já
  paga a assinatura — esse é o argumento.
- Sugestão para começar: **teste grátis** (2–3 meses) para as primeiras quadras, porque o mapa
  precisa de horários antes de a busca ter valor.
- Cobrança: **pela web**, com Pix recorrente, boleto ou cartão (serviço para empresa; o gerente já
  usa o painel web no balcão).

## 4. Fora: comissão e intermediação

O app **não intermedia dinheiro** (D-229): não cobra Pix dos jogadores, não recebe reserva, não tira
taxa de transação. A receita é o Plano da liga e o Plano Quadra. Se um dia voltar a ideia
de contratar goleiro pelo app ([ideias futuras §2](../produto/ideias-futuras.md)), a forma de ganhar
com ela se decide ali.

## 5. O que medir para decidir

- Quantas ligas ativas usam o financeiro quando ele existir, e quantas viram plano depois do teste.
- Quanto o caixa médio sobra por mês (diz se o preço cabe).
- Para quadras: aparições em busca, pedidos e conversão por quadra antes de ligar a cobrança.
- Custo de Google Maps por liga e por busca ([arquitetura §8](arquitetura.md#8-custos-a-medir)).
