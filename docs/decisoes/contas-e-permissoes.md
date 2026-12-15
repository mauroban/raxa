# Decisões · Contas, perfis e permissões

> Membro = jogador, entrada na liga, papéis, admin no servidor, juntar cadastros, apagar liga.
> Índice de todas as decisões e regra de registro em [README.md](README.md).

---

<a id="d-19"></a>
### D-19 · Um membro é um jogador — e só um
**18/08/2026.** Dentro de uma Liga, uma conta corresponde a exatamente um perfil. Garantido no banco
(`unique (liga_id, player_id)` em `liga_members`), não na tela.
**Por quê:** é o que faz "quantas vezes joguei contra o Rodrigo" ter uma resposta única.
**Onde:** [Contas e permissões §1](../produto/contas-e-permissoes.md) · [Banco de dados §4](../tecnico/banco-de-dados.md) · RF-09.2b.

<a id="d-20"></a>
### D-20 · Três caminhos para entrar, uma regra só
**18/08/2026.** Link de convite (vence em 7 dias, revogável), código de 6 caracteres (gera pedido para o
admin aprovar, salvo se a liga ligar *entrada livre*) e busca por `@usuário` com convite direto de uso
único. **Ninguém entra sem aceitar e sem o admin abrir a porta.** O admin tem controle total sobre
membros, e remover um membro não apaga o jogador nem o histórico.
**Onde:** [Contas e permissões §3](../produto/contas-e-permissoes.md)/7.4 · [Banco de dados §5](../tecnico/banco-de-dados.md) · RF-01.6* e RF-09.8/9.9/9.10/9.11.

<a id="d-22"></a>
### D-22 · Revisar é do admin; o primeiro perfil vinculado é o admin
**28/08/2026.** Corrigir resultado, anular, apagar partida do histórico, corrigir patente e mudar
permissão são ações **só de admin**. Contestar continua aberto a todo membro. Desfazer a última
partida do racha em andamento continua de quem está lançando.
Enquanto **ninguém** vinculou um perfil, todo mundo é admin (senão a liga nasce trancada). O **primeiro**
a vincular vira admin automaticamente, e a liga **nunca fica sem admin**: o último não pode ser rebaixado.
**Por quê:** revisão aberta a qualquer membro fazia duas pessoas anularem uma partida e qualquer um
reescrever o resultado. Sem a regra do primeiro, o criador da liga virava "lançador" ao se vincular e
ninguém mais tinha poder de revisão.
**Limite conhecido:** a checagem é na interface; no banco qualquer membro ainda grava a liga inteira
(ver README "Estado" e [Banco de dados](../tecnico/banco-de-dados.md)).
**Onde:** `souAdmin`, `A.claim`, `A.setRole`, `A.review`… · Ajustes → **Membros** · smoke "assumir perfil".

<a id="d-26"></a>
### D-26 · Código gera pedido; o admin aprova
**28/08/2026.** Digitar o código da liga não entra mais direto: cria um pedido em `league_requests`.
O admin vê o pedido no card **Membros** (primeiro da lista, "pediu para entrar") e aprova ou recusa;
quem pediu vê "Aguardando aprovação" na home e, aprovado, a liga aparece sozinha (Realtime em
`league_members`, RLS entrega só o próprio vínculo). O mesmo canal avisa quem foi removido.
**Por quê:** o código vaza (print no grupo, encaminhado) e qualquer um entraria numa liga que grava
o documento inteiro. Um racha tem dono; entrada é decisão dele. Sem "entrada livre" por enquanto —
se um grupo grande sentir falta, vira ajuste da liga.
**Onde:** `join_league` (devolve `{status}`), `my_requests`, `approve_request`/`reject_request`,
`league_accounts` (coluna `pending`), `PEND`, `A.doJoin`/`accApprove`/`accReject`, `watch()`.

