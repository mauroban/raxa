# Produtização — do protótipo web ao app nativo

> Parte da documentação do Raxa — índice em [docs/README.md](../README.md).
> **Estado: proposta (2026-12-09).** Nada aqui está construído. É a especificação de trabalho do
> produto que sai do protótipo; cada parte vira D-NN, RF e documento de produto quando for
> decidida de vez. O registro da direção está em [D-228](../decisoes/produto-e-negocio.md#d-228).
> O que já existe (motor, chamada, montagem, partida ao vivo, Stats) **não muda de regra**: a
> especificação do jogo continua em [docs/produto](../produto/).

## 1. A tese em uma frase

**Racha morre quando o organizador cansa, ou quando falta quadra.** O protótipo já tirou do
organizador a parte do jogo (chamada, times, placar, nível). O produto tira o resto — **dinheiro,
cobrança, faltas e lugar para jogar** — e é pago por quem ganha com isso: o próprio caixa do racha
e as quadras.

## 2. O que muda em relação ao protótipo

| Hoje (protótipo) | Produto |
|---|---|
| Página web (`index.html`) que calcula tudo no navegador, sem notificação | Apps nativos **Android (Kotlin)** e **iOS (Swift)**, finos, com push; **o motor vira API no servidor**; a web fica para convite e para o painel da quadra |
| Conta = usuário + senha, só jogador | Conta pessoal com login por telefone/Apple/Google; **dois perfis de uso: jogador e gerente de quadra** |
| Nenhum dinheiro no app | **Financeiro da liga**, sem o app tocar no dinheiro: chave Pix, "Paguei", confirmação pelo admin ou pelo comprovante, **x/y pagaram**, **caixa** transparente |
| Endereço da quadra tentado e desfeito (D-183) | **Quadras no mapa** (Google Maps): estabelecimentos, horários livres, preço, nota, **busca pela quadra que fica perto da maioria** |
| "Confirmou e não veio" só no fim do racha | **Frequência e faltas** por jogador para o organizador, lembretes automáticos |
| Grátis, sem receita | **Plano da liga, R$ 29,90/mês** (pago pelo caixa — ~R$ 0,50 a mais por pessoa por racha) e **Plano Quadra** (para publicar horários) |

## 3. Os documentos

| Documento | O que especifica |
|---|---|
| [contas.md](contas.md) | Conta pessoal, os dois perfis (jogador, gerente de quadra), estabelecimento, login, migração das contas atuais, exclusão de conta |
| [organizador.md](organizador.md) | O que o app faz pelo admin do racha: chamada com push, lembretes, mensalista/avulso, frequência e faltas |
| [financeiro.md](financeiro.md) | Preço da quadra pelo admin, diária sugerida, chave Pix, quem confirma o pagamento (admin ou comprovante), x/y pagaram, caixa |
| [quadras.md](quadras.md) | Estabelecimento e quadras, "quadra sem dono" e reivindicação, agenda e preço, busca perto da maioria, Google Maps, notas, pedido de reserva |
| [monetizacao.md](monetizacao.md) | Plano da liga (R$ 29,90), Plano Quadra (publicar horários), as contas, regras das lojas (Apple/Google) |
| [arquitetura.md](arquitetura.md) | Apps nativos finos, motor como API no servidor, backend, sem sinal, push, mapas, arquivos, LGPD, custos |

## 4. Fases

Cada fase entrega algo que se usa sozinho. A ordem segue o que já foi anotado em
[ideias futuras §4](../produto/ideias-futuras.md): primeiro a base usando de graça, depois a quadra
pagando para mostrar os horários. Dinheiro nunca passa pelo app (D-229).

| Fase | Entrega | Por que nessa ordem |
|---|---|---|
| **0 — Fundação** | Motor do protótipo virando API no servidor, provado igual por vetores; conta nova com telefone/Apple/Google; migração das ligas e contas atuais | Os apps são finos: sem a API do motor, não há o que desenhar |
| **1 — App do racha** | Paridade com o protótipo nos apps nativos + push (lista abriu, lembrete, saiu da espera) + frequência e faltas + mensalista/avulso | É o que traz o grupo inteiro para o app; sem isso nada do resto tem público |
| **2 — Financeiro** | Chave Pix, Paguei, confirmação (admin ou comprovante), x/y pagaram, caixa, diária sugerida; **Plano da liga** (R$ 29,90) começa a ser cobrado | É a dor nº 2 do organizador e paga o app (o caixa paga a assinatura) |
| **3 — Quadras** | Quadras no mapa (sem dono, criadas pelos rachas), reivindicação pelo gerente, busca perto da maioria; **Plano Quadra**: publicar horários livres e receber pedidos | Precisa de rachas usando (demanda) para a quadra ter motivo de pagar para mostrar os horários |
| depois | Contratar goleiro/jogador, nível entre ligas ([ideias futuras §2](../produto/ideias-futuras.md)) | Depende de densidade de ligas com jogadores em comum |

## 5. Decisões

**Decididas pelo dono (2026-12-09):**

- **O app não toca no dinheiro** ([D-229](../decisoes/produto-e-negocio.md#d-229)) — nem agora nem depois: sem QR gerado, sem cobrança integrada, sem
  intermediar. Mostra a chave Pix; o admin confirma quem pagou, ou, se a liga ligar, o comprovante confirma sozinho ([financeiro](financeiro.md)).
- **O admin define o preço da quadra**; o app sugere a diária a partir dele.
- **Caixa transparente, dívida privada**: todos veem o caixa e "x/y pagaram"; só os admins veem
  os nomes de quem falta ([financeiro §6](financeiro.md#quem-vê-o-quê)).
- **Plano da liga: R$ 29,90/mês**, pago pelo caixa ([monetização §2](monetizacao.md#2-plano-da-liga)).

- **Gerente de quadra é papel da mesma conta**, não outra conta ([D-230](../decisoes/produto-e-negocio.md#d-230), [contas §2](contas.md#2-dois-perfis-de-uso-uma-conta)).
- **O motor vira API no servidor**, com o código do protótipo; os apps são finos ([D-231](../decisoes/produto-e-negocio.md#d-231), [arquitetura §2](arquitetura.md#2-o-motor-no-servidor)).
- **A quadra só paga para disponibilizar os horários**; estar no mapa é grátis ([D-232](../decisoes/produto-e-negocio.md#d-232), [monetização §3](monetizacao.md#3-assinatura-da-quadra)).

**Ainda em aberto:**

1. **Preço do Plano Quadra** e se as primeiras quadras têm teste grátis.
2. **Onde o motor roda**: Edge Function do Supabase ou serviço Node sempre ligado — medir com o
   racha ao vivo antes de escolher ([arquitetura §2](arquitetura.md#como-roda)).
