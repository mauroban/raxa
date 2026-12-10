# Contas — jogador e gerente de quadra

> Parte da [produtização](README.md). **Proposta (2026-12-09); gerente de quadra como papel da mesma
> conta decidido pelo dono ([D-230](../decisoes/produto-e-negocio.md#d-230)).** O que vale hoje está em
> [Contas, perfis e permissões](../produto/contas-e-permissoes.md); o que muda está aqui.

## 1. A conta é da pessoa

Regra que já vale e não muda: **a conta é pessoal, não da liga nem da quadra.** Ninguém — dono da
liga, admin, dono do estabelecimento — ganha poder sobre a conta de outra pessoa: não troca senha,
não troca telefone, não apaga. O que o admin controla é o **vínculo** da conta com a liga
(aprovar, tirar, dar papel), como hoje. O mesmo vale para a quadra: o dono do estabelecimento
controla quem é gerente **do estabelecimento**, nunca a conta de ninguém.

Dentro da liga continua tudo igual: **uma conta = um perfil de jogador por liga**, perfil sem dono
é o caso normal, "Quem é você nesta liga?" assume o perfil com o histórico.

## 2. Dois perfis de uso, uma conta

Os dois tipos de uso, **jogador** e **gerente de quadra**, são **papéis da mesma conta**, e não
duas contas diferentes (D-230):

- **Todo mundo é jogador.** Criar conta já dá acesso às ligas, à chamada, aos Stats.
- **Gerente de quadra é um vínculo com um estabelecimento.** A conta cria o estabelecimento (ou
  reivindica um que já existe, [quadras §2](quadras.md#2-quadra-sem-dono-e-reivindicação)) ou é
  convidada por quem já gerencia. A partir daí aparece o **modo Quadra**.
- **No cadastro, a primeira pergunta é "Você joga ou tem quadra?".** Ela só decide a primeira tela
  (quem tem quadra cai no cadastro do estabelecimento), não trava nada depois.

**Por quê:** dono de quadra joga bola (e muitas vezes organiza o racha da própria quadra);
estabelecimento tem mais de uma pessoa atendendo (dono, gerente, funcionário da noite); e o
estabelecimento tem dados que não são de pessoa nenhuma (CNPJ ou CPF de cobrança, endereço,
fotos, horários, assinatura). Com duas contas separadas, a mesma pessoa teria dois logins e o
funcionário que sai levaria a quadra com ele.

**Descartado:** conta tipo "quadra" sem perfil de jogador (obriga dois logins); quadra como uma
liga especial (mistura dado de negócio com dado de jogo e quebra "patente por liga").

### Como o app mostra os dois modos

- Quem só joga nunca vê nada de quadra além do mapa de quadras (que é do organizador).
- Quem é gerente tem, no topo de Ajustes, a troca **Jogador ↔ Quadra** (um toque; lembra o último
  usado no aparelho). O modo Quadra tem navegação própria: **Agenda · Pedidos · Quadras · Painel ·
  Ajustes** ([quadras §4](quadras.md#4-o-modo-quadra-o-que-o-gerente-faz)).
- O painel da quadra também existe **na web** (o gerente costuma estar no balcão, no computador).

### Papéis no estabelecimento

| Papel | Pode |
|---|---|
| **Dono** | Tudo: dados do estabelecimento, quadras, preços, horários, assinatura e cobrança, gerentes |
| **Gerente** | Agenda, horários livres, aceitar/recusar pedido, preços; não mexe na assinatura nem em gerentes |
| **Atendente** | Ver a agenda e marcar horário como ocupado (quem atende o telefone no balcão) |

Estabelecimento nunca fica sem dono, como a liga nunca fica sem admin. Passar o dono adiante é
ação explícita com confirmação.

## 3. Papéis na liga — o que entra

Continuam **Admin · Moderador · Lançador · Jogador** ([contas e permissões §5](../produto/contas-e-permissoes.md)).
Nenhum papel novo: o dinheiro é dos **admins** (qualquer admin confere comprovante, marca pago e
lança despesa — [financeiro](financeiro.md)). Quem cobra no grupo vira admin.

- **Organizador** é o nome de produto para o admin da liga nos textos de loja e onboarding
  ("Organize seu racha"). Na tela continua **Admin**, que é o que o grupo já entende.

## 4. Login

| Método | Por quê |
|---|---|
| **Telefone (código por SMS ou WhatsApp)** | No Brasil o racha vive no WhatsApp; o telefone é o que todo mundo tem e o que o organizador conhece. Também é o que permite achar "quem do grupo já tem conta" |
| **Entrar com Apple** | Obrigatório na App Store quando se oferece login de terceiros (Google) |
| **Entrar com Google** | O padrão no Android |

- O **@usuário** continua existindo (é como a pessoa aparece para quem não tem o telefone dela) e
  é escolhido depois do primeiro login, sugerido a partir do nome.
- Telefone nunca aparece para outros membros. Serve para login e, se a pessoa permitir, para o
  organizador achá-la ao convidar.
- **Recuperação de conta** (hoje em aberto) se resolve pelo próprio método de login: quem entra
  por telefone recupera pelo telefone; quem entra por Apple/Google, pela conta deles. Não existe
  "o admin reseta" (§1: a conta é da pessoa).

## 5. Convite e entrada na liga

O que a v2 do protótipo já previa ([contas e permissões §3](../produto/contas-e-permissoes.md)),
agora com o que o app nativo permite:

- **Link de convite** abre o app (ou a loja, e depois o app) direto no pedido de entrada da liga,
  já com o perfil reservado quando o admin convidou alguém específico ("você é o Bruninho, 42
  partidas, Prata 2"). Na web, a página do link só explica e manda para a loja.
- **Convidar pelo contato**: o organizador escolhe gente da agenda do telefone; quem já tem conta
  recebe o convite no app, quem não tem recebe o link pelo WhatsApp. A agenda **não** sobe para o
  servidor: só o telefone de quem foi escolhido, para casar com uma conta.
- Regra que não muda: **ninguém entra sem aceitar, e ninguém entra sem o admin querer.**

## 6. Migração das contas do protótipo

- Toda conta atual (usuário + senha) continua entrando **uma vez** com usuário e senha no app novo,
  e o app pede para ligar um telefone, Apple ou Google. Depois disso, usuário e senha deixam de
  existir para ela.
- Ligas, perfis, vínculos, papéis e histórico migram sem mudar nada (são fatos; o nível é
  recalculado no aparelho).
- Prazo: o login antigo fica aberto por alguns meses; depois disso, quem não migrou pede ajuda ao
  suporte, que confere pelo admin da liga **quem é** — o suporte nunca entrega conta a pedido do
  admin.

## 7. Apagar a conta

As lojas exigem que dê para apagar a conta de dentro do app. O que acontece:

- A conta, o telefone, o e-mail, a localização e os comprovantes enviados por ela somem.
- O **perfil de jogador fica na liga, sem dono**, com o histórico — partidas são da liga, e
  apagar um perfil mudaria o nível de todo mundo que jogou com ele (D-128). Se a pessoa pedir, o
  apelido vira "Ex-jogador N" (anonimizar em vez de apagar).
- Quem é dono de liga com outros membros ou dono de estabelecimento precisa passar a posse antes.
- Pagamentos confirmados continuam no caixa da liga (é registro contábil do grupo), com o nome
  anonimizado se pedido.

## 8. Requisitos (rascunho)

- **CT-01** Login por telefone (código), Apple e Google; @usuário único escolhido depois.
- **CT-02** Uma conta pode ser jogador em várias ligas e gerente em vários estabelecimentos.
- **CT-03** Troca de modo Jogador ↔ Quadra em um toque, só para quem é gerente.
- **CT-04** Papéis do estabelecimento: dono, gerente, atendente; sempre há um dono.
- **CT-05** O financeiro da liga é dos admins; não há papel de tesoureiro.
- **CT-06** Convite por link com perfil reservado e por contato da agenda, sem subir a agenda.
- **CT-07** Migração de usuário + senha para o login novo, uma vez, sem perder vínculo.
- **CT-08** Apagar conta pelo app; perfil fica sem dono; anonimizar o apelido a pedido.
- **CT-09** Nenhum papel (admin, dono da liga, dono da quadra, suporte a pedido de terceiro) altera
  credencial de outra conta.