<a id="d-27"></a>
### D-27 · Quem entra é Jogador; Lançador é dado pelo admin
**28/08/2026.** Papel padrão de jogador novo (e de conta sem perfil vinculado) passa de Lançador para
**Jogador** — só leitura, contestação e vincular o próprio perfil. O admin promove a Lançador quem
conduz o racha. Editor continua corrigindo resultado; Ajustes são só do admin.
**Por quê:** com entrada por código e aprovação, a liga vai ter gente que só quer ver o próprio nível.
Todo mundo podendo mexer em presença, times e placar é convite para bagunça acidental — e "lançar"
é responsabilidade de quem está com o celular na quadra, não de quem entrou.
**Como:** a checagem é uma só, no despachante de cliques (`ACOES_LANCAR`, `ACOES_ADMIN`): botão
aparece, mas para Jogador responde com um aviso. Liga nova sem vínculo continua com todo mundo admin.
Jogadores já existentes com papel Lançador não mudam.
**Onde:** `meuPapel`, `podeLancar`, `mkPlayer`/`migPlayer`, despachante de `click`/`change`.

<a id="d-62"></a>
### D-62 · Papel de admin vale no servidor — e a migração para de travar leitura
**31/08/2026.** Quatro correções no `schema.sql` (rodar de novo no SQL Editor): **(1)**
`is_league_admin` passa a ler os jogadores de **`league_players`** (`data->>'owner'`,
`data->>'role'`, ignorando `deleted`) em vez de `leagues.data` — a migração esvazia `data`, então a
regra "enquanto ninguém vinculou, todo membro é admin" disparava sempre e **qualquer membro
aprovava/removia contas pelo console**. **(2)** `migrate_league` sai **antes** do `select … for
update` quando a liga já migrou, e só roda para membro — antes, todo `league_delta` pegava lock
exclusivo na linha da liga e serializava os aparelhos do racha (12 celulares reagindo ao mesmo
evento de realtime entravam em fila). **(3)** o `save_league` legado (documento único) é dropado:
gravava em `leagues.data` (que o `league_delta` ignora) e bumpava a versão — cliente antigo ou
chamada maliciosa mandava todo mundo para o loop de conflito. **(4)** a policy `profiles_read`
deixa de ser `using (true)`: cada um lê só o próprio perfil, porque o username é metade da
credencial (o e-mail de login é derivado dele) e a lista completa vazava para qualquer conta.
**Por quê:** o cliente esconde os botões pelo papel, mas RPC se chama pelo console; a fronteira que
o servidor prometia (só admin gerencia contas) não existia de fato.
**Descartado:** checar papel também no `save_parts` — jogador legitimamente grava (contestação,
assumir o próprio perfil), e separar o que cada papel pode mudar exige validar o conteúdo do diff
(o esquema relacional de [Banco de dados](../tecnico/banco-de-dados.md)); ficou registrado como limitação em [Deploy](../tecnico/deploy.md).
**Onde:** `supabase/schema.sql` (`is_league_admin`, `migrate_league`, drop `save_league`,
`profiles_read`) · [Deploy](../tecnico/deploy.md) (§1.2 e "O que esperar") · sem teste novo: o Supabase falso de
`sync.py` só emula o dono-como-admin, e a regra nova é SQL puro.
**Correção no mesmo dia:** o script ainda guardava as versões superadas de `join_league` (retornava
`leagues`) e `league_accounts` (sem `pending`) antes das definitivas — num banco já migrado o
`create or replace` delas quebrava com `cannot change return type`, violando o "pode rodar de novo".
Só a versão definitiva de cada uma fica no arquivo; a promessa de idempotência voltou a valer.

