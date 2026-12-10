# O organizador — tirar o trabalho das costas de quem administra o racha

> Parte da [produtização](README.md). **Proposta (2026-12-09).** Parte do problema já foi resolvida
> no protótipo e continua como está: [chamada](../produto/confirmacao-de-presenca.md),
> [montagem de times](../produto/fluxo-do-racha.md), [regras de quadra](../produto/regras-do-racha.md).
> Aqui está o que o app nativo acrescenta.

## 1. O trabalho do organizador, e quem faz cada parte

| Tarefa da semana | Hoje (WhatsApp + protótipo) | No produto |
|---|---|---|
| Abrir a lista | O protótipo abre sozinho | Igual, e **avisa** todo mundo por push |
| Cobrar quem não respondeu | Organizador marca um por um no grupo | **Lembrete automático** para quem costuma ir e não respondeu |
| Fechar os times / goleiro | Organizador conta nomes | O app diz quantos faltam e sugere a quem chamar ([ideias futuras §0](../produto/ideias-futuras.md)) |
| Sortear os times | Protótipo | Igual (o motor é o mesmo) |
| Saber quem joga quando | Protótipo (presença) | + **frequência** e **faltas** por pessoa |
| Cobrar e anotar pagamento | Caderno, planilha, memória | [Financeiro](financeiro.md) |
| Achar quadra | Telefone, Instagram, indicação | [Quadras](quadras.md) |

## 2. Notificações

O protótipo é uma página e não avisa nada (está em "ficou de fora, de propósito" na
[chamada §7](../produto/confirmacao-de-presenca.md)). No app nativo, push é a função que mais tira
trabalho do organizador. Cada aviso é uma frase que diz o próximo passo, e tocar nele abre a tela
onde o passo se faz.

| Aviso | Para quem | Quando |
|---|---|---|
| **A lista de qui abriu** | Membros com perfil na liga | Na abertura |
| **Você ainda não respondeu para qui** | Quem foi a 2 ou mais dos últimos 4 rachas e não respondeu | Horário escolhido pelo admin (padrão: 24 h antes) |
| **Você entrou na lista da linha** | Quem estava na espera e subiu | Na hora |
| **Faltam 2 na linha e 1 no gol** | Admin e quem lança | Horário escolhido pelo admin (padrão: 6 h antes) |
| **mauro confirmou você na linha** | Quem foi confirmado por outro | Na hora (é o "Confirmo" da D-178) |
| **Racha de qui cancelado** | Quem estava na lista | Na hora |
| **Pagamento do racha de qui: R$ 18** | Quem jogou e não pagou | Fim do racha + lembrete (ver [financeiro](financeiro.md)) |

- Cada pessoa desliga cada tipo, por liga. O admin não força aviso em ninguém.
- **Sem aviso no meio do racha** (patente é assunto de fim de racha, princípio 2) e nada de aviso
  de "subiu de nível".
- O texto para o grupo do WhatsApp continua: o grupo é espelho do app, e nem todo mundo vai
  instalar.

## 3. Mensalista e avulso

Muitos rachas funcionam assim e o app precisa saber, porque muda a lista **e** a cobrança:

- **Mensalista** paga o mês e tem vaga garantida: entra na lista **já confirmado** quando ela abre
  e só precisa dizer **Não vou** se faltar. Na lista, aparece primeiro.
- **Avulso** (diarista) confirma toda semana e paga por racha. Entra nas vagas que sobram depois
  dos mensalistas.
- **Isento** — não paga (muito racha não cobra goleiro, ou o dono da quadra joga de graça). Entra
  na lista como avulso.

O vínculo é da pessoa **na liga**, escolhido pelo admin na ficha (padrão: avulso). Uma liga que não
usa mensalista simplesmente não vê nada disso — tudo avulso é exatamente o comportamento de hoje.

**Regra da lista com mensalistas:** a lista continua sendo uma fila só por ordem de chegada; o
mensalista "chega" na abertura. Mensalista que disse **Não vou** e depois volta entra no fim, como
qualquer um (trocar de ideia é confirmação nova, a regra de uma frase).

## 4. Frequência e faltas

O fim do racha já mostra **Confirmou e não veio**, **Confirmado por outro e não veio** e **Saiu em
cima da hora** (D-171, D-178). O produto junta isso no tempo:

- Na ficha do jogador, **para admin e moderador**: presença nos últimos 8 rachas (bolinhas), e
  quantas vezes **confirmou e não veio** e **saiu em cima da hora** no período.
- Em Jogadores, um card **Frequência** para o admin: quem mais vem, quem sumiu (não vem há 4+
  rachas — o candidato a ser chamado de volta ou arquivado), quem mais fura.
- **Nada disso aparece para os outros jogadores** e não vira ranking público: expor quem fura
  vira humilhação no grupo (princípio 11). Quem fura vê os próprios números na própria ficha.

**Opção da liga, desligada por padrão: furo tem consequência.** Quem confirmou e não veio entra na
próxima lista **no fim da fila** (a confirmação dele conta como chegada uma hora depois da
abertura). É a regra que muitos grupos já aplicam de cabeça; o app só a aplica igual para todos.
Confirmado por outro e não veio **não** conta como furo (talvez nem soubesse, D-178).

## 5. Sorteio e montagem

Sem mudança de regra. O que muda é só a plataforma: o motor é o mesmo, agora como API no servidor
([arquitetura §2](arquitetura.md#2-o-motor-no-servidor)), e a montagem, a fila e a partida
ao vivo continuam as das [regras do racha](../produto/regras-do-racha.md). O sorteio puramente
aleatório continua existindo para quem prefere.

## 6. Quadra e horário do racha

A chamada passa a ter **onde**: a quadra (um lugar do Google Maps, [quadras](quadras.md)) entra no
cartão do próximo racha, com **Como chegar** (abre o app de mapas do telefone) e no texto do grupo.
É o que foi tentado e desfeito na D-183, agora com o Google Places. Liga com mais de um dia na
semana tem quadra por ocorrência.

## 7. Requisitos (rascunho)

- **OR-01** Push por liga e por tipo, desligável pela pessoa; tocar abre a tela do próximo passo.
- **OR-02** Lembrete para quem costuma ir e não respondeu; aviso ao admin de quantos faltam.
- **OR-03** Mensalista / avulso / isento por pessoa na liga; mensalista entra confirmado na abertura.
- **OR-04** Frequência e faltas na ficha e num card do admin; nunca públicos.
- **OR-05** Opção "furo vai para o fim da próxima lista", desligada por padrão.
- **OR-06** Quadra (lugar do Google) por ocorrência da chamada, com "Como chegar" e no texto do grupo.
