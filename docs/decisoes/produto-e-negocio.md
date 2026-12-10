# Decisões — produto e negócio

> Parte das [decisões](README.md). Direção do produto fora do jogo em si: plataforma, tipos de
> conta, dinheiro, quadras e monetização. A especificação está em [produtização](../produtizacao/README.md).

<a id="d-228"></a>
### D-228 · Produtizar: apps nativos, conta com perfil de jogador e de gerente de quadra, financeiro da liga e quadras no mapa — especificação aberta
**Quando:** 2026-12-09.
**O quê:** o dono definiu a direção do produto que sai do protótipo: apps **nativos** (Android em
Kotlin, iOS em Swift); contas melhor definidas com **dois tipos de uso, jogador e gerente de
quadra**; ferramentas para o **organizador** (confirmação, sorteio, quem jogou quando, quem
confirmou e faltou); **pagamentos** (chave Pix, QR na tela do admin, confirmação por comprovante ou
por um admin) e **caixa do racha**; **quadras** com horários livres e preço, no Google Maps, com
distância e nota, priorizando a quadra perto da maioria dos jogadores. Monetização pensada em
duas frentes: cada atleta paga um pouco a mais por racha e o caixa cobre a assinatura do app; e
as quadras pagam para estar listadas. A especificação foi escrita como **proposta** em
`docs/produtizacao/` (contas, organizador, financeiro, quadras, monetização, arquitetura), com
recomendações e as decisões em aberto listadas no README dela.
**Por quê:** o protótipo resolveu o jogo (chamada, times, partida, nível); o que ainda cansa o
organizador é dinheiro, cobrança, faltas e lugar para jogar ([ideias futuras §0](../produto/ideias-futuras.md)),
e é aí que está quem pagaria pelo app sem pôr o jogo atrás de pagamento.
**Recomendações registradas (a confirmar):** gerente de quadra como vínculo da mesma conta com um
estabelecimento, não como conta separada; o "a mais" por racha sai do **arredondamento para cima
da diária sugerida**, e o Plano da liga é pago pelo caixa (o financeiro foi simplificado e decidido
no mesmo dia, [D-229](#d-229)); quadra **nunca paga para subir na busca**. Decididos depois, no
mesmo dia: gerente de quadra como papel ([D-230](#d-230)), motor no servidor ([D-231](#d-231)) em
vez do núcleo Kotlin Multiplatform recomendado aqui, e a quadra pagando só para publicar horários
([D-232](#d-232)).
**Descartado (por enquanto):** cobrar do jogador individualmente; destaque pago na busca de quadra;
motor escrito duas vezes (diverge).
**Onde:** [docs/produtizacao/](../produtizacao/README.md) · nada no código ainda ·
[ideias futuras](../produto/ideias-futuras.md) aponta para a especificação.

<a id="d-229"></a>
### D-229 · Financeiro simples: o app não toca no dinheiro; chave Pix; confirmar pelo comprovante é opção da liga (padrão: o admin confirma); caixa transparente, dívida privada; Plano da liga R$ 29,90
**Quando:** 2026-12-09.
**O quê:** o dono simplificou a primeira proposta do financeiro:
- **O admin define o preço da quadra** (por racha); o app sugere a diária a partir dele e do
  plano, arredondando para cima.
- **O app não gera QR nem intermedia pagamento** — nem numa fase futura. Mostra a **chave Pix** e
  o nome de quem recebe; o jogador toca **Paguei** (comprovante opcional).
- **Quem confirma é escolha da liga** (Ajustes → Pagamentos → **Confirmar pelo comprovante**).
  **Desligado, o padrão:** tudo na mão do admin — lista A conferir, um toque por nome ou
  **Confirmar todos**. **Ligado:** o jogador envia o comprovante, o app lê no aparelho e confere
  valor, recebedor, data e **ID da transação/imagem inéditos na liga**; batendo, vira pago sozinho;
  não batendo, vai para o admin. O admin desfaz qualquer confirmação nos dois modos.
- **Caixa transparente, dívida privada**: todos veem o caixa e **"x/y pagaram"** em cada racha;
  só os admins veem os nomes de quem falta. O texto do grupo leva só a contagem.
- **Sem papel de tesoureiro**: o dinheiro é dos admins.
- **Plano da liga: R$ 29,90/mês**, pago pelo caixa — ~R$ 0,50 por pessoa por racha num racha
  semanal de 15.
**Por quê:** a dor é saber quem pagou, não mover dinheiro. O grupo é de amigos e golpe tende a não
existir; o que o comprovante resolve é o engano e o trabalho do admin, e por isso é opcional — o
padrão é o que já se faz hoje, o admin confirmando. Intermediar traria taxa por Pix,
contrato com instituição de pagamento, cadastro de recebedor e risco regulatório, para resolver um
problema que a chave Pix e o comprovante já resolvem. Expor quem deve no grupo é humilhação
(princípio 11); a contagem basta para pressionar, e o lembrete do app cobra cada um em particular.
**Descartado:** QR estático gerado pelo app e QR na tela do admin (a chave copiada resolve);
cobrança por instituição de pagamento com confirmação automática e comissão (fase 4 da primeira
proposta); tesoureiro como marca à parte; lista de devedores no texto do grupo como opção; preços
de R$ 14,90 a R$ 39,90 da primeira proposta; checagens antifraude (ID coerente com data e banco,
pagador conhecido) e conferência pelo Open Finance — desenhadas e tiradas no mesmo dia: golpe
entre amigos é raro, e o que sobra é trabalho de admin que ninguém pediu.
**Onde:** [Financeiro](../produtizacao/financeiro.md) · [Monetização §2 e §4](../produtizacao/monetizacao.md) ·
[Produtização §5](../produtizacao/README.md) · nada no código ainda.

<a id="d-230"></a>
### D-230 · Gerente de quadra é papel da mesma conta, não outro tipo de conta
**Quando:** 2026-12-09.
**O quê:** toda conta é jogador; gerente de quadra é um **vínculo da conta com um
estabelecimento** (papéis dono, gerente, atendente). Quem é gerente troca entre os modos
**Jogador** e **Quadra** com um toque. O cadastro pergunta "Você joga ou tem quadra?" só para
decidir a primeira tela.
**Por quê:** dono de quadra joga bola e muitas vezes organiza o racha da própria quadra; o
estabelecimento tem mais de uma pessoa atendendo e dados que não são de ninguém (cobrança,
endereço, horários). Duas contas obrigariam dois logins, e o funcionário que sai levaria a quadra.
**Descartado:** conta tipo "quadra" sem perfil de jogador; quadra como uma liga especial.
**Onde:** [Contas §2](../produtizacao/contas.md#2-dois-perfis-de-uso-uma-conta) · nada no código ainda.

<a id="d-231"></a>
### D-231 · O motor vira API no servidor; os apps nativos são finos
**Quando:** 2026-12-09.
**O quê:** no produto, nível, chance, montagem, fila, chamada, Stats e o financeiro derivado são
calculados **no servidor**, por um módulo TypeScript que nasce do motor do protótipo (o código
acima de `@@FIM-DO-MOTOR@@`). Os apps Android e iOS gravam fatos e mostram o que a API devolve; sem
sinal, mostram a última foto, só leitura. Derivados ficam num cache descartável no servidor.
**Revê** D-16/D-21 só no **onde**: o derivado continua sem ser fonte de verdade, recalculável dos
fatos a qualquer momento; deixa de ser calculado no aparelho.
**Por quê:** (1) uma implementação só e sem porte — o motor já roda fora do navegador nos testes,
então nenhum Kotlin e Swift precisa dar o mesmo número; (2) o número fica secreto de verdade: hoje
o navegador recebe todos os fatos e calcula o Elo de todos, e com a API cada papel recebe só o que
pode ver (princípio 1, D-52, RNF-05); (3) mudar K, margem ou cansaço não depende de atualizar o
app; (4) abre o nível entre ligas. O custo — precisar de rede para gravar — já existe: sem sinal
há 20 s o app é só leitura (D-104).
**Descartado:** núcleo Kotlin Multiplatform nos apps (porte inteiro do motor, e o Elo continuaria
no aparelho); motor JS embutido nos apps (ponte ruim, mesmo problema de segredo); escrever o motor
em Swift e em Kotlin (diverge).
**Em aberto:** Edge Function do Supabase ou serviço Node sempre ligado — medir com o racha ao vivo.
**Onde:** [Arquitetura §2](../produtizacao/arquitetura.md#2-o-motor-no-servidor) · nada no código
ainda; a régua é `scripts/vetores.py` (a criar), com `test.py` e `converge.py` rodando contra o módulo.

<a id="d-232"></a>
### D-232 · A quadra só paga para disponibilizar os horários
**Quando:** 2026-12-09.
**O quê:** estar no mapa, reivindicar e editar o lugar, nota, WhatsApp e o painel de aparições são
grátis. O **Plano Quadra** é o que permite **publicar horários livres** (agenda, fixo/avulso, preço
por horário), aparecer na busca com o horário que bate e receber **pedidos de reserva**. Preço a
definir.
**Por quê:** horário livre é a informação que o organizador procura e que só a quadra tem; é por
ela que vale pagar. Cobrar para aparecer no mapa esvaziaria o mapa, que começa com as quadras
criadas pelos próprios rachas.
**Descartado:** a primeira proposta (fase 3 inteira grátis e plano depois, com pedidos e painel
completo como o pago); cobrar por posição na busca. Entre as quadras com horário, a ordem continua
sendo a distância do grupo.
**Onde:** [Monetização §3](../produtizacao/monetizacao.md#3-assinatura-da-quadra) ·
[Quadras](../produtizacao/quadras.md) (QD-11, QD-13) · nada no código ainda.