<a id="d-85"></a>
### D-85 · Membros sai da aba Jogadores: papel na linha da escada, e um card só de pendências
**01/09/2026.** O card Membros respondia três coisas: quem tem conta e com que papel, "você é X",
e — para o admin — pedidos para entrar e contas sem jogador. As duas primeiras cabem na linha do
jogador e na ficha: quem tem conta com papel acima de jogador leva o **badge do papel** (ADMIN /
EDITOR / LANÇADOR) ao lado do nome; quem tem conta e é só jogador, o pontinho; a ficha já diz
`@usuário · papel`. O que **não cabe na linha de ninguém** é o que ainda não é jogador: pedido
pendente e conta solta. Isso virou o card **Pendências**, só para o admin e só quando há o que
fazer (senão não aparece). Enquanto ninguém vinculou conta, um lembrete para todos ("abra o seu
nome e toque em Este perfil sou eu; enquanto isso todo mundo é admin"). A aba Jogadores volta a
ser uma pergunta só: quem é de que nível.
**Descartado:** manter a lista completa de contas para o admin (é a escada de novo, com outra
ordem); mover Membros para Ajustes (D-23 já tinha trazido para Jogadores; a lista é que sobrava).
**Onde:** `pendenciasCard`, `papelMarca`, `viewRanking`/`viewEscada` (`index.html`) ·
`membrosCard`/`membrosCardBase` removidos · `sync.py` (pedido aparece) · [Contas e permissões](../produto/contas-e-permissoes.md).

<a id="d-93"></a>
### D-93 · Juntar dois cadastros da mesma pessoa — reversível pela ficha
**02/09/2026.** Erro fácil de acontecer: o lançador não acha o jogador na presença e cadastra
outro; o repetido joga a noite e o histórico da pessoa se divide. Agora o admin junta os dois pela
ficha ("⇆ É a mesma pessoa que outro cadastro…" → escolhe o outro → diz **qual fica**). `mergeDo`
reescreve os fatos: `trocaId` troca o id do que some pelo do que fica em todas as partidas onde ele
aparece (escalação, trechos, goleiros, gols, eventos), nas sessões e no racha em andamento (listas de
ids sem repetir), move a conta se só o que some tinha, apaga o cadastro repetido e recalcula do zero.
**Reversível de verdade:** a entrada `merge` do registro de correções guarda os fatos do cadastro
que sumiu (`playerFacts`), os ids das partidas reescritas, a foto das sessões tocadas e se o
cadastro que ficou já estava no racha em andamento. "Separar de novo" (`unmerge`, na ficha de quem
ficou) recria o cadastro com o mesmo id, troca o id de volta nas partidas listadas, restaura as
sessões pela foto, devolve a conta e recalcula. **Guardas:** só dá para juntar quem **nunca esteve
na mesma partida** (aí são duas pessoas — e é essa condição que torna a volta exata: nas partidas
reescritas só havia o que sumiu) e quem não está ligado a **duas contas diferentes**.
**Por quê:** a alternativa "apaga o repetido e corrige a escalação partida por partida" é o que
ninguém faz. E como o histórico é a fonte da verdade (D-21), juntar é reescrever fatos — o que exige
o caminho de volta gravado junto.
**Descartado:** apelido (`mergedInto`) resolvido na leitura em vez de reescrever (todo lugar que lê
id teria que resolver — motor, estatística, sessões, live — e o histórico deixaria de ser
auto-suficiente); guardar a cópia inteira das partidas reescritas no log (a condição "nunca juntos"
já torna a troca de volta exata, e o log sobe para todo aparelho); juntar durante o racha sem tocar
o live (o cenário típico é descobrir o repetido no meio da noite); permitir para Editor (é reescrita
de fatos: revisão, e revisão é do admin — D-22).
**Onde:** `trocaId`, `temId`, `partidasCom`, `juntaveis`, `juncoesDe`, ações `mergeSheet`,
`mergePick`, `mergeDo`, `unmerge`, `mergeFiltra`, `LOG_TXT`/`logCard` em `index.html` ·
`smoke.py` ("juntar dois cadastros da mesma pessoa — e separar de novo") · [Contestação e correção](../produto/contestacao-e-correcao.md) e [Protótipo](../tecnico/prototipo.md) ·
RF-02.6b.

<a id="d-105"></a>
### D-105 · Apagar liga: só o dono, só sem outros membros, digitando o nome
**03/09/2026.** Apagar uma liga eram dois toques (botão + confirm), para qualquer membro (quem não
era dono "apenas saía", mas o botão e o texto eram os mesmos). Apagar leva o histórico e os níveis
de todo mundo. **Decidido:** o botão "Apagar liga" só aparece para o dono (`DONO[id]`, que vem no
delta como `owner`); só funciona quando não há nenhum outro membro (o app confere pela lista de
contas e o banco confere de novo na policy `leagues_delete`, via `has_other_members`, porque a RLS
de `league_members` só deixa cada um ver o próprio vínculo); e pede o nome da liga digitado. Quem
não é dono vê "Sair da liga", com confirmação própria.
**Descartado:** tirar o poder de apagar de vez (liga de teste ou criada errada precisa sumir);
soft delete com purga em 30 dias (é o desenho de [Banco de dados](../tecnico/banco-de-dados.md), fica para quando o esquema
relacional entrar).
**Onde:** `A.delLiga`, `A.leaveLiga`, `DONO` e o card Dados de `viewCfg` em `index.html` ·
`supabase/schema.sql` (`has_other_members`, `leagues_delete`) · `scripts/sync.py` ("o dono nao
apaga enquanto ha outro membro", "quem nao e dono so sai", "so com o nome certo") · [Contas e permissões §4](../produto/contas-e-permissoes.md) · [Deploy](../tecnico/deploy.md) · [Banco de dados](../tecnico/banco-de-dados.md).

<a id="d-128"></a>
### D-128 · Arquivar em vez de remover; ficha por blocos; ajustes e permissão só para o admin
**04/09/2026.** (1) **Remover jogador** apagava o cadastro (nome, conta, papel, hábito de gol), as
opiniões recebidas e as dadas (só a quantidade ia para o log), e o `rebuildAll` recalculava o nível
de todo mundo — nas partidas dele o time passava a ter um a menos na média. O histórico "continuava",
mas com um "—" no lugar do nome, e podia ser feito por moderador, num toque, sem volta. Virou
**Arquivar** (`p.arq` = data, reversível): fora do elenco (`ativos(liga)` em presença, Chegou,
escadas, Minhas opiniões, revisão, junção, vínculo de conta), tudo guardado, histórico e nome intactos;
as opiniões dadas deixam de valer enquanto arquivado (`opAtiva`, D-121) e voltam ao reativar. Card
"Arquivados" nos ajustes (admin/moderador). **Apagar** só para cadastro sem partida e sem presença.
(2) **Ficha por blocos**: olhar (cabeçalho, nível, números) → Cadastro (formulário, Salvar fecha o
bloco) → Admin → Arquivar. Antes o nome era campo de texto no topo, leitura no meio, campos de novo
embaixo e quatro botões depois do Salvar. (3) Quem não é admin **não vê o bloco de permissão** (o
papel está no cabeçalho); **"Sou eu"** só para quem não tem perfil nesta liga (`podeConta`).
(4) **Ajustes por papel**: só o admin vê os controles; os outros veem formato/alvo, como o nível
anda, aparência e sair da liga. (5) *Minhas opiniões* não avisa "sua opinião passa a valer quando
você for Lançador": se a opinião vale é conta da liga.
**Por quê:** medo real de perder dado valioso por um descuido — e um dado que muda o nível dos
outros. Tela que mostra controle que a pessoa não pode usar ensina a ignorar a tela.
**Descartado:** confirmar o remover com o nome digitado (continua destrutivo); esconder os
arquivados da estatística (jogaram; é fato).
**Onde:** `ativos`, `opAtiva`, `playerFacts` (`arq`), `A.arquivar`/`A.reativar`/`A.delPlayer`,
`pSheet`, `cardArquivados`, `viewCfgBody`, `opSheet` em `index.html` · `scripts/smoke.py` bloco
D-128 · [Contas e permissões §7](../produto/contas-e-permissoes.md) · [Banco](../tecnico/banco-de-dados.md).
**Ajuste no mesmo dia:** o bloco "Cadastro" saiu — o nome volta a se editar **no próprio nome**, no
cabeçalho, e ganhou embaixo uma **descrição** discreta (`p.bio`, até 120 caracteres: apelido, "amigo
do Matheus", como chegou), editável por quem lança e lida pelos outros. Papéis afinados: **nome,
descrição e hábito de gol, quem lança**; **qualquer outra alteração** (permissão, arquivar, reativar,
apagar, card "Arquivados") **só o admin** — moderador deixou de arquivar. O painel de nível ganhou
respiro embaixo: colado nos cartões de números, parecia sobreposto. As linhas de gol/conta/
permissão ficam depois dos números, com o Cancelar/Salvar logo abaixo, e arquivar/apagar dentro do
bloco Admin, no fim. Log: `bio` ("mudou a descrição").
**Ajuste no mesmo dia (2):** a folha "+ Novo jogador" tem o campo de descrição, opcional, logo
abaixo do nome — é na hora do cadastro que se sabe "amigo de quem".
**Ajuste no mesmo dia (3):** apagar de vez vale para quem **nunca jogou uma partida**, mesmo que tenha
sido marcado presente em algum racha — a presença sai das sessões junto com o cadastro.
**Ajuste no mesmo dia (4):** a descrição aparece também no cartão de *Minhas opiniões*, abaixo do
nome e mais discreta — é lá que mais importa saber de quem se está falando. Alinhamento: a foto
fica ao lado de nome e apelido; o "hoje" com o badge vai numa linha própria embaixo da foto.

<a id="d-130"></a>
### D-130 · Trocar o código de convite
**Quando:** 2026-09-07.
**O quê:** botão **Novo** ao lado do código em Ajustes (só o admin): `rotate_code(p_id)` gera outro
código no servidor (`gen_code`, único), o antigo deixa de valer na hora e quem já é membro não muda
nada. Pergunta antes; o código novo aparece no toast e no cartão.
**Por quê:** código vaza (print no grupo, pessoa que saiu). Sem isso a única saída era criar outra liga.
**Onde:** `A.newCode` (`index.html`), `rotate_code` + grant em `supabase/schema.sql` (**rodar o SQL de
novo**), rpc falsa e teste em `scripts/sync.py` · [Contas e permissões](../produto/contas-e-permissoes.md) ·
[Deploy §3](../tecnico/deploy.md).

<a id="d-132"></a>
### D-132 · Link de convite: a URL já pede a entrada
**Quando:** 2026-09-07.
**O quê:** o botão do código em Ajustes vira **Enviar link** (folha de compartilhar do celular) ou
**Copiar link**: `https://…/raxa/?c=CODIGO`. Ao abrir, o app guarda o código no aparelho
(`raxa_convite`), limpa a URL e: logado → chama `join_league` na hora; deslogado → a tela de entrar
mostra "Você recebeu um convite" (abre em *Criar conta* para quem nunca entrou neste aparelho) e o
pedido vai sozinho logo depois do login/cadastro (`usaConvite` no fim de `afterLogin`). Código
inexistente é descartado com aviso; falha de rede guarda o convite para a próxima abertura. O
código continua visível e "Entrar com um código" continua existindo, para quem recebeu só o código.
**Por quê:** "mandar o link mais o código" eram dois passos e dois erros possíveis (digitar errado,
colar no lugar errado). Um link é um toque.
**Descartado:** entrada automática sem pedido (o admin continua aprovando, D-26); código na URL
permanente (a URL é limpa para o recarregar não repetir o pedido).
**Onde:** `leConvite`, `guardaConvite`, `usaConvite`, `entrarComCodigo`, `linkConvite`, `A.copyCode`,
`renderAuth`, `boot`, `afterLogin` em `index.html` · teste em `scripts/sync.py` ·
[Contas e permissões](../produto/contas-e-permissoes.md) · [Deploy §3](../tecnico/deploy.md).

<a id="d-141"></a>
### D-141 · O papel de cada membro só aparece para moderador ou acima
**Quando:** 2026-09-14.
**O quê:** o badge Admin/Moderador/Lançador na linha da escada (`papelMarca`) e o papel no
cabeçalho da ficha do jogador só saem para quem é **moderador ou admin**. Os outros veem o
pontinho de "tem conta" e o @ da conta, como antes. Opiniões dadas, folha de conta e log já eram
só do admin e não mudam.
**Por quê:** quem tem qual permissão é assunto de quem administra a liga; para o jogador comum é
ruído — e rotula gente ("ele é lançador, ele é só jogador") sem o grupo ter pedido isso.
**Descartado:** esconder também o pontinho de conta (ele diz se o perfil já tem dono, o que
qualquer membro precisa saber para o "Sou eu").
**Onde:** `papelMarca(liga,p)` e `A.pSheet` em `index.html` ·
[Contas e permissões §5](../produto/contas-e-permissoes.md).

<a id="d-207"></a>
### D-207 · Vincular conta é um caminho só — e "Sou eu" também aplica a regra do primeiro admin
**Quando:** 2026-09-21.
**O quê:** `vinculaConta(l,p,user)` é o único lugar que liga uma conta a um perfil: tira a conta de
qualquer outro perfil (uma conta, um jogador), grava `owner` e aplica D-22 — se não há nenhum perfil
vinculado com papel admin, este vira admin; se quem se vincula é o **dono da liga**, vira admin sempre.
Chamado por "Sou eu" e "criar meu jogador" (D-166), pela ficha e por Pendências (vincular e criar
jogador para conta). O toast avisa quando o papel virou admin.
**Por quê:** a regra do primeiro admin vivia só na ficha. O cartão "Quem é você nesta liga?" (D-166)
gravava o `owner` e deixava o papel em Jogador. Numa liga real o criador se vinculou por ali: no
mesmo toque, "ninguém vinculou, todo mundo é admin" deixou de valer e a liga ficou sem nenhum admin —
o fundador virou jogador e ninguém conseguia administrar. Sem entrada `role` no log, porque nunca
houve mudança de papel: ele nasceu jogador.
**Descartado:** avisar "você vai virar admin" antes de confirmar (é o que a pessoa espera ao criar a
liga e se vincular); bloquear o vínculo de quem não é admin enquanto o dono não se vincula (travaria
a chamada, que foi o motivo de D-166).
**Onde:** `vinculaConta`, `A.euSouOk`, `A.euNovoOk`, `A.accLink`, `A.accCreate`, `A.pdSave` em
`index.html` · teste "o criador que se vincula por Sou eu vira admin" em `scripts/sync.py` e o passo
D-166 em `scripts/smoke.py` · [Contas e permissões §2](../produto/contas-e-permissoes.md) ·
[Confirmação de presença §5](../produto/confirmacao-de-presenca.md).

<a id="d-209"></a>
### D-209 · Convite pendente abre em "Criar conta" só na primeira vez; a aba que a pessoa escolhe vale
**Quando:** 2026-09-22.
**O quê:** `renderAuth` força a aba *Criar conta* para quem abre pelo link de convite sem conta
lembrada no aparelho (D-132) **apenas na primeira renderização** da tela (`authAberto`). Depois disso a
aba que a pessoa tocou (`authMode`) manda, inclusive quando a tela re-renderiza por erro de login.
**Por quê:** a regra rodava em toda renderização e sem erro. Tocar em *Entrar* chama `renderAuth()`
sem erro, que devolvia para *Criar conta*: quem já tinha conta e abriu o convite num aparelho novo (ou
no mesmo, com o navegador limpo) **não conseguia entrar** — vários usuários relataram que "o botão
Entrar não funciona".
**Descartado:** abrir sempre em *Entrar* (quem nunca teve conta continua sendo o caso mais comum do
link de convite); decidir pela existência do usuário no servidor (não dá para saber antes de digitar).
**Onde:** `authAberto`, `renderAuth` e `A.authMode` em `index.html` · passo "convidado sem conta abre
em criar, mas consegue ir para entrar" em `scripts/smoke.py`.

<a id="d-216"></a>
### D-216 · Lançador é o cargo padrão de cadastro novo
**Quando:** 2026-09-24.
**O quê:** todo jogador cadastrado daqui em diante nasce **Lançador** (presença, "+ Novo
jogador", "criar meu jogador", "+ Novo" na aprovação). Jogador — só olha, opinião não vale —
vira a exceção que o admin escolhe. Perfis que já existem ficam com o cargo que têm. Conta sem
perfil vinculado continua só olhando até dizer quem é.
**Por quê:** pedido direto ("deixe lançador como cargo padrão"). No racha quem estiver com o
celular lança; ter que promover cada um antes era atrito sem ganho.
**Descartado:** promover todos os Jogadores existentes (não dá para separar quem ficou Jogador por
padrão de quem o admin rebaixou de propósito, D-121); tratar conta sem perfil como Lançador
(lançaria sem ninguém saber quem é).
**Onde:** `mkPlayer` em `index.html` · [Contas §5](../produto/contas-e-permissoes.md).

<a id="d-217"></a>
### D-217 · Aprovar pedido já dizendo quem é e com que cargo
**Quando:** 2026-09-24.
**O quê:** a folha do pedido de entrada (Jogadores → Pendências) mostra **Quem é** — "Ele
escolhe", "+ Novo: @conta" e os perfis sem dono, com os de nome parecido com a conta primeiro — e
**Cargo** (Admin · Moderador · Lançador · Jogador, com Lançador marcado). O botão diz o resultado:
"Aprovar · Juliano Rocha". Um toque aprova, vincula e dá o cargo. "Ele escolhe" é o caminho de
antes: a pessoa se acha no *Quem é você nesta liga?* (D-166). A mesma folha serve para conta já
aprovada sem jogador (botão "Vincular · …"). O primeiro vínculo de uma liga sem admin continua
virando admin (D-22), a não ser que quem aprova siga admin de qualquer jeito (dono, ou com perfil
admin) — aí vale o cargo escolhido.
**Por quê:** "ao aceitar alguém, o admin poderia facilmente já definir se tem jogador vinculado e
qual o cargo". Antes eram três passos em três folhas: aprovar, voltar para vincular, abrir a ficha
para o cargo.
**Descartado:** guardar um cargo "pendente" para quem escolhe sozinho (precisaria de campo novo no
banco; o perfil que ele criar já nasce Lançador, D-216).
**Onde:** `accSheet`, `accVincula`, `accApprove`, `accLink` em `index.html` · `scripts/sync.py`
(passo "o admin vê o pedido e aprova") · `scripts/visual.py` (tela 29) ·
[Contas §3](../produto/contas-e-permissoes.md).

<a id="d-233"></a>
### D-233 · Ver a partida inteira é de todo membro; Revisar continua do admin
**14/12/2026.** Na aba Jogos, quem não é admin ganha **Ver partida** ao lado de ⚑ Contestar: a mesma
folha da revisão (placar, quem jogou de cada lado com minutos e gols, linha do tempo, trechos), só
leitura. Sai o **Efeito no nível** (Δ e "antes → depois" em Elo cru) e todo botão de correção; gol
da linha do tempo não é botão. O admin continua com **Revisar**, igual.
**Por quê:** a D-22 fechou *revisar* para o admin e a D-58 pôs a partida inteira dentro do Revisar —
juntas, esconderam de todo membro o detalhe da partida, que é fato e é o que se discute depois do
jogo. Um membro reclamou. Quem contesta precisa ver o que está contestando.
**Descartado:** abrir o Revisar para todos escondendo botões (a folha do admin muda sozinha de
sentido); mostrar o efeito no nível em patente (repete o que a ficha e o "subiu/caiu" já dizem).
**Onde:** `mrow`, `A.verPartida`, `A.revSec`, `revDetalhe` em `index.html` · smoke "ver partida" ·
[Contestação e correção](../produto/contestacao-e-correcao.md) · [Interface](../produto/interface.md).

<a id="d-234"></a>
### D-234 · Dar papel a perfil sem conta avisa que só vale depois de vincular
**14/12/2026.** O papel mora no perfil, mas quem vale é a conta vinculada a ele (`meuPapel`). Num
perfil que ninguém assumiu, escolher Admin/Moderador/Lançador grava e mostra no toque: "Ninguém
assumiu este perfil: o papel só vale depois de vincular a conta da pessoa".
**Por quê:** "pus fulano de admin e ele não consegue revisar" — o caminho mais fácil para isso é dar
o papel ao perfil sem dono, e o app não dizia nada. O aviso fica no gesto, não parado na tela.
**Descartado:** esconder a permissão em perfil sem conta (dar o papel antes de a pessoa entrar é
útil); texto fixo na ficha.
**Onde:** `A.pdSave` em `index.html` · smoke "dar Admin a um perfil sem conta" ·
[Contas e permissões](../produto/contas-e-permissoes.md).
