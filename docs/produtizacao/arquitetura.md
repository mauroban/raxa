# Arquitetura do produto — apps nativos finos, motor no servidor

> Parte da [produtização](README.md). **Proposta (2026-12-09); motor no servidor decidido pelo dono
> ([D-231](../decisoes/produto-e-negocio.md#d-231)).** Como o protótipo está montado hoje:
> [Protótipo](../tecnico/prototipo.md) e [Banco de dados](../tecnico/banco-de-dados.md).

## 1. O desenho em uma tela

```
 Android (Kotlin, Compose)      iOS (Swift, SwiftUI)      Web (painel da quadra, convite)
            │                          │                              │
            └──────────── API do Raxa (HTTPS + realtime) ─────────────┘
                                       │
        Motor (TypeScript — o mesmo código do protótipo): nível, chance, montagem,
        fila, chamada, Stats, financeiro derivado · permissões e o que cada papel vê
                                       │
                                   Supabase
        Postgres + RLS (fatos) · cache dos derivados · Auth (telefone, Apple, Google)
        Realtime · Storage (comprovantes, fotos) · Edge Functions (push, Google, agendas)
                                       │
                         APNs / FCM · Google Maps Platform
```

- **Apps nativos finos**: Compose no Android, SwiftUI no iOS. Desenham, gravam fatos e mostram o
  que a API devolve. **Nenhuma regra de nível, montagem ou fila vive no aparelho.**
- **O motor é uma API no servidor**, escrito uma vez, em TypeScript (§2).
- **Backend continua o Supabase** que já roda o protótipo.

## 2. O motor no servidor

O motor (nível por trecho, Elo, K por incerteza, calibração, cansaço, montagem equilibrada, fila,
goleiro, chamada, Stats) é hoje ~a metade de cima do `index.html`, em JavaScript, acima do marcador
`@@FIM-DO-MOTOR@@`, e roda no navegador de cada um (D-16, D-21). No produto ele **sai do aparelho e
vira a API**.

**Por quê:**

- **Uma implementação só, sem porte.** O motor atual é JavaScript sem dependência de tela (os
  testes já o rodam no Node, `scripts/test.py`). Ele vira um módulo TypeScript que roda no servidor
  quase como está. Não existe Kotlin e Swift tendo que dar o mesmo número — o problema que mais
  pesava na escolha anterior simplesmente some.
- **O número passa a ser secreto de verdade.** Hoje o navegador recebe todos os fatos e calcula o
  Elo de todo mundo: quem abrir o código vê o que o princípio 1 esconde. Com o motor no servidor, a
  API devolve **só o que o papel pode ver** — patente para quem a liga deixa ver, Elo cru só para
  o admin (D-52), nada de corte. É o RNF-05 cumprido no servidor.
- **Mudança de regra sem atualizar app.** Mexer em K, margem ou cansaço é publicar o servidor; não
  depende de loja nem de todo mundo atualizar.
- **Abre o que depende de várias ligas**: nível entre ligas para contratar goleiro
  ([ideias futuras §2](../produto/ideias-futuras.md)) só é possível com o motor vendo tudo.

**O custo, e por que ele é pequeno aqui:**

- **Precisa de rede para gravar** — mas isso **já é regra hoje**: sem sinal há 20 s o app é só
  leitura (D-104). O motor no servidor não tira nada que o racha tenha.
- **Latência na quadra**: montar times, a chance esperada na pré-partida e a fila depois do apito
  passam a ser uma chamada à API (centenas de milissegundos em 4G). Arrastar nomes na pré-partida
  chama a chance de novo, com espera curta entre arrastes; o nome se move na hora, o número atualiza
  logo depois.
- **Sem sinal**: o app mostra a última foto que recebeu (níveis, Stats, a lista, o racha em
  andamento), só leitura, com o aviso de sempre.

### Como roda

- **Fatos no Postgres**, como hoje (D-29): jogadores, partidas com trechos e eventos, rachas, live,
  log de correções, e os fatos novos (cobranças, pagamentos, caixa, quadras, horários).
- **Derivados num cache** no servidor (nível de cada um, Stats, chance, saldo): recalculados a cada
  fato novo da liga (o `rebuildAll` refaz uma liga de centenas de partidas em milissegundos) e
  **descartáveis** — apagar o cache e recalcular dá o mesmo resultado. Continua valendo que o
  derivado **não é fonte de verdade** (D-16, D-21); a mudança é só **onde** ele é calculado.
- **Onde roda o motor**: uma Edge Function do Supabase (Deno/TypeScript) ou um serviço Node à
  parte, se a liga grande ou o racha ao vivo pedirem processo sempre ligado. Medir antes de escolher.
- **Racha ao vivo**: os aparelhos gravam eventos (gol, troca, apito) e recebem pelo realtime o
  estado que o motor devolve (placar, trechos, próxima partida, fila). Dois celulares na mesma
  partida continuam somando eventos com a deduplicação de hoje (D-104), agora feita num lugar só.

### A régua: o protótipo como oráculo

- Até a migração terminar, o motor do protótipo e o do servidor são **o mesmo código**. Um script
  (`scripts/vetores.py`, a criar) grava a saída do motor sobre ligas reais exportadas e os cenários
  de `scripts/test.py` (Elo de cada um depois de cada partida, patente, divisão, calibração,
  chance, montagem para uma presença fixa, fila, Stats), e o servidor tem que reproduzir tudo.
- `test.py` e `converge.py` passam a rodar contra o módulo do servidor; o `converge.py` continua
  sendo a régua de K, margem e calibração (D-82).
- Cuidados na mudança: sorteio com semente (a montagem aleatória precisa ser reproduzível), datas e
  fusos (racha às 23h de quinta é de quinta, no fuso da liga).

## 3. Dados nos apps

- O app guarda a **última foto** da liga para abrir rápido e ler sem sinal; não guarda fatos para
  recalcular nada.
- **Regras de consistência que já valem continuam** (D-104): o mesmo lance conta uma vez; sem sinal
  há 20 s, o que grava vira só leitura e o app avisa. Vale também para "Paguei" e para confirmar
  pagamento — **dinheiro nunca grava "às cegas"**.
- **Dinheiro em centavos inteiros**, nunca ponto flutuante.
- **Permissão no servidor**, sempre: quem confirma pagamento, quem vê dívida alheia, quem mexe na
  agenda da quadra, quem vê Elo — tudo na API e no Postgres (RLS), não só escondido na tela (RNF-06).
- Os modelos novos entram no [Banco de dados](../tecnico/banco-de-dados.md) quando forem para a
  construção: `estabelecimento`, `quadra`, `horario`, `excecao`, `pedido_reserva`, `avaliacao`,
  `papel_estabelecimento`, `local_aproximado` (por conta), `cobranca`, `evento_pagamento`,
  `comprovante` (com o ID da transação), `lancamento_caixa`, `plano_liga`, `plano_quadra`,
  `dispositivo` (token de push), `pref_aviso`, e o cache dos derivados.

## 4. Push

- Tokens de APNs (iOS) e FCM (Android) por aparelho, ligados à conta.
- Quem decide **quando** mandar é o servidor (Edge Function agendada): lista abriu, lembretes,
  pedido de reserva, pagamento. Avisos de ação de outra pessoa ("mauro confirmou você") saem do
  gatilho no banco.
- Cada aviso leva um **link profundo** para a tela do próximo passo.

## 5. Mapas

- Chaves do Google restritas por pacote (Android) e bundle (iOS); a chave de **Routes** e a de
  **Geocoding** ficam **só no servidor** (Edge Function), que também guarda cache e limita chamadas.
- Detalhes em [quadras §8](quadras.md#8-mapas-e-google--o-que-se-usa).

## 6. Arquivos

- **Comprovantes** e **fotos de quadra** no Storage do Supabase, com regra por objeto: comprovante
  só para quem enviou e os admins daquela liga.
- Comprovante (opcional; lido só quando a liga liga "confirmar pelo comprovante") é **lido no aparelho** (ML Kit / Vision) antes de subir — a imagem não vai a serviço
  de terceiros —, comprimido e apagado 12 meses depois de confirmado. O **ID da transação** fica
  para sempre, com índice único por liga: é o que impede o mesmo comprovante de pagar duas vezes
  ([financeiro §4.2](financeiro.md#42-quem-confirma)). A checagem de ID repetido
  roda no servidor, não só no aparelho.

## 7. Privacidade (LGPD) e lojas

- **Dados pessoais novos**: telefone, localização aproximada, comprovantes (têm nome, banco e às
  vezes parte do CPF), histórico de pagamento. Cada um com finalidade escrita, retenção definida e
  acesso mínimo.
- **Localização**: consentimento explícito, opcional, aproximada (bairro/CEP), nunca mostrada a
  ninguém, apagável a qualquer momento.
- **Política de privacidade e termos de uso** publicados — as lojas exigem.
- **Apagar conta** pelo app ([contas §7](contas.md#7-apagar-a-conta)).
- **Menores**: racha tem adolescente. A classificação etária da loja, o login e qualquer pagamento
  dentro do app precisam considerar isso (a regra da Apple no Brasil para pagamento alternativo
  exige controle dos pais para menores de 18).
- Contas de desenvolvedor: Apple (anual) e Google Play (taxa única), em nome de quem vai publicar
  (pessoa ou empresa — com receita, empresa).

## 8. Custos a medir

Antes de cada fase, medir com uso real em vez de estimar:

- **Google Maps Platform**: sugestões e detalhes do Places por escolha de quadra; matriz de rotas
  por busca (núcleo × ~10 quadras); mapa carregado no app. Cachear o que os termos permitem.
- **Código de login por SMS/WhatsApp**: custo por envio; o login por Apple/Google não custa.
- **Supabase**: plano por banco, armazenamento (comprovantes, fotos) e conexões de realtime.
- **Motor no servidor**: tempo de recálculo por fato novo e por racha ao vivo; Edge Function ou
  serviço sempre ligado.
- **Lojas**: comissão sobre o plano vendido pela loja ([monetização §2](monetizacao.md#2-plano-da-liga)).

## 9. O que acontece com o protótipo

- Continua no ar enquanto as ligas migram. O motor dele é a origem do módulo do servidor; durante
  a transição os dois são o mesmo código e os vetores (§2) garantem isso.
- Os testes atuais (`test.py`, `smoke.py`, `sync.py`, `layout.py`) seguem valendo para ele.
- Depois da migração, a web fica com: a página do convite (manda para a loja), o painel da quadra,
  e talvez uma leitura da liga (Stats) para quem não instalou — consumindo a mesma API.

## 10. Interface

As regras de [interface](../produto/interface.md) e os princípios visuais (24: papel esverdeado,
tinta e coletes; navegação embaixo; alvos de 44–50; 360 de largura como tela mínima) valem para
os apps, em dp/pt. Fontes (Big Shoulders Display, Archivo) empacotadas nos apps. Sem emoji na
interface, exceto o ⚽ do gol. Componentes do sistema (folhas, seletores, compartilhar), com a
cara do Raxa por cima.
