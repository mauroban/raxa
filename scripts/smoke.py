# -*- coding: utf-8 -*-
"""
Smoke test de interface do Raxa: roda index.html inteiro em um DOM falso,
percorre todas as telas e fluxos, e falha se alguma tela quebrar.
Cobre tambem a leitura de dados gravados por versoes anteriores do app.

Uso:  python scripts/smoke.py
"""
import io, os, subprocess, sys
SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.tmp')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.path.isdir(SP) or os.makedirs(SP)
html = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
js = html.split('<script>')[1].split('</script>')[0]

stub = r"""
/* -------- DOM falso -------- */
class El{
  constructor(id){this.id=id;this._html='';this.textContent='';this.dataset={};this.style={};
    this.classList={_s:new Set(),add(){},remove(){},toggle(){},contains(){return false}};}
  set innerHTML(v){this._html=String(v);if(/undefined|NaN|\[object Object\]/.test(this._html))
    console.log('  ATENCAO: html suspeito em #'+this.id+' -> '+this._html.match(/.{0,80}(undefined|NaN|\[object Object\]).{0,40}/)[0]);}
  get innerHTML(){return this._html}
  querySelector(){return null} querySelectorAll(){return []} closest(){return null}
  focus(){} click(){} appendChild(){} addEventListener(){}
}
const els={};
['#app','#bar','#sheet','#scrim','#toast'].forEach(s=>els[s]=new El(s));
global.document={
  querySelector:s=>els[s]||null,
  querySelectorAll:()=>[],
  addEventListener:()=>{},
  createElement:()=>new El('tmp'),
};
global.window={};
global.navigator={};
const store={};
global.localStorage={getItem:k=>store[k]||null,setItem:(k,v)=>store[k]=v};
global.confirm=()=>true;
global.prompt=()=>'Mauro';
global.alert=()=>{};
"""

smoke = r"""
/* -------- smoke -------- */
let fails=0;
let saiuNoMeio=null;
function step(label,fn){
  try{fn();console.log('  ok: '+label)}
  catch(e){fails++;console.log('  QUEBROU em "'+label+'": '+e.message+'\n    '+String(e.stack).split('\n')[1])}
}
console.log('\n[smoke] telas e fluxo completo');
step('tela inicial (sem ligas)',()=>{S=defState();render()});
/* formato e modo sao fixos por liga (D-44): o roteiro muda o cfg direto,
   reproduzindo o que a acao antiga fazia */
const setFormat=v=>{const l=L();l.cfg.format=+v;if(l.live&&l.live.stage==='times')applyPlan(l,l.live);save();render()};
const setMatchMode=v=>{const l=L();l.cfg.matchMode=v;if(l.live)l.live.mode=v;
  if(v==='unica'){l.cfg.targetGoals=0;l.cfg.targetMin=50;l.cfg.winnerStays=false}
  else{l.cfg.targetGoals=2;l.cfg.targetMin=7;l.cfg.winnerStays=true}
  if(l.live&&l.live.stage==='times')applyPlan(l,l.live);save();render()};
step('toda acao tem classificacao de papel',()=>{
  /* acoes fora dos dois conjuntos rodam para qualquer membro; as LIVRES sao
     as que (a) so olham/preferencia, (b) tem checagem interna de papel
     (ngOk, voidMatch, escSalvar, pdSave, acc*...), ou (c) sao de conta.
     Acao nova cai aqui ate alguem classifica-la de proposito. */
  const LIVRES=new Set(['home','openLiga','tab','closeSheet','newLiga','novaSheet','novaOpt','pickPat','togGk','statsPapel',
    'contest','review','verPartida','revSec','editEsc','escPick','escGk','escDel','escSwap','escAdd','escAddDo','evPick','evSet','evDel',
    'novaTroca','ntSet','ntOk','escSalvar','escDescartar','golPick','novoGol','ngSet','ngOk','ngDel','quando','qdSet','qdOk','voidMatch',
    'clearDisputes','delMatch','pSheet','pdGk','pdRole','pdOwner','pdCancel','pdSave','rankRole',
    'mergeSheet','mergePick','mergeDo','unmerge','opSet','estSet','opDel','opSheet','opRole','opNav','opIr',
    'statsPer','statsTab','statsRacha','statsMes','statsAno','irEscada','rachaTime','sessTimes','sessPick','sessAdd','sessSet','rkSheet','rkInv','histMine','histRacha','statsWho','setStatsWho','duelo',
    'toggleDispute','setTheme','export','import','authMode','doLogin','doSignup','logout','demo','joinLiga','doJoin','ppPage',
    'cancelPend','delLiga','leaveLiga','copyCode','doImport','accSheet','accLink','accUnlink','accCreate','accApprove','accReject','accRemove',
    'vou','naoVou','confirmo','chamadaChip','chamadaTroca','chamadaTirar','chamadaShare','euSou','euSouOk','euNovo','euNovoOk','cfgNomes','resumoShare','pStats','trocaLado','resumoPassado']);
  const todas=Object.keys(A);
  const soltas=todas.filter(k=>!ACOES_LANCAR.has(k)&&!ACOES_ADMIN.has(k)&&!LIVRES.has(k));
  if(soltas.length)throw new Error('acao sem classificacao de papel (poe em ACOES_LANCAR/ADMIN ou em LIVRES aqui): '+soltas.join(', '));
  const fantasmas=[...ACOES_LANCAR,...ACOES_ADMIN].filter(k=>!(k in A));
  if(fantasmas.length)throw new Error('acao listada nos conjuntos que nao existe em A: '+fantasmas.join(', '));
});
step('criar liga de exemplo',()=>A.demo());
step('iniciar racha',()=>A.startRacha());
step('marcar todos presentes',()=>{L().players.forEach(p=>A.pres({dataset:{id:p.id}}));render()});
step('quem veio de goleiro sai do cadastro e vira escolha do dia',()=>{
  const lv=L().live;
  if(lv.gkToday.length!==3)throw new Error('esperava 3 goleiros marcados, veio '+lv.gkToday.length);
  const alguem=L().players.find(p=>!p.gk).id;
  A.presGk({dataset:{id:alguem}});
  if(lv.gkToday.indexOf(alguem)<0)throw new Error('nao marcou goleiro do dia');
  A.presGk({dataset:{id:alguem}});
  if(lv.gkToday.indexOf(alguem)>=0)throw new Error('nao desmarcou');
});
step('chip de presenca mostra o nivel do papel de hoje: gol com luva acesa, linha apagada (D-81)',()=>{
  const l=L(),lv=l.live,p=l.players.find(x=>!x.gk&&temPatente(l,x,'L'));
  if(!p)throw new Error('precisa de alguem de linha com nivel');
  p.G.def=true;p.G.rank=TOP;p.G.elo=stepMid(TOP);        /* Diamante 3 no gol, so para o teste */
  const lRank=rankLabel(l,p.L.rank),gRank=rankLabel(l,TOP);
  const chip=()=>{const h=viewPresenca(l,lv);const i=h.indexOf('data-id="'+p.id+'"');return h.slice(i,i+600)};
  if(chip().indexOf(gRank)>=0||chip().indexOf(lRank)<0)throw new Error('luva apagada: esperava '+lRank);
  A.presGk({dataset:{id:p.id}});
  if(chip().indexOf(gRank)<0||chip().indexOf(lRank)>=0)throw new Error('luva acesa: esperava '+gRank+', veio '+chip());
  A.presGk({dataset:{id:p.id}});
  if(chip().indexOf(lRank)<0)throw new Error('desmarcou e nao voltou para '+lRank);
  /* ainda nao marcado: vale o costume — quem costuma ir ao gol mostra o do gol */
  A.pres({dataset:{id:p.id}});
  if(lv.presentIds.indexOf(p.id)>=0)throw new Error('esperava tirar da presenca');
  if(chip().indexOf(lRank)<0)throw new Error('fora da presenca, sem costume de gol: esperava '+lRank);
  p.gk=true;
  if(chip().indexOf(gRank)<0)throw new Error('fora da presenca, costuma ir ao gol: esperava '+gRank);
  p.G.def=false;p.G.elo=l.cfg.startElo;p.G.rank=stepOf(p.G.elo);p.G.games=0;
  if(chip().indexOf(lRank)<0)throw new Error('costuma ir ao gol mas sem nivel no gol: esperava cair para '+lRank);
  p.gk=false;A.pres({dataset:{id:p.id}});
  if(lv.presentIds.indexOf(p.id)<0)throw new Error('esperava devolver a presenca');
});
step('montar times',()=>A.toTimes());
step('lista real: 19 presentes no 5v5 viram 4 times de 4 de linha e 3 goleiros no rodizio (a conta nao fecha, D-140); ao comecar, dois lados + fila de 8',()=>{
  const lv=L().live;
  if(L().players.length!==19)throw new Error('esperava 19 jogadores no exemplo');
  if(lv.gkPool.length!==3)throw new Error('3 goleiros para 4 grupos: rodizio com os 3, veio '+lv.gkPool.length);
  if(lv.teams.length!==4)throw new Error('a montagem mostra os times inteiros: esperava 4, veio '+lv.teams.length);
  if(!lv.teams.every(t=>t.ids.length===4&&!t.ids.some(id=>ehGkHoje(lv,id))))throw new Error('grupos de 4 de linha, sem goleiro: '+lv.teams.map(t=>t.ids.length).join('/'));
  if(filaDe(lv).length)throw new Error('com 4 times cheios ninguem fica de fora na montagem');
  if(!/um em cada gol/.test(viewTimes(L(),lv)))throw new Error('o card devia dizer "um em cada gol"');
  const salvo=JSON.stringify(lv.teams);
  A.startJogo();
  if(lv.teams.length!==2)throw new Error('ao comecar o racha ficam os dois lados, veio '+lv.teams.length);
  const f=filaDe(lv);if(f.length!==8||f.some(id=>ehGkHoje(lv,id)))throw new Error('fila devia ter 8 de linha (goleiros no rodizio): '+f.length);
  if(!lv.montagem||lv.montagem.length!==4)throw new Error('a montagem inteira fica guardada para a sessao');
  lv.stage='times';lv.teams=JSON.parse(salvo);lv.montagem=null;   // volta para a montagem, para os passos seguintes
});
step('nova liga escolhe formato e modo na criacao',()=>{
  A.newLiga();A.novaOpt({dataset:{k:'format',v:'7'}});A.novaOpt({dataset:{k:'modo',v:'unica'}});NOVA.nome='Sete';
  const antes=S.ligas.length;A.saveLiga();
  if(S.ligas.length!==antes+1)throw new Error('liga nao foi criada');
  const l=L();if(l.cfg.format!==7||l.cfg.matchMode!=='unica'||l.cfg.targetGoals!==0)throw new Error('cfg da liga nova nao respeitou a folha: '+JSON.stringify(l.cfg));
  S.ligas.pop();S.active=S.ligas[S.ligas.length-1].id;render();
});
step('trocar formato para 7v7',()=>setFormat(7));
step('forcar 3 times: com 16 na linha no 7v7 so cabem 2 cheios',()=>{
  A.nteams({dataset:{v:'3'}});
  const lv=L().live;
  if(lv.teams.length!==2)throw new Error('esperava 2 times cheios, veio '+lv.teams.length);
  if(!lv.teams.every(t=>t.ids.length===lv.per))
    throw new Error('nem forcando pode sair time incompleto: '+lv.teams.map(t=>t.ids.length).join('/'));
});
step('equilibrar de novo',()=>A.balance());
step('sortear aleatorio',()=>A.shuffle());
step('equilibrar',()=>A.balance());
step('comecar racha: cai na tela de proxima partida, sem relogio',()=>{
  A.startJogo();
  const lv=L().live;
  if(lv.stage!=='jogo'||lv.cur)throw new Error('esperava stage jogo sem partida em andamento');
  if(!/Próxima partida/.test(els['#app'].innerHTML))throw new Error('tela de proxima partida nao apareceu');
  if(!/Começar partida/.test(els['#bar'].innerHTML))throw new Error('barra deveria oferecer Começar partida');
});
step('comecar partida',()=>A.startMatch());
step('os dois lados entram com o mesmo numero (4 de linha + goleiro)',()=>{
  const c=L().live.cur;
  if(c.lineups[0].length!==c.lineups[1].length)throw new Error('lados desiguais: '+c.lineups[0].length+' x '+c.lineups[1].length);
  if(!c.gks[0]||!c.gks[1])throw new Error('faltou goleiro em um dos lados');
  const lv=L().live,alvo=lv.per+(lv.gkPool.length?1:0);
  if(c.lineups[0].length!==alvo)throw new Error('esperava '+alvo+' em quadra, veio '+c.lineups[0].length);
});
step('gol do time A',()=>A.goal({dataset:{s:'0'}}));
step('marcar autor do gol',()=>A.scorer({dataset:{id:L().live.cur.lineups[0][0]}}));
step('gol do time B',()=>A.goal({dataset:{s:'1'}}));
step('remover gol do time B',()=>A.ungoal({dataset:{s:'1'}}));
step('alguem do time vai para o gol pelo toque: quem estava no gol volta para a linha, ninguem sai',()=>{
  const lv=L().live,c=lv.cur,g=c.gks[0],y=c.lineups[0].find(id=>id!==g),antes=c.lineups[0].length;
  A.subPick({dataset:{s:'0',id:y}});
  if(!/— toque em quem entra/.test(els['#app'].innerHTML))throw new Error('a dica do nome marcado nao apareceu');
  if(!new RegExp('data-id="'+g+'"[^>]*data-alvo="1"').test(els['#app'].innerHTML))throw new Error('o slot do goleiro nao ficou marcado como par');
  A.subPick({dataset:{s:'0',id:g}});
  if(c.gks[0]!==y)throw new Error('nao foi para o gol: '+c.gks);
  if(c.lineups[0].length!==antes||!c.lineups[0].includes(g)||!c.lineups[0].includes(y))throw new Error('o time mudou de tamanho: '+c.lineups[0].length+' (era '+antes+')');
  if(lv.sel)throw new Error('a marca deveria sumir');
  if(/＋ vaga/.test(els['#app'].innerHTML))throw new Error('nao pode sobrar vaga: o goleiro antigo esta na linha');
  const ev=c.events[c.events.length-1];
  if(ev.type!=='gk'||ev.id!==y||(ev.mv||[]).length)throw new Error('evento gk errado: '+JSON.stringify(ev));
  A.undo();
  if(c.gks[0]!==g||c.lineups[0].length!==antes)throw new Error('undo nao devolveu o goleiro');
});
step('trocar o goleiro pelo do outro lado (toque no 🧤 e no outro 🧤): os dois trocam de lugar',()=>{
  const c=L().live.cur,a=c.gks[0],b=c.gks[1];
  A.subPick({dataset:{s:'0',id:a}});
  if(!/sai do gol — toque em quem vai para o gol/.test(els['#app'].innerHTML))throw new Error('a dica do goleiro marcado nao apareceu');
  A.subPick({dataset:{s:'1',id:b}});
  if(c.gks[0]!==b||c.gks[1]!==a)throw new Error('goleiros nao trocaram: '+c.gks);
  if(!c.lineups[0].includes(b)||c.lineups[1].includes(b))throw new Error('goleiro novo nao mudou de escalacao');
  if(!c.lineups[1].includes(a)||c.lineups[0].includes(a))throw new Error('goleiro antigo nao foi para o outro lado');
  A.goal({dataset:{s:'0'}});
  A.scorer({dataset:{id:b}});                     // agora ele e do time: da para marcar o gol dele
  const g=[...c.events].reverse().find(e=>e.type==='goal');
  if(g.pid!==b)throw new Error('gol do goleiro trocado nao foi atribuido');
  A.delGoal({dataset:{t:String(g.t)}});
  A.undo();                                       // desfaz a troca: cada um volta ao seu lado
  if(c.gks[0]!==a||c.gks[1]!==b)throw new Error('undo nao devolveu os goleiros: '+c.gks);
  if(!c.lineups[0].includes(a)||!c.lineups[1].includes(b)||c.lineups[0].includes(b)||c.lineups[1].includes(a))
    throw new Error('undo nao devolveu as escalacoes');
});
step('ao vivo: o gol aparece no nome de quem marcou e o ↩ escreve o lance (D-236)',()=>{
  const c=L().live.cur,eventos=c.events.length;
  const quem=c.lineups[0].find(id=>id!==c.gks[0]);
  A.goal({dataset:{s:'0'}});A.scorer({dataset:{id:quem}});closeSheet();render();
  const h=els['#app'].innerHTML,nome=nameOf(L(),quem).split(' ')[0];
  if(!new RegExp('data-id="'+quem+'"[\\s\\S]{0,400}?class="pg"').test(h))throw new Error('o ⚽ nao apareceu no nome de quem marcou');
  if(!new RegExp('data-a="undo"[^>]*>[\\s\\S]{0,300}?Gol '+nome).test(els['#bar'].innerHTML))throw new Error('o ↩ devia dizer "Gol '+nome+'"');
  A.undo();
  if(c.events.length!==eventos)throw new Error('undo nao tirou o gol');
  if(!/Desfeito: Gol /.test(els['#toast'].textContent||els['#toast'].innerHTML))throw new Error('o toast devia dizer o que voltou');
  if(eventos===0&&/data-a="undo"/.test(els['#bar'].innerHTML))throw new Error('sem lance na partida o ↩ nao aparece');
});
step('goleiro foi embora: gol vazio, alguem do time improvisa e a vaga da linha fica marcada; quem esta fora entra nela',()=>{
  const lv=L().live,c=lv.cur,g=c.gks[1],cheio=c.lineups[1].length;
  onDrop(g,{dataset:{dropZone:'leave'}});          // o goleiro do lado B foi embora
  if(c.gks[1]!==null||c.lineups[1].includes(g))throw new Error('o goleiro deveria ter saido');
  render();
  if(!/data-slot="gk"[^>]*data-drop-slot="gk:1"/.test(els['#app'].innerHTML))throw new Error('o slot 🧤 vazio nao e um alvo');
  A.subPick({dataset:{s:'1',slot:'gk'}});
  if(lv.sel!=='gk:1')throw new Error('o gol vazio nao ficou marcado: '+lv.sel);
  if(!/Gol vazio — toque em quem vai para o gol/.test(els['#app'].innerHTML))throw new Error('a dica do gol vazio nao apareceu');
  const y=c.lineups[1][0];
  if(!new RegExp('data-id="'+y+'"[^>]*data-alvo="1"').test(els['#app'].innerHTML))throw new Error('o jogador de linha do mesmo lado nao e par do gol vazio');
  A.subPick({dataset:{s:'1',id:y}});
  if(c.gks[1]!==y)throw new Error('nao improvisou no gol');
  if(lv.sel!=='vaga:1')throw new Error('a vaga da linha deveria ficar marcada, veio '+lv.sel);
  if(!/＋ vaga/.test(els['#app'].innerHTML)||!/Vaga na linha — toque em quem entra/.test(els['#app'].innerHTML))throw new Error('a vaga nao apareceu na escalacao');
  /* o goleiro que saiu volta como goleiro do rodizio descansando: aparece no grupo Rodizio, tocavel */
  lv.presentIds.push(g);lv.gkToday.push(g);lv.fila=filaDe(lv).filter(x=>x!==g).concat([g]);lv.leftIds=(lv.leftIds||[]).filter(x=>x!==g);render();
  if(!new RegExp('data-a="subPick" data-id="'+g+'"[\\s\\S]{0,300}?🧤').test(els['#app'].innerHTML))throw new Error('o goleiro que espera devia aparecer na fila com o 🧤');
  if(!new RegExp('data-a="subPick" data-id="'+g+'"[^>]*data-alvo="1"').test(els['#app'].innerHTML))throw new Error('o goleiro da fila nao e par da vaga');
  A.subPick({dataset:{id:g}});                     // entra na vaga, de linha
  if(c.lineups[1].length!==cheio||!c.lineups[1].includes(g)||c.gks[1]!==y)throw new Error('nao entrou na vaga: '+c.lineups[1].length+' de '+cheio);
  const ev=c.events[c.events.length-1];
  if(ev.type!=='sub'||ev.out!==null||ev.in!==g)throw new Error('evento de entrada na vaga errado: '+JSON.stringify(ev));
  const st=splitStints(c,Date.now()+60000,L().cfg);
  if(!st[st.length-1].lineups[1].includes(g)||st[st.length-1].gks[1]!==y)throw new Error('o trecho seguinte nao conta com quem entrou na vaga');
  A.undo();
  if(c.lineups[1].includes(g)||c.lineups[1].length!==cheio-1)throw new Error('undo da entrada na vaga nao tirou o nome');
  /* de fora direto para o gol: quem esta no gol sai de quadra, quem entra e o goleiro */
  A.subPick({dataset:{id:g}});A.subPick({dataset:{s:'1',id:y}});
  if(c.gks[1]!==g||!c.lineups[1].includes(g)||c.lineups[1].includes(y))throw new Error('de fora para o gol nao trocou: '+c.gks+' / '+c.lineups[1]);
  if(!/Entrou .* no gol/.test(els['#toast'].innerHTML||''))console.log('  (toast do gol nao conferido)');
  /* quem saiu do gol volta pela vaga da linha: o time fecha de novo */
  A.subPick({dataset:{id:y}});A.subPick({dataset:{s:'1',slot:'vaga'}});
  if(c.lineups[1].length!==cheio||!c.lineups[1].includes(y)||c.gks[1]!==g)throw new Error('a vaga nao fechou o time: '+c.lineups[1].length+' de '+cheio);
  const todos=[...c.lineups[0],...c.lineups[1]];
  if(new Set(todos).size!==todos.length)throw new Error('alguem duplicado em quadra');
});
step('goleiro para a vaga da linha deixa o gol vazio',()=>{
  const lv=L().live,c=lv.cur,g=c.gks[1],y=c.lineups[1].find(id=>id!==g);
  const n=c.lineups[1].length;                     // saida simulada de y (como "foi embora"): abre uma vaga na linha
  c.lineups[1]=c.lineups[1].filter(id=>id!==y);c.events.push({t:Date.now(),type:'sub',side:1,out:y,in:null,gks:[...c.gks]});render();
  A.subPick({dataset:{s:'1',id:g}});
  if(!new RegExp('data-slot="vaga" data-drop-slot="vaga:1"[^>]*data-alvo="1"').test(els['#app'].innerHTML))throw new Error('a vaga nao e par do goleiro');
  A.subPick({dataset:{s:'1',slot:'vaga'}});
  if(c.gks[1]!==null||!c.lineups[1].includes(g))throw new Error('o goleiro nao foi para a linha: '+c.gks);
  A.undo();
  if(c.gks[1]!==g)throw new Error('undo nao devolveu o goleiro ao gol');
  A.undo();                                        // desfaz a saida simulada
  if(c.lineups[1].length!==n||!c.lineups[1].includes(y))throw new Error('undo nao devolveu quem saiu');
});
step('arrastar de linha sobre o 🧤 do mesmo lado troca de papel; sobre o outro lado nao faz nada',()=>{
  const lv=L().live,c=lv.cur,g=c.gks[0],y=c.lineups[0].find(id=>id!==g),antes=JSON.stringify(c.lineups);
  onDrop(y,{dataset:{dropPlayer:c.gks[1]}});
  if(c.gks[0]!==g||JSON.stringify(c.lineups)!==antes)throw new Error('arrastar sobre o goleiro do outro lado nao podia mudar nada');
  onDrop(y,{dataset:{dropPlayer:g}});
  if(c.gks[0]!==y||JSON.stringify(c.lineups)!==antes)throw new Error('arrastar sobre o 🧤 do mesmo lado deveria trocar de papel');
  A.undo();
});
step('troca gravada pela versao antiga (sem mover escalacao) e curada ao recarregar',()=>{
  const c=L().live.cur,a=c.gks[0],b=c.gks[1];
  c.gks=[b,a];c.events.push({t:Date.now(),type:'gk',side:0,id:b,gks:[b,a]});   // como a versao antiga gravava
  normalize(S);
  const c2=L().live.cur;
  if(!c2.lineups[0].includes(b)||!c2.lineups[1].includes(a)||c2.lineups[0].includes(a)||c2.lineups[1].includes(b))
    throw new Error('normalize nao curou a escalacao');
  A.undo();                                       // desfazer o evento antigo tambem volta os lados
  const c3=L().live.cur;
  if(c3.gks[0]!==a||c3.gks[1]!==b||!c3.lineups[0].includes(a)||!c3.lineups[1].includes(b))
    throw new Error('undo do evento antigo nao devolveu os lados');
});
step('toque em quem esta em quadra marca o nome; o segundo toque desmarca',()=>{
  const id=L().live.cur.lineups[0][0];
  A.subPick({dataset:{s:'0',id}});
  if(L().live.sel!==id)throw new Error('o nome nao ficou marcado');
  if(!/Sai .* — toque em quem entra/.test(els['#app'].innerHTML))throw new Error('a dica nao diz o proximo passo');
  if(!/data-alvo="1"/.test(els['#app'].innerHTML))throw new Error('quem esta fora nao ficou marcado como par');
  A.subPick({dataset:{s:'0',id}});
  if(L().live.sel)throw new Error('tocar de novo deveria desmarcar');
  if(/Toque ou arraste num nome para substituir/.test(els['#app'].innerHTML))throw new Error('sem nome marcado a tela nao explica nada');
});
step('toque em quem esta fora marca o nome',()=>{
  const b=benchList(L(),L().live);if(!b.length)return;
  A.subPick({dataset:{id:b[0].id}});
  if(L().live.sel!==b[0].id)throw new Error('o nome de fora nao ficou marcado');
  if(!/entra — toque em quem sai/.test(els['#app'].innerHTML))throw new Error('a dica nao diz quem sai');
  A.subPick({dataset:{id:b[0].id}});
});

step('gol abre a folha GOL! com os nomes do lado, gol contra, sem autor e "nao foi gol" (D-138)',()=>{
  const l=L(),lv=l.live,c=lv&&lv.cur;if(!c)return;
  l.cfg.askScorer=true;
  const antes=c.score[0];
  A.goal({dataset:{s:'0'}});
  const g=c.events.filter(e=>e.type==='goal').pop();
  let h=els['#sheet'].innerHTML;          // o DOM falso nao guarda classes: a folha se confere pelo conteudo
  if(!/GOL!/.test(h)||!/golhdr/.test(h))throw new Error('a folha devia gritar GOL! com a cor do time');
  const ate=c.events.slice(0,c.events.indexOf(g)+1),pl0=[0,1].map(sd=>ate.filter(e=>e.type==='goal'&&e.side===sd).length);
  if(h.indexOf(`[${pl0[0]}] - ${pl0[1]}`)<0)throw new Error('o placar no momento do gol, com o gol que subiu entre colchetes: esperava ['+pl0[0]+'] - '+pl0[1]);
  const re=id=>new RegExp('data-a="setGoalScorer" data-t="'+g.t+'" data-id="'+id+'"');
  if(!c.lineups[0].every(id=>re(id).test(h)))throw new Error('todo nome do lado que marcou devia estar na folha');
  if(c.lineups[1].some(id=>re(id).test(h)))throw new Error('o outro lado nao entra no gol normal');
  if(!/data-a="delGoal"/.test(h))throw new Error('faltou o "Nao foi gol"');
  if(/gol! toque em quem fez|golpacts/.test(els['#app'].innerHTML))throw new Error('a coluna nao vira mais a escolha');
  if(!/＋ gol/.test(els['#app'].innerHTML))throw new Error('o placar diz "＋ gol"');
  A.scorerSide({dataset:{for:'goalScorer',t:String(g.t),own:'1'}});h=els['#sheet'].innerHTML;
  if(!c.lineups[1].every(id=>re(id).test(h))||!/Gol contra/.test(h))throw new Error('gol contra: a escolha passa para o outro lado');
  A.scorerSide({dataset:{for:'goalScorer',t:String(g.t),own:'0'}});
  A.setGoalScorer({dataset:{t:String(g.t),id:c.lineups[0][2],own:'0'}});
  if(g.pid!==c.lineups[0][2]||g.own)throw new Error('o toque no nome devia gravar o autor');
  /* corrigir pelo card Gols abre a mesma folha; "nao foi gol" tira o gol */
  A.goal({dataset:{s:'1'}});closeSheet();                                    // mais um gol depois: o antigo continua mostrando o placar de entao
  els['#sheet'].innerHTML='';A.goalScorer({dataset:{t:String(g.t)}});
  if(!/GOL!/.test(els['#sheet'].innerHTML))throw new Error('corrigir pelo card Gols devia abrir a folha do gol');
  if(els['#sheet'].innerHTML.indexOf(`[${pl0[0]}] - ${pl0[1]}`)<0)throw new Error('retroativo: o placar e o do momento do gol');
  A.ungoal({dataset:{s:'1'}});
  A.delGoal({dataset:{t:String(g.t)}});
  if(c.score[0]!==antes||c.events.some(e=>e.t===g.t))throw new Error('"nao foi gol" devia tirar o gol');
  closeSheet();
});
step('corrigir autor do gol pela lista',()=>{
  const c=L().live.cur,g=c.events.find(e=>e.type==='goal');
  A.goalScorer({dataset:{t:String(g.t)}});
  A.setGoalScorer({dataset:{t:String(g.t),id:c.lineups[g.side][1]}});
  if(c.events.find(e=>e.t===g.t).pid!==c.lineups[g.side][1])throw new Error('autor nao mudou');
});
step('remover um gol pela lista',()=>{
  const c=L().live.cur,antes=c.score[0]+c.score[1];
  const g=c.events.find(e=>e.type==='goal');
  A.delGoal({dataset:{t:String(g.t)}});
  if(c.score[0]+c.score[1]!==antes-1)throw new Error('placar nao caiu');
});
step('arrastar reserva sobre titular substitui',()=>{
  const lv=L().live,c=lv.cur,fora=benchList(L(),lv);
  if(!fora.length)return;
  const antes=c.lineups[0][0];
  onDrop(fora[0].id,{dataset:{dropPlayer:antes}});
  if(!c.lineups[0].includes(fora[0].id))throw new Error('arraste nao substituiu');
});
step('arrastar alguem que ja esta em quadra nao faz nada',()=>{
  const c=L().live.cur,antes=JSON.stringify(c.lineups);
  onDrop(c.lineups[0][0],{dataset:{dropPlayer:c.lineups[1][0]}});
  if(JSON.stringify(c.lineups)!==antes)throw new Error('mexeu onde nao devia');
});
step('encerrar pelo placar (1 toque)',()=>{
  const c=L().live.cur;
  if(c.score[0]===c.score[1])A.goal({dataset:{s:'0'}});
  const gols=c.score[0]+c.score[1];
  A.endMatch();
  if(L().live.cur)throw new Error('a partida nao encerrou');
  const m=L().matches[L().matches.length-1];
  if(m.goals.length!==gols)throw new Error('gol sem autor sumiu do registro: '+m.goals.length+' de '+gols);
  if(m.goals.some(g=>g.pid===undefined))throw new Error('gol sem autor precisa ter pid nulo, nao undefined');
});
step('o fim foi sem querer: voltar a partida devolve relogio, gols e times',()=>{
  const l=L(),lv=l.live;
  const n=l.matches.length,mid=lv.matchIds[lv.matchIds.length-1];
  if(!lv.lastEnd||lv.lastEnd.mid!==mid)throw new Error('o fim nao deixou instantaneo');
  if(!/Voltar a partida/.test(els['#app'].innerHTML))throw new Error('botao de voltar nao apareceu');
  const golsAntes=lv.lastEnd.cur.events.filter(e=>e.type==='goal').length;
  const timesAntes=JSON.stringify(lv.lastEnd.teams);
  A.voltarPartida();
  if(!lv.cur)throw new Error('a partida nao voltou ao relogio');
  if(l.matches.length!==n-1)throw new Error('o registro nao foi apagado');
  if(lv.matchIds.includes(mid))throw new Error('a partida ainda esta na lista de hoje');
  if(lv.cur.events.filter(e=>e.type==='goal').length!==golsAntes)throw new Error('gols se perderam na volta');
  if(JSON.stringify(lv.teams.map(t=>t.ids))!==timesAntes)throw new Error('times nao voltaram como estavam');
  const evs=lv.cur.events;
  if(evs[evs.length-2].type!=='pause'||evs[evs.length-1].type!=='resume')throw new Error('o intervalo do fim devia entrar como pausa');
  if(lv.cur.paused)throw new Error('devia voltar rodando');
  A.endMatch();                        // registra de novo para o fluxo seguir
  if(lv.cur)throw new Error('nao encerrou de novo');
  if(l.matches.length!==n)throw new Error('o novo fim nao registrou');
});
step('nada de modal de patente entre partidas',()=>{
  if(typeof showResult!=='undefined')throw new Error('o modal de fim de partida deveria ter sumido');
  if(L().live.cur)throw new Error('devia estar entre partidas');
});
step('tela de proxima partida, com escalacao editavel antes do apito',()=>{
  const lv=L().live,html=viewProxima(L(),lv);
  if(html.indexOf('Próxima partida')<0)throw new Error('nao renderizou a tela de proxima partida');
  if(!/class="pc">\(\d+%\)/.test(html))throw new Error('faltou a chance esperada de cada lado, junto do nome do time');
  const pair=lv.nextPair||suggestPair(L(),lv);
  if(pair[0]===pair[1])return;
  const a=lv.teams[pair[0]].ids[0],b=lv.teams[pair[1]].ids[0];
  A.sel({dataset:{id:a},classList:{toggle(){}}});
  A.sel({dataset:{id:b},classList:{toggle(){}}});
  if(lv.teams[pair[0]].ids.indexOf(b)<0||lv.teams[pair[1]].ids.indexOf(a)<0)
    throw new Error('trocar jogador antes do apito nao funcionou');
});
step('0-0 encerra em 1 toque, como empate',()=>{
  A.startMatch();
  const n=L().matches.length;
  A.endMatch();
  if(L().live.cur)throw new Error('nao encerrou');
  const m=L().matches[L().matches.length-1];
  if(L().matches.length!==n+1||m.result!=='draw')throw new Error('0-0 devia virar empate');
});
step('empate com 3+ times tira os dois de quadra',()=>{
  const lv=L().live;
  if(lv.teams.length>2&&lv.queue.length<2)throw new Error('os dois deviam ter ido para a fila');
});
step('pausar e retomar a partida',()=>{
  A.startMatch();
  const c=L().live.cur;
  A.pauseMatch();
  if(!c.paused)throw new Error('nao pausou');
  A.pauseMatch();
  if(c.paused)throw new Error('nao retomou');
});
step('cancelar a partida descarta tudo',()=>{
  const n=L().matches.length,lv=L().live,c=lv.cur;
  const poolAntes=JSON.stringify(c.pre?c.pre.gkPool:lv.gkPool),par=[c.a,c.b];
  A.goal({dataset:{s:'0'}});
  A.cancelMatch();
  if(lv.cur)throw new Error('nao cancelou');
  if(L().matches.length!==n)throw new Error('cancelada nao pode entrar no historico');
  if(JSON.stringify(lv.gkPool)!==poolAntes)throw new Error('cancelar devia devolver o rodizio de goleiros a antes da largada');
  if(JSON.stringify(lv.nextPair)!==JSON.stringify(par))throw new Error('cancelar devia sugerir o mesmo confronto de novo');
});
step('toques que nao tem volta perguntam antes — e o "nao" segura tudo',()=>{
  const l=L(),lv=l.live,n=l.matches.length,ult=lv.matchIds[lv.matchIds.length-1];
  const confirm0=global.confirm;global.confirm=()=>false;
  try{
    A.endRacha();
    if(!l.live)throw new Error('encerrar racha sem confirmar fechou a noite');
    A.delMatch({dataset:{id:ult}});
    if(l.matches.length!==n)throw new Error('desfazer a ultima sem confirmar apagou a partida');
    A.startMatch();
    if(!lv.cur)throw new Error('nao comecou');
    A.undo();                                        // partida sem eventos: o ↶ cai na anterior — e pergunta
    if(l.matches.length!==n)throw new Error('o ↶ por reflexo apagou a partida anterior sem perguntar');
    if(!lv.cur)throw new Error('o ↶ nao devia mexer na partida corrente');
    A.cancelMatch();
    if(!lv.cur)throw new Error('cancelar partida sem confirmar descartou a partida');
  }finally{global.confirm=confirm0}
  A.cancelMatch();
  if(lv.cur)throw new Error('confirmando, cancela');
  A.delMatch({dataset:{id:ult,ok:'1'}});           // "ok" = quem chamou ja perguntou
  if(l.matches.length!==n-1)throw new Error('delMatch com ok nao apagou');
  A.startMatch();A.goal({dataset:{s:'0'}});A.endMatch();
});
step('o fim nao deixa aviso que some: o cartao fixo no topo tem o placar e o "Voltar a partida" (D-129)',()=>{
  if(els['#toast'].classList._s.has('on'))throw new Error('o fim nao devia deixar toast');
  const h=viewProxima(L(),L().live);
  if(!/data-a="voltarPartida"/.test(h)||!/registrado/.test(h))throw new Error('o cartao do placar registrado com o voltar nao apareceu');
  A.startMatch();
  if(/data-a="voltarPartida"/.test(viewJogo(L(),L().live)))throw new Error('com a proxima partida rodando, a anterior nao tem mais volta');
  A.goal({dataset:{s:'0'}});A.endMatch();
});
step('trocar lado espelha a tela, do aparelho, sem mexer no racha (D-218)',()=>{
  const l=L(),lv=l.live,antes=JSON.stringify([lv.nextPair,lv.teams,lv.fila,lv.gkPool,lv.nextGks]);
  let h=viewProxima(l,lv);
  if(!/data-a="trocaLado"/.test(h))throw new Error('pre-partida sem "Trocar lado"');
  if(/esc2 vs3 inv/.test(h))throw new Error('comeca espelhado');
  A.trocaLado();h=viewProxima(l,lv);
  if(!/esc2 vs3 inv/.test(h))throw new Error('trocar lado nao espelhou');
  if(JSON.stringify([lv.nextPair,lv.teams,lv.fila,lv.gkPool,lv.nextGks])!==antes)throw new Error('trocar lado mexeu no estado do racha');
  A.startMatch();if(!/class="esc2 inv"/.test(viewJogo(l,l.live)))throw new Error('a partida ao vivo nao seguiu o lado da tela');
  A.trocaLado();if(/esc2 inv/.test(viewJogo(l,l.live)))throw new Error('trocar de novo nao voltou');
  A.goal({dataset:{s:'0'}});A.endMatch();
});
step('marcado por engano sai sem contar presenca; quem ja jogou sempre conta',()=>{
  const l=L(),lv=l.live;
  let p=l.players.find(x=>!lv.presentIds.includes(x.id));
  if(!p){p=mkPlayer(l,'Fantasma',l.cfg.startElo,false);l.players.push(p)}
  A.lateIn({dataset:{id:p.id}});A.lateFila({dataset:{id:p.id}});
  if(!lv.presentIds.includes(p.id))throw new Error('chegou agora nao marcou presenca');
  A.leaveRacha({dataset:{id:p.id}});
  if(!/Marquei errado/.test(els['#sheet'].innerHTML))throw new Error('quem nao jogou devia ganhar a escolha "foi embora / marquei errado"');
  A.leaveDo({dataset:{id:p.id,modo:'nao'}});
  if(lv.presentIds.includes(p.id))throw new Error('nao saiu da presenca');
  if((lv.leftIds||[]).includes(p.id))throw new Error('marcado por engano nao pode contar como presente');
  A.lateIn({dataset:{id:p.id}});A.lateFila({dataset:{id:p.id}});
  A.leaveDo({dataset:{id:p.id,modo:'foi'}});
  if(!(lv.leftIds||[]).includes(p.id))throw new Error('quem esteve e foi embora tem que contar');
  lv.leftIds=lv.leftIds.filter(x=>x!==p.id);       // era so teste: nao suja a sessao
  const jogou=lv.matchIds.length?Object.keys(jogosHoje(l,lv)).find(id=>lv.presentIds.includes(id)):null;
  if(jogou){const ti=lv.teams.findIndex(t=>t.ids.includes(jogou));
    A.leaveRacha({dataset:{id:jogou}});           // confirm() do stub diz sim: sai direto, contando
    if(!(lv.leftIds||[]).includes(jogou))throw new Error('quem ja jogou hoje tem que contar presenca ao sair');
    lv.leftIds=lv.leftIds.filter(x=>x!==jogou);lv.presentIds.push(jogou);if(ti>=0)lv.teams[ti].ids.push(jogou)}
});
step('substituicao vira trecho proprio',()=>{
  A.startMatch();
  const lv=L().live,c=lv.cur;
  c.startedAt=Date.now()-8*60000;                        // 8 min de partida
  A.goal({dataset:{s:'0'}});
  const fora=benchList(L(),lv);
  if(fora.length){
    c.events.push({t:Date.now()-3*60000,type:'sub',side:0,out:c.lineups[0][0],in:fora[0].id,gks:[...c.gks]});
    const k=c.lineups[0].indexOf(c.lineups[0][0]);c.lineups[0][k]=fora[0].id;
  }
  const st=splitStints(c,Date.now(),L().cfg);
  if(fora.length&&st.length!==2)throw new Error('esperava 2 trechos, veio '+st.length);
  A.goal({dataset:{s:'1'}});
  A.endMatch();
  const m=L().matches[L().matches.length-1];
  if(fora.length&&(!m.stints||m.stints.length!==2))throw new Error('a partida nao gravou os trechos');
});
step('escolher qual time entra',()=>{
  const lv=L().live;
  if(lv.teams.length>2){
    A.pickSide({dataset:{s:'0'}});
    A.setSide({dataset:{s:'0',i:'2'}});
    if(lv.nextPair[0]!==2)throw new Error('escolha nao aplicada');
  }
});
step('proxima partida entra com o time escolhido',()=>{
  const lv=L().live,querido=lv.nextPair?lv.nextPair[0]:null;
  A.startMatch();
  if(querido!=null&&lv.cur.a!==querido)throw new Error('entrou outro time');
});
step('chegou atrasado (sheet)',()=>A.lateSheet());
step('o racha de hoje aparece como ao vivo na aba Jogos',()=>{
  const l=L();if(!l.live||!l.live.matchIds.length)return;
  S.ui.tab='hist';S.ui.histRacha=null;render();
  if(!/live-badge/.test(els['#app'].innerHTML))throw new Error('o racha em andamento nao esta marcado como ao vivo na lista de rachas');
  S.ui.tab='racha';render();
});
step('gol sem autor avisa na tela ate alguem marcar',()=>{
  closeSheet();
  const l=L(),lv=l.live;if(!lv||!lv.cur)return;
  A.goal({dataset:{s:'1'}});render();
  if(!/noauthor/.test(els['#app'].innerHTML))throw new Error('gol sem autor devia avisar');
  const g=lv.cur.events.filter(e=>e.type==='goal'&&!e.pid).pop();
  A.setGoalScorer({dataset:{t:String(g.t),id:lv.cur.lineups[1][0]}});render();
  const resto=lv.cur.events.filter(e=>e.type==='goal'&&!e.pid).length;
  if(!resto&&/noauthor/.test(els['#app'].innerHTML))throw new Error('aviso devia sumir com todos os gols com autor');
  A.undo();
});
step('desfazer',()=>A.undo());
step('encerrar segunda partida',()=>{A.goal({dataset:{s:'1'}});A.finish({dataset:{r:'1'}})});
step('formato 11v11',()=>setFormat(11));
step('modo partida unica',()=>setMatchMode('unica'));
step('partida unica com goleiro fixo: escalacao sem vaga fantasma',()=>{
  const l=L(),lv=l.live;lv.stage='jogo';lv.cur=null;
  const gks=l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id);
  lv.presentIds=[...new Set(gks.concat(l.players.filter(p=>!p.gk).slice(0,10).map(p=>p.id)))];lv.gkToday=gks.slice();
  setFormat(5);applyPlan(l,lv);
  if((lv.gkPool||[]).length)throw new Error('com um goleiro por time nao deveria haver rodizio');
  render();
  if(/pl  empty|＋ completar|>vaga</.test(document.querySelector('#app').innerHTML))throw new Error('escalacao mostra vaga que nao existe (goleiro fixo conta como um dos 5)');
  setFormat(11);
});
step('modo varias curtas',()=>setMatchMode('curtas'));
step('comecar partida para as substituicoes',()=>A.startMatch());
step('substituir tocando em quem esta em quadra e depois em quem entra',()=>{
  const c0=L().live.cur,out=c0.lineups[0].find(id=>id!==c0.gks[0]),fora=benchList(L(),L().live);
  if(!fora.length)return;
  A.subPick({dataset:{s:'0',id:out}});
  A.subPick({dataset:{id:fora[0].id}});
  const c=L().live.cur;
  if(c.lineups[0].includes(out)||!c.lineups[0].includes(fora[0].id))throw new Error('a troca nao aconteceu');
  if(L().live.sel)throw new Error('a marca deveria sumir depois da troca');
});
step('substituicao vale para o lado: quem entrou e do lado, quem saiu vai para o fim da fila; ↶ desfaz (D-129)',()=>{
  const lv=L().live,c=lv.cur;if(!c)return;
  const t=lv.teams[c.a],ev=c.events[c.events.length-1];
  if(ev.type!=='sub'||!ev.in||!ev.out||!ev.roda||ev.roda.jOut<0||ev.roda.filaPos<0)return;   // so o caso limpo: da fila, no lugar de alguem do lado
  if(!t.ids.includes(ev.in)||t.ids.includes(ev.out))throw new Error('quem entrou devia ser do lado, quem saiu nao');
  const f=filaDe(lv);if(f[f.length-1]!==ev.out)throw new Error('quem saiu vai para o fim da fila');
  if(ev.roda&&ev.roda.filaPos>=0&&!(lv.pref&&lv.pref[ev.in]>=0))throw new Error('quem entrou da fila guarda a preferencia');
  lv.teams.forEach(tt=>{if(tt.ids.length!==tt.ids.filter(Boolean).length)throw new Error('time com buraco')});
  A.undo();
  if(t.ids.includes(ev.in)||!t.ids.includes(ev.out)||filaDe(lv).includes(ev.out)||!filaDe(lv).includes(ev.in))throw new Error('↶ devia devolver lado e fila');
  A.doSub({dataset:{s:'0',out:ev.out,id:ev.in}});          // refaz a troca para os passos seguintes
});
step('foi embora no meio da partida: sai de tudo, a partida segue com um a menos',()=>{
  const lv=L().live,c=lv.cur;if(!c)return;
  const id=c.lineups[1][c.lineups[1].length-1],antes=c.lineups[1].length,tam=lv.presentIds.length;
  saiuNoMeio=id;
  onDrop(id,{dataset:{dropZone:'leave'}});          // arrastar o nome até "Foi embora" (confirm() do stub diz sim)
  if(c.lineups[1].length!==antes-1)throw new Error('deveria ter saido da quadra');
  if(lv.presentIds.length!==tam-1||lv.presentIds.includes(id))throw new Error('deveria ter saido da presenca');
  if(!(lv.leftIds||[]).includes(id))throw new Error('quem saiu deveria ficar registrado como presente do racha');
  if(lv.teams.some(t=>t.ids.includes(id)))throw new Error('deveria ter saido do time');
  const st=splitStints(c,Date.now()+60000,L().cfg);
  if(st[st.length-1].lineups[1].includes(id))throw new Error('o trecho seguinte ainda conta com ele');
});
step('a escalacao nao leva o icone ⇄ de substituto: quem entrou tem a seta verde (D-129)',()=>{
  const lv=L().live,c=lv.cur;if(!c)return;render();
  if(/class="ic sub"/.test(els['#app'].innerHTML))throw new Error('o ⇄ de substituto devia ter saido');
  if(c.events.some(e=>e.type==='sub'&&e.in)&&!/title="entrou">▲/.test(els['#app'].innerHTML))throw new Error('quem entrou nesta partida devia levar a seta verde');
});
step('substituir tocando em quem esta fora e depois em quem sai',()=>{
  const fora=benchList(L(),L().live),out=L().live.cur.lineups[1][0];
  if(!fora.length)return;
  A.subPick({dataset:{id:fora[0].id}});
  A.subPick({dataset:{s:'1',id:out}});
  const c=L().live.cur;
  if(c.lineups[1].includes(out)||!c.lineups[1].includes(fora[0].id))throw new Error('a troca nao aconteceu');
});
step('dois toques em quadra so movem a marca (nao trocam ninguem de time; goleiro com goleiro e a excecao, D-47)',()=>{
  const c=L().live.cur,a=c.lineups[0].find(id=>id!==c.gks[0]),b=c.lineups[1].find(id=>id!==c.gks[1]),antes=JSON.stringify(c.lineups);
  A.subPick({dataset:{s:'0',id:a}});A.subPick({dataset:{s:'1',id:b}});
  if(L().live.sel!==b)throw new Error('a marca deveria ir para o segundo nome');
  if(JSON.stringify(c.lineups)!==antes)throw new Error('a escalacao nao podia mudar');
  A.subPick({dataset:{s:'1',id:b}});
});
step('ninguem duplicado apos substituicoes',()=>{
  const c=L().live.cur,todos=[...c.lineups[0],...c.lineups[1]];
  if(new Set(todos).size!==todos.length)throw new Error('jogador em dois times ao mesmo tempo');
});
step('voltar para a tela de times',()=>A.teamsBack());
step('no racha curto o botao de rodizio existe e alterna fixo/rodizio na mao (D-140)',()=>{
  const lv=L().live;render();
  if(!/data-a="gkMode"/.test(els['#app'].innerHTML))throw new Error('o botao de rodizio devia aparecer no racha curto');
  const antes=comRodizio(lv);A.gkMode();
  if(comRodizio(lv)===antes)throw new Error('o botao devia alternar o rodizio');
  A.gkMode();if(comRodizio(lv)!==antes)throw new Error('o botao devia voltar ao que era');
  A.balance();
});
step('selecionar jogador e mandar para o card de goleiros: vira goleiro do dia, e a conta decide (rodizio ou fixo no time)',()=>{
  const lv=L().live,alguem=lv.teams[0].ids.find(id=>!ehGkHoje(lv,id));
  A.sel({dataset:{id:alguem},classList:{toggle(){}}});
  A.toPool({dataset:{}});
  if(!ehGkHoje(lv,alguem))throw new Error('devia virar goleiro do dia');
  const nGk=lv.presentIds.filter(id=>ehGkHoje(lv,id)).length;
  if(nGk===lv.teams.length?(lv.gkPool.length||!lv.teams.some(t=>t.ids.includes(alguem))):(!lv.gkPool.includes(alguem)||lv.teams.some(t=>t.ids.includes(alguem))))throw new Error('um goleiro por grupo = fixo no time; senao, rodizio (D-140)');
});
step('arrastar entre times troca os dois de lugar',()=>{
  const lv=L().live,a=lv.teams[0].ids[0],b=lv.teams[1].ids[0];
  onDrop(a,{dataset:{dropPlayer:b}});
  if(!lv.teams[0].ids.includes(b)||!lv.teams[1].ids.includes(a))throw new Error('a troca nao aconteceu');
});
step('arrastar para o card de fora tira do time',()=>{
  const lv=L().live,x=lv.teams[0].ids[0];
  onDrop(x,{dataset:{dropZone:'bench'}});
  if(lv.teams.some(t=>t.ids.includes(x)))throw new Error('continuou escalado');
});
step('cancelar selecao',()=>{A.sel({dataset:{id:L().live.teams[0].ids[0]},classList:{toggle(){}}});A.clearSel()});
step('recomecar partida',()=>A.startMatch());
step('aba patentes',()=>{S.ui.tab='ranking';render()});
step('ficha do jogador',()=>A.pSheet({dataset:{id:L().players[0].id}}));
step('juntar dois cadastros da mesma pessoa — e separar de novo',()=>{
  const l=L();
  const ult=[...l.matches].sort((a,b)=>a.ts-b.ts).pop();if(!ult)throw new Error('sem partida para o teste');
  const jogos=p=>p.L.games+p.G.games;
  /* o "Rodrigo" de verdade e o cadastro repetido que jogou UMA partida no lugar dele */
  const real=l.players.find(p=>jogos(p)>0&&!ult.lineups.flat().includes(p.id)&&ult.lineups[0].length);
  const dup=mkPlayer(l,real.name+' (repetido)',l.cfg.startElo,false);l.players.push(dup);
  const clone=trocaId(JSON.parse(JSON.stringify(ult)),ult.lineups[0][0],dup.id);
  clone.id=uid();clone.ts=ult.ts+1000;clone.sessionId='sess-dup';delete clone.deltas;delete clone.moves;
  l.matches.push(clone);rebuildAll(l);
  const jReal=jogos(real),jDup=jogos(dup);
  if(!jDup)throw new Error('o cadastro repetido devia ter 1 partida');
  if(juntaveis(l,real.id,dup.id))throw new Error('devia poder juntar: '+juntaveis(l,real.id,dup.id));
  /* quem esteve na mesma partida nao e a mesma pessoa */
  const outro=ult.lineups[0][1]||ult.lineups[1][0];
  if(!juntaveis(l,outro,dup.id))throw new Error('dois que jogaram a mesma partida nao podem ser juntados');
  A.mergeSheet({dataset:{id:dup.id}});
  if(!/mergePick/.test(els['#sheet'].innerHTML))throw new Error('folha de juntar sem a lista');
  A.mergePick({dataset:{id:dup.id,o:real.id}});
  if(!/mergeDo/.test(els['#sheet'].innerHTML))throw new Error('folha de confirmacao sem as opcoes');
  A.mergeDo({dataset:{fica:real.id,some:dup.id}});
  if(P(l,dup.id))throw new Error('o repetido devia ter sumido');
  if(jogos(real)!==jReal+jDup)throw new Error('as partidas do repetido deviam contar para quem ficou: '+jogos(real)+' vs '+(jReal+jDup));
  if(!temId(l.matches.find(m=>m.id===clone.id),real.id))throw new Error('a partida nao foi reescrita');
  const e=juncoesDe(l,real.id)[0];if(!e)throw new Error('a ficha de quem ficou nao sabe da juncao');
  A.pSheet({dataset:{id:real.id}});
  if(!/Separar de novo/.test(els['#sheet'].innerHTML))throw new Error('ficha sem o "separar de novo"');
  A.unmerge({dataset:{ref:e.id}});
  const volta=P(l,dup.id);
  if(!volta||volta.name!==dup.name)throw new Error('separar devia recriar o cadastro com o mesmo id e nome');
  if(jogos(volta)!==jDup||jogos(real)!==jReal)throw new Error('separar devia devolver as partidas: real '+jogos(real)+'/'+jReal+' dup '+jogos(volta)+'/'+jDup);
  if(juncoesDe(l,real.id).length)throw new Error('a juncao desfeita ainda aparece como em pe');
  A.unmerge({dataset:{ref:e.id}});                  // segunda vez: nao duplica nada
  if(l.players.filter(p=>p.id===dup.id).length!==1)throw new Error('separar duas vezes duplicou o cadastro');
  /* limpa o cenario */
  l.matches=l.matches.filter(m=>m.id!==clone.id);l.players=l.players.filter(p=>p.id!==dup.id);rebuildAll(l);closeSheet();
});
step('assumir perfil (Sou eu): o primeiro vinculado vira admin',()=>{
  S.me.name=S.me.name||'tester';
  A.pSheet({dataset:{id:L().players[0].id}});A.pdOwner();A.pdSave();
  if(L().players[0].owner!==S.me.name)throw new Error('perfil nao foi vinculado');
  if(L().players[0].role!=='admin')throw new Error('primeiro perfil vinculado deveria ser admin, veio '+L().players[0].role);
  if(!souAdmin(L()))throw new Error('souAdmin deveria ser true');
});
step('nao da para tirar o ultimo admin',()=>{
  A.pSheet({dataset:{id:L().players[0].id}});A.pdRole({dataset:{r:'jogador'}});A.pdSave();
  if(L().players[0].role!=='admin')throw new Error('o ultimo admin foi rebaixado');
  A.pdCancel();
});
step('opinar sobre o nivel: um toque salva, a entrada e media/mediana e o historico reaplica (D-95)',()=>{
  const l=L(),eu=euId(l);if(!eu)throw new Error('sem perfil vinculado');
  const p=l.players.find(x=>x.L.games>0&&x.id!==eu);
  A.pSheet({dataset:{id:p.id}});
  /* D-127: a ficha nao tem a escada; tem o botao que leva ao cartao da pessoa em "Minhas opinioes" */
  if(/data-a="opSet"/.test(els['#sheet'].innerHTML))throw new Error('a ficha nao pode ter a escada de opiniao');
  if(/data-a="opIr"/.test(els['#sheet'].innerHTML))throw new Error('a ficha nao leva mais ao cartao de opiniao (D-196)');
  A.opIr({dataset:{pid:p.id,r:'L'}});   // o atalho continua existindo (a folha de opinioes dadas usa)
  if(!new RegExp('data-a="opSet" data-pid="'+p.id+'"').test(els['#sheet'].innerHTML))throw new Error('o botao da ficha devia abrir o cartao dessa pessoa');
  const prev=hojeCom(l,p,'L',10);
  p.L.op=[];rebuildAll(l);
  A.opSet({dataset:{pid:p.id,r:'L',s:'10',back:'ficha'}});
  if(Math.round(p.L.base)!==Math.round(stepMid(10)))throw new Error('uma opiniao: base devia ser o meio do degrau: '+p.L.base);
  if(p.L.rank!==prev)throw new Error('hoje nao bateu com a reaplicacao: '+p.L.rank+' vs '+prev);
  if(!p.L.def)throw new Error('def deveria ligar');
  const lg=l.log[l.log.length-1]||{};if(lg.a!=='op'||lg.to!==10||lg.by!==eu)throw new Error('log nao registrou a opiniao: '+JSON.stringify(lg));
  const outro=l.players.find(x=>x.id!==eu&&x.id!==p.id);const papel0=outro.role;outro.role='lancador';
  p.L.op.push({by:outro.id,e:stepMid(4),ts:Date.now()});rebuildAll(l);
  if(Math.round(p.L.base)!==Math.round((stepMid(10)+stepMid(4))/2))throw new Error('duas opinioes: base devia ser a media');
  if(!p.L.dv)throw new Error('duas patentes de distancia: devia marcar divergencia');
  A.pSheet({dataset:{id:p.id}});
  if(!/Opiniões muito diferentes \(/.test(els['#sheet'].innerHTML))throw new Error('ficha nao avisou a divergencia com os extremos (admin)');
  {const me=l.players.find(x=>x.id===eu),r0=me.role;me.role='lancador';A.pSheet({dataset:{id:p.id}});const hd=els['#sheet'].innerHTML;   // D-197: para quem não modera, o aviso vem sem as patentes extremas
   if(!/Opiniões muito diferentes: as partidas/.test(hd)||/muito diferentes \(/.test(hd))throw new Error('lançador devia ver o aviso sem os extremos');me.role=r0;}
  /* D-121: não existe anular a opinião de outra pessoa — nem botão na ficha, nem ação */
  if(A.opDel)throw new Error('a acao de anular opiniao de outro nao deveria existir');
  if(/data-a="opDel"/.test(els['#sheet'].innerHTML))throw new Error('a ficha nao deveria ter o ✕ de anular');
  p.L.op=p.L.op.filter(o=>o.by!==outro.id);rebuildAll(l);
  A.opSet({dataset:{pid:p.id,r:'L',s:'10',back:'ficha'}});          // tocar de novo tira
  if(p.L.op.length||p.L.def)throw new Error('tocar de novo devia tirar a opiniao');
  const e1=p.L.elo;rebuildAll(l);if(p.L.elo!==e1)throw new Error('recalculo nao e estavel');
  outro.role=papel0;A.pdCancel();
});
step('estilo de jogo: voto na ficha, no cartao e em Stats; some do Stats depois de votar (D-230)',()=>{
  const l=L(),eu=euId(l);if(!eu)throw new Error('sem perfil vinculado');
  const p=l.players.find(x=>x.id!==eu&&!x.arq&&x.L.games>0);delete p.est;
  /* ficha: os tres botoes do SEU voto, para qualquer um (inclusive voce) */
  A.pSheet({dataset:{id:p.id}});
  delete p.mov;A.pSheet({dataset:{id:p.id}});
  for(const [k,v] of [['est','F'],['est','D'],['est','A'],['mov','C'],['mov','M'],['mov','P']])
    if(!new RegExp('data-a="estSet" data-pid="'+p.id+'" data-k="'+k+'" data-v="'+v+'"').test(els['#sheet'].innerHTML))throw new Error('a ficha devia ter o botao '+k+'/'+v);
  if(!/Estilo de jogo/.test(els['#sheet'].innerHTML)||!/Posição: ninguém votou/.test(els['#sheet'].innerHTML)||!/Movimentação: ninguém votou/.test(els['#sheet'].innerHTML))throw new Error('a ficha devia ter a secao Estilo de jogo com os dois criterios');
  A.estSet({dataset:{pid:p.id,k:'est',v:'A',ctx:'ficha'}});
  if(!p.est||p.est.length!==1||p.est[0].by!==eu||p.est[0].v!=='A')throw new Error('voto nao gravou: '+JSON.stringify(p.est));
  if(!/Posição: <b>mais atrás<\/b> · 1 voto/.test(els['#sheet'].innerHTML))throw new Error('ficha nao mostrou o consolidado');
  const lg=l.log[l.log.length-1]||{};if(lg.a!=='est'||lg.k!=='est'||lg.to!=='A'||lg.by!==eu)throw new Error('registro nao anotou o voto');
  A.estSet({dataset:{pid:p.id,k:'mov',v:'P',ctx:'ficha'}});
  if(!p.mov||p.mov[0].v!=='P'||p.est.length!==1)throw new Error('movimentacao nao gravou separada da posicao');
  if(!/Movimentação: <b>mais parado<\/b>/.test(els['#sheet'].innerHTML))throw new Error('ficha nao mostrou a movimentacao');
  if(!playerFacts(p).mov)throw new Error('a movimentacao tem que ir para o servidor');
  A.estSet({dataset:{pid:p.id,k:'est',v:'A',ctx:'ficha'}});if(!Array.isArray(p.est)||p.est.length)throw new Error('tocar de novo devia tirar o voto (e deixar [], D-237)');
  A.estSet({dataset:{pid:p.id,k:'mov',v:'P',ctx:'ficha'}});if(!Array.isArray(p.mov)||p.mov.length)throw new Error('tocar de novo devia tirar o voto de movimentacao');
  if(!Array.isArray(playerFacts(p).est))throw new Error('voto retirado sobe como [] para o banco tirar (D-237)');
  /* o voto vai para o servidor so de quem tem; quem nao tem nao muda (sem upload em massa) */
  {const nunca=l.players.find(x=>!('est' in x)&&!('mov' in x));
   if(nunca&&('est' in playerFacts(nunca)||'mov' in playerFacts(nunca)))throw new Error('quem nunca teve voto nao pode ganhar os campos de estilo (seria upload em massa)');}
  /* cartao de opinioes: a linha do estilo so na linha, e nao passa para a proxima pessoa */
  S.ui.opRole='L';A.opIr({dataset:{pid:p.id,r:'L'}});
  if(!new RegExp('data-a="estSet" data-pid="'+p.id+'" data-k="est"[^>]*data-ctx="op"').test(els['#sheet'].innerHTML)||!new RegExp('data-a="estSet" data-pid="'+p.id+'" data-k="mov"[^>]*data-ctx="op"').test(els['#sheet'].innerHTML))throw new Error('o cartao devia ter os dois criterios de estilo');
  const i0=OPV.i,s0=OPV.solto;A.estSet({dataset:{pid:p.id,k:'est',v:'F',ctx:'op'}});
  if(OPV.i!==i0||OPV.solto!==s0)throw new Error('votar no estilo nao pode passar para a proxima pessoa');
  if(!p.est||p.est[0].v!=='F')throw new Error('voto pelo cartao nao gravou');
  closeSheet();
  /* Stats: o que falta voce opinar sobre ele */
  delete p.est;delete p.mov;p.L.op=(p.L.op||[]).filter(o=>o.by!==eu);rebuildAll(l);
  A.pStats({dataset:{id:p.id}});
  if(!/Falta a sua opinião/.test(els['#app'].innerHTML))throw new Error('Stats devia mostrar o que falta opinar');
  if(!new RegExp('data-a="opIr" data-pid="'+p.id+'" data-r="L"').test(els['#app'].innerHTML))throw new Error('Stats devia levar ao cartao do nivel');
  A.estSet({dataset:{pid:p.id,k:'est',v:'D',ctx:'stats'}});
  if(new RegExp('data-a="estSet" data-pid="'+p.id+'" data-k="est"').test(els['#app'].innerHTML))throw new Error('depois de votar, a posicao some do Stats');
  if(!new RegExp('data-a="estSet" data-pid="'+p.id+'" data-k="mov"').test(els['#app'].innerHTML))throw new Error('a movimentacao ainda falta: devia continuar');
  A.estSet({dataset:{pid:p.id,k:'mov',v:'C',ctx:'stats'}});
  if(new RegExp('data-a="estSet" data-pid="'+p.id+'"').test(els['#app'].innerHTML))throw new Error('depois de votar nos dois, o estilo some do Stats');
  p.L.op.push({by:eu,e:stepMid(7),ts:Date.now()});rebuildAll(l);render();
  if(/Falta a sua opinião/.test(els['#app'].innerHTML))throw new Error('com tudo dado, o bloco some');
  /* voce mesmo: so o estilo (nivel de si ninguem da) */
  const me=P(l,eu);delete me.est;delete me.mov;A.pStats({dataset:{id:eu}});
  if(!new RegExp('data-a="estSet" data-pid="'+eu+'"').test(els['#app'].innerHTML))throw new Error('no seu Stats devia aparecer o seu estilo');
  if(new RegExp('data-a="opIr" data-pid="'+eu+'"').test(els['#app'].innerHTML))throw new Error('nivel de si mesmo nao se da');
  p.L.op=p.L.op.filter(o=>o.by!==eu);delete p.est;delete p.mov;rebuildAll(l);S.ui.tab='jogadores';render();
});
step('rebaixar quem opinou a jogador invalida as opinioes dele sem apagar; promover de volta revalida (D-121)',()=>{
  const l=L(),eu=euId(l);
  const autor=l.players.find(x=>x.id!==eu&&x.role!=='admin');const papel0=autor.role;autor.role='lancador';
  const alvo=l.players.find(x=>x.id!==eu&&x.id!==autor.id);
  alvo.L.op=[{by:autor.id,e:stepMid(13),ts:1}];rebuildAll(l);
  if(!alvo.L.def)throw new Error('opiniao do lancador nao valeu');
  A.pSheet({dataset:{id:autor.id}});A.pdRole({dataset:{r:'jogador'}});A.pdSave();
  if(autor.role!=='jogador')throw new Error('papel nao mudou');
  if(alvo.L.op.length!==1)throw new Error('a opiniao do rebaixado nao pode sumir');
  if(alvo.L.def)throw new Error('a opiniao do rebaixado nao pode valer');
  if(l.log.some(e=>e.a==='opClear'&&e.by===autor.id))throw new Error('nao devia registrar anulacao');
  A.pSheet({dataset:{id:alvo.id,r:'L'}});
  /* a ficha não lista opinião individual (D-125): a do rebaixado some da contagem */
  if(!/sem opinião/.test(els['#sheet'].innerHTML)||/1 opinião/.test(els['#sheet'].innerHTML))throw new Error('a ficha devia contar a opiniao do rebaixado como sem valor');
  A.pSheet({dataset:{id:autor.id}});A.pdRole({dataset:{r:'lancador'}});A.pdSave();
  if(!alvo.L.def)throw new Error('promovido de volta: a opiniao devia voltar a valer');
  autor.role=papel0;alvo.L.op=[];rebuildAll(l);closeSheet();
});
step('minhas opinioes: quem nao joga nesta posicao nao e obrigatorio, mas o toque na lista apagada abre o cartao dele',()=>{
  const l=L(),eu=euId(l);if(!eu)return;
  S.ui.opRole='L';OPV.ordem=[];A.opSheet();
  const gk=l.players.find(p=>p.id!==eu&&p.gk&&!(p.L.games>0));if(!gk)return console.log('  (sem goleiro fora da fila da linha para testar)');
  if(OPV.ordem.includes(gk.id))throw new Error('goleiro sem partida na linha nao devia estar na fila da linha');
  if(!new RegExp('data-a="opSheet" data-solto="'+gk.id+'"').test(els['#sheet'].innerHTML))throw new Error('a lista apagada devia abrir o cartao, nao a ficha');
  A.opSheet({dataset:{solto:gk.id}});
  const h=els['#sheet'].innerHTML;
  if(!new RegExp('data-a="opSet" data-pid="'+gk.id+'"').test(h))throw new Error('o cartao do solto nao abriu');
  if(!/fora da fila da linha/.test(h)||!/Voltar à fila/.test(h))throw new Error('o cartao do solto devia dizer que ele esta fora da fila');
  const op0=(gk.L.op||[]).slice();
  A.opSet({dataset:{pid:gk.id,r:'L',s:'7',back:'lista'}});
  if(!(gk.L.op||[]).some(o=>o.by===eu))throw new Error('a opiniao sobre o solto nao foi gravada');
  if(OPV.solto)throw new Error('depois de opinar devia voltar para a fila');
  gk.L.op=op0;rebuildAll(l);closeSheet();
});
step('jogador pode dar opiniao, mas ela nao vale (D-121)',()=>{
  const l=L(),eu=euId(l),me=P(l,eu);const papel0=me.role;me.role='jogador';
  const p=l.players.find(x=>x.id!==eu);const op0=(p.L.op||[]).slice();p.L.op=[];rebuildAll(l);
  try{
    A.opSet({dataset:{pid:p.id,r:'L',s:'10',back:'ficha'}});
    if(!(p.L.op||[]).some(o=>o.by===eu))throw new Error('jogador devia conseguir registrar a opiniao');
    if(p.L.def)throw new Error('a opiniao do jogador nao pode valer');
    S.ui.tab='ranking';render();
    if(!/valem quando você for Lançador/.test(els['#app'].innerHTML))throw new Error('o card devia avisar que a opiniao ainda nao vale');
    if(/card pulse/.test(els['#app'].innerHTML))throw new Error('o card nao devia pulsar para quem a opiniao nao vale');
  }finally{p.L.op=op0;me.role=papel0;rebuildAll(l);closeSheet()}
});
step('minhas opinioes: a lista de quem lanca, um toque por pessoa',()=>{
  const l=L(),eu=euId(l);
  S.ui.tab='ranking';render();
  if(!/data-a="opSheet"/.test(els['#app'].innerHTML))throw new Error('aba Jogadores sem o card de opinioes');
  A.opSheet();
  const h=els['#sheet'].innerHTML;
  if(!/Minhas opiniões/.test(h)||!/data-back="lista"/.test(h))throw new Error('folha de opinioes nao abriu');
  if(new RegExp('data-pid="'+eu+'"').test(h))throw new Error('nao se opina sobre si mesmo');
  /* um cartao por vez: a pessoa da vez e a primeira da ordem; salvar avanca para a proxima sem a minha opiniao */
  const alvo=P(l,OPV.ordem[0]);if(!alvo)throw new Error('cartao sem pessoa');
  if(!/data-a="opopt"|class="opopt/.test(h))throw new Error('cartao sem as opcoes grandes');
  if((h.match(/data-a="opSet"/g)||[]).length!==6)throw new Error('o cartao devia ter exatamente 6 opcoes: 5 patentes e "nao sei" (uma pessoa por vez)');
  A.opSet({dataset:{pid:alvo.id,r:'L',s:'7',back:'lista'}});
  if(!(alvo.L.op||[]).some(o=>o.by===eu))throw new Error('opinar pelo cartao nao salvou');
  if(!/Minhas opiniões/.test(els['#sheet'].innerHTML))throw new Error('a folha devia continuar aberta');
  if(OPV.i===0&&OPV.ordem.length>1)throw new Error('devia ter avancado para a proxima pessoa');
  A.opNav({dataset:{d:'-1'}});if(OPV.i!==0)throw new Error('anterior nao voltou');
  /* "nao sei": conta como resposta, nao como opiniao */
  const seg=P(l,OPV.ordem[1]);const def0=seg.L.def,base0=seg.L.base;
  A.opSet({dataset:{pid:seg.id,r:'L',s:'ns',back:'lista'}});
  const ns=(seg.L.op||[]).find(o=>o.by===eu);if(!ns||ns.e!==null)throw new Error('nao sei nao foi anotado');
  if(seg.L.def!==def0||seg.L.base!==base0)throw new Error('nao sei mexeu na entrada');
  if(!/não sei/.test(els['#sheet'].innerHTML))throw new Error('a lista nao mostra o nao sei');
  A.opSet({dataset:{pid:seg.id,r:'L',s:'ns',back:'lista'}});
  if((seg.L.op||[]).some(o=>o.by===eu))throw new Error('tocar de novo em nao sei devia tirar');
  if(opPendentes(l)<OP_MUITOS)throw new Error('com quase todo mundo pendente, opPendentes devia passar do limite');
  S.ui.tab='ranking';render();
  if(!/class="card pulse"/.test(els['#app'].innerHTML))throw new Error('card de opinioes devia pulsar com muita avaliacao pendente');
  if(!/Faltam <b/.test(els['#app'].innerHTML))throw new Error('o card devia dizer onde falta');
  /* vindo do card: abre na posicao em que falta e na primeira pessoa pendente */
  S.ui.opRole='G';l.players.forEach(x=>{if(x.id!==eu&&jogaEm(x,'G')&&!(x.G.op||[]).some(o=>o.by===eu))x.G.op=(x.G.op||[]).concat([{by:eu,e:null,ts:1}])});
  A.opSheet({dataset:{go:'1'}});
  if(S.ui.opRole!=='L')throw new Error('sem pendencia no gol, devia abrir na linha');
  const primeiro=P(l,OPV.ordem[OPV.i]);if(!primeiro||(primeiro.L.op||[]).some(o=>o.by===eu))throw new Error('devia abrir na primeira pessoa pendente');
  if(!/class="segn"/.test(els['#sheet'].innerHTML))throw new Error('a aba devia mostrar quantas faltam');
  l.players.forEach(x=>{if(x.G&&x.G.op)x.G.op=x.G.op.filter(o=>!(o.by===eu&&o.e===null))});
  A.opSheet();
  A.opSheet({dataset:{i:'1'}});if(OPV.i!==1)throw new Error('ir para alguem pela lista nao funcionou');
  A.opRole({dataset:{v:'G'}});if(!/🧤 Gol/.test(els['#sheet'].innerHTML))throw new Error('trocar para gol nao redesenhou');
  A.opRole({dataset:{v:'L'}});
  A.opSet({dataset:{pid:alvo.id,r:'L',s:'7',back:'lista'}});   // tira de novo
  closeSheet();S.ui.tab='racha';render();
});
step('minhas opinioes: com tudo dado, a folha abre no "todas dadas", sem cartao de pessoa',()=>{
  const l=L(),eu=euId(l);if(!eu)return;
  const dadas=[];
  l.players.forEach(p=>{if(p.id===eu)return;['L','G'].forEach(k=>{const tr=p[k];tr.op=tr.op||[];if(!tr.op.some(o=>o.by===eu)){tr.op.push({by:eu,e:null,ts:1});dadas.push([tr,eu])}})});
  rebuildAll(l);OPV.ordem=[];
  try{
    A.opSheet({dataset:{go:'1'}});
    const h=els['#sheet'].innerHTML;
    if(!/Todas as suas opiniões/.test(h))throw new Error('devia abrir no "todas dadas"');
    if(/data-a="opSet"/.test(h))throw new Error('nao devia mostrar o cartao de uma pessoa por padrao');
    A.opSheet({dataset:{i:'0'}});
    if(!/data-a="opSet"/.test(els['#sheet'].innerHTML))throw new Error('tocar na lista ainda tem que abrir o cartao da pessoa');
  }finally{dadas.forEach(([tr,by])=>{tr.op=tr.op.filter(o=>!(o.by===by&&o.e===null&&o.ts===1))});rebuildAll(l);OPV.ordem=[];closeSheet()}
});
step('admin ve o elo cru, discreto, na escada',()=>{
  if(viewEscada(L()).indexOf('Elo — só o admin vê')<0)throw new Error('elo sutil nao apareceu para o admin');
});
step('quem nao e admin nao revisa nem corrige patente',()=>{
  const l=L(),m=l.matches[0];const eu=l.players[0];
  eu.role='lancador';l.players[1].owner='outro';l.players[1].role='admin';   // agora o admin e outra pessoa
  if(souAdmin(l))throw new Error('ainda admin');
  if(viewEscada(l).indexOf('Elo — só o admin vê')>=0)throw new Error('quem nao e admin nao pode ver o elo cru');
  /* D-175: a linha da escada nao carrega V/E/D nem segunda linha; e uma linha por pessoa */
  {const h=viewEscada(l);if(/\d+V \d+E \d+D/.test(h))throw new Error('a escada nao mostra V/E/D (D-175)');
   if(!/class="rank um"/.test(h)||/class="meta"/.test(h))throw new Error('linha da escada devia ser de uma linha so');
   if(/⏳ \d+\/\d+ partidas/.test(h))throw new Error('na escada o calibrando e so o numero, sem "partidas" (D-175)')}
  const antes=JSON.stringify([m.score,m.result,m.events]);A.golPick({dataset:{id:m.id,i:'0'}});A.novoGol({dataset:{id:m.id}});
  if(ESC||JSON.stringify([m.score,m.result,m.events])!==antes)throw new Error('lancador abriu a correcao da partida');
  const r0=eu.L.rank;A.opSet({dataset:{pid:eu.id,r:'L',s:'13',back:'ficha'}});
  if(eu.L.rank!==r0||(eu.L.op||[]).some(o=>o.by===eu.id))throw new Error('lancador opinou sobre si mesmo');
  A.pdCancel();
  S.ui.tab='hist';render();if(/data-a="review"/.test(document.querySelector('#app').innerHTML))throw new Error('botao Revisar aparece para lancador');
  eu.role='admin';l.players[1].owner=null;l.players[1].role='lancador';S.ui.tab='racha';render();
});
step('aba numeros',()=>{S.ui.tab='stats';render()});
step('numeros: trocar de periodo',()=>{A.statsPer({dataset:{v:'sempre'}});A.statsPer({dataset:{v:String(new Date().getFullYear())}});A.statsPer({dataset:{v:'2019'}});A.statsPer({dataset:{v:'ano'}})});
step('abrir a folha de um ranking e inverter a ordem (D-112)',()=>{
  S.ui.statsTab='racha';A.statsPer({dataset:{v:'sempre'}});
  if(document.querySelector('#app').innerHTML.indexOf('Ver ')<0)throw new Error('faltou o "Ver mais" nos rankings');
  A.rkSheet({dataset:{k:'pct'}});
  if(!/Do 1º ao último/.test($('#sheet').innerHTML))throw new Error('folha do ranking nao abriu com a ordem');
  A.rkInv({dataset:{k:'pct',v:'1'}});
  if(!/class="on" data-a="rkInv" data-k="pct" data-v="1"/.test($('#sheet').innerHTML))throw new Error('inverter nao marcou o seletor');
  closeSheet();A.rkSheet({dataset:{k:'pct'}});
  if(!/class="on" data-a="rkInv" data-k="pct" data-v="0"/.test($('#sheet').innerHTML))throw new Error('reabrir tem que voltar para "do 1º ao último"');
  closeSheet();
});
step('numeros: ultimo racha e ultimo mes',()=>{
  A.statsTab({dataset:{v:'racha'}});
  A.statsPer({dataset:{v:'racha'}});
  const h=els['#app'].innerHTML;
  if(!/Racha de /.test(h)||!/Destaques do racha/.test(h))throw new Error('aba racha no periodo "ultimo racha" sem os cards proprios');
  /* a % de vitorias realizada sempre sai; o "(esp.)" depende de m.pre cobrir a
     escalacao inteira (trecho curto descartado pode tirar — D-75), entao nao e exigido */
  if(/Times do racha/.test(h)&&!/% <small>real<\/small>/.test(h))throw new Error('faltou o realizado (empate vale meio) discreto na linha dos times');
  if(/Rankings/.test(h))throw new Error('ranking de temporada nao cabe no ultimo racha');
  /* o ranking "rendeu acima do esperado" existe em todo periodo, nao so no racha (D-143) */
  A.statsPer({dataset:{v:'sempre'}});
  if(!/Rendeu acima do esperado/.test(els['#app'].innerHTML))throw new Error('ranking "rendeu acima do esperado" nao saiu em "sempre"');
  A.statsPer({dataset:{v:'racha'}});
  A.rkSheet({dataset:{k:'rvenc'}});
  if(!/Quem mais ganhou/.test($('#sheet').innerHTML))throw new Error('folha do ranking da noite nao abriu');
  closeSheet();
  A.statsPer({dataset:{v:'mes'}});
  if(!/class="on" data-a="statsPer" data-v="mes"/.test(els['#app'].innerHTML)||statsPeriodo(L()).slice(0,4)!=='mes:')throw new Error('periodo do mes nao aplicou (o botao aceso e o filtro fixo dizem o periodo; os titulos nao, D-185)');
  A.statsPer({dataset:{v:'ano'}});A.statsTab({dataset:{v:'jogador'}});
});
step('revisao: corrigir autor de gol de partida encerrada (rascunho + salvar)',()=>{
  const l=L(),m=[...l.matches].reverse().find(x=>(x.goals||[]).length&&podeCorrigirEsc(x));
  if(!m)return;
  A.review({dataset:{id:m.id}});
  const h=els['#sheet'].innerHTML;
  if(!/corrigir o gol/.test(h))throw new Error('revisao sem a lista de gols');
  if(/data-a="fixResult"/.test(h)||/>Empate</.test(h))throw new Error('a revisao nao define vencedor: o placar define (D-198)');
  const i=m.events.findIndex(e=>e.type==='goal'),g=m.events[i];
  A.golPick({dataset:{id:m.id,i:String(i)}});
  if(!ESC||!/Corrigir gol/.test(els['#sheet'].innerHTML))throw new Error('o gol nao abriu no rascunho');
  const em=escalaEm(l,ESC.m,g.t,g.side);
  const novo=em.find(id=>id!==g.pid);if(!novo)throw new Error('sem outro autor possivel');
  const antes=P(l,novo).goals,antesDe=(g.pid&&P(l,g.pid))?P(l,g.pid).goals:null;
  A.ngSet({dataset:{k:'pid',v:novo}});A.ngOk({dataset:{id:m.id}});
  if(m.goals[0].pid===novo||ESC.mud.length!==1)throw new Error('a correcao devia ficar no rascunho');
  A.escSalvar({dataset:{id:m.id}});
  if(m.goals.find(x=>x.t===g.t).pid!==novo)throw new Error('autor nao mudou');
  if(P(l,novo).goals!==antes+1)throw new Error('o gol nao foi recontado para o novo autor');
  if(antesDe!==null&&P(l,g.pid).goals!==antesDe-1)throw new Error('o autor antigo continuou com o gol');
  if(!l.log.some(e=>e.a==='esc'&&/autor/.test(e.txt||'')))throw new Error('correcao de autor sem registro no log');
});
step('revisao: adicionar e apagar gol reconta placar e resultado (D-198)',()=>{
  const l=L(),m=[...l.matches].reverse().find(x=>podeCorrigirEsc(x)&&x.result!=='draw');
  if(!m)return;
  const sc0=m.score.slice(),perde=m.result===0?1:0,elos=()=>l.players.map(p=>p.L.elo).join(',');
  A.editEsc({dataset:{id:m.id}});
  if(!/Corrigir partida/.test(els['#sheet'].innerHTML)||!/＋ gol/.test(els['#sheet'].innerHTML))throw new Error('tela de correcao sem "+ gol"');
  /* gol contra do lado que venceu conta para o outro lado */
  A.novoGol({dataset:{id:m.id}});
  A.ngSet({dataset:{k:'side',v:String(perde)}});
  A.ngSet({dataset:{k:'own',v:'1'}});
  const t=tDoMinuto(ESC.m,ESC.ng.min),contra=escalaEm(l,ESC.m,t,m.result)[0];
  if(!contra)throw new Error('ninguem em quadra para o gol contra');
  A.ngSet({dataset:{k:'pid',v:contra}});
  A.ngOk({dataset:{id:m.id}});
  const d=ESC.m;
  if(d.score[perde]!==sc0[perde]+1||d.score[m.result]!==sc0[m.result])throw new Error('o placar do rascunho nao recontou o gol novo');
  if(d.result!==stintResult(d.score))throw new Error('o resultado do rascunho nao segue o placar');
  const gNovo=d.goals.find(g=>g.own&&g.pid===contra);
  if(!gNovo||gNovo.side!==perde)throw new Error('o gol contra nao ficou do lado certo');
  if(JSON.stringify(m.score)!==JSON.stringify(sc0))throw new Error('a partida real mudou antes do Salvar');
  /* apagar um gol de quem venceu */
  const iV=d.events.findIndex(e=>e.type==='goal'&&e.side===m.result);
  A.golPick({dataset:{id:m.id,i:String(iV)}});
  if(!/Apagar este gol/.test(els['#sheet'].innerHTML))throw new Error('gol existente sem botao de apagar');
  A.ngDel({dataset:{id:m.id,i:String(iV)}});
  if(d.score[m.result]!==sc0[m.result]-1||ESC.mud.length!==2)throw new Error('apagar o gol nao recontou o placar');
  const salvo=d.result,antesElo=elos();
  A.escSalvar({dataset:{id:m.id}});
  if(m.result!==salvo||m.result!==stintResult(m.score))throw new Error('o resultado salvo nao e o do placar');
  if(m.goals.length!==m.events.filter(e=>e.type==='goal').length)throw new Error('m.goals nao bate com os eventos de gol');
  if(matchStints(l,m).reduce((a,st)=>a+st.score[0]+st.score[1],0)!==m.score[0]+m.score[1])throw new Error('os trechos nao somam o placar');
  if(elos()===antesElo)throw new Error('mudar o resultado devia mexer no nivel');
  rebuildAll(l);if(elos()!==l.players.map(p=>p.L.elo).join(','))throw new Error('o nivel nao bate com o recalculo do zero');
});
step('numeros: abas jogador/racha e listas compactas',()=>{
  A.statsTab({dataset:{v:'racha'}});
  const h=els['#app'].innerHTML;
  if(!/Mais tempo em quadra/.test(h)||!/Gols por hora/.test(h))throw new Error('aba racha sem rankings novos');
  /* D-145: taxa, nao total — sem Artilharia nem Mais vitorias na temporada; piso "min. N de M rachas" escrito */
  if(/>Artilharia</.test(h)||/Mais vitórias/.test(h))throw new Error('ranking de total (gols, vitorias) nao cabe na temporada (D-145)');
  if(!/mín\. \d+ de \d+ rachas?/.test(h))throw new Error('faltou o piso "min. N de M rachas" nos rankings');
  if(/Duelos —/.test(h))throw new Error('duelos nao deveriam estar na aba racha');
  A.rkSheet({dataset:{k:'pres'}});closeSheet();
  A.statsTab({dataset:{v:'jogador'}});
  /* a ficha abre na funcao que a pessoa mais jogou (D-135): num jogador de
     linha, duelos e minutos; num goleiro, a leitura do gol                */
  const l0=L(),JL0=statsLiga(l0,'sempre','L').J;
  const soLinha=l0.players.find(p=>JL0[p.id]&&JL0[p.id].jogos&&!JL0[p.id].minGk);
  if(soLinha)A.setStatsWho({dataset:{id:soLinha.id}});
  const h2=els['#app'].innerHTML;
  if(!/Duelos —/.test(h2)||!/minutos/.test(h2))throw new Error('aba jogador sem duelos/minutos');
});
step('numeros: trocar de jogador',()=>{A.statsWho();A.setStatsWho({dataset:{id:L().players[3].id}})});
step('duelos e parcerias batem com o historico',()=>{
  const l=L(),who=statsWhoId(l),SL=statsLiga(l,'sempre');
  const rivais=Object.keys(SL.DU[who]||{});
  if(!rivais.length)throw new Error('ninguem enfrentou ninguem');
  const r=rivais[0],d=SL.DU[who][r];
  if(d.n!==d.v+d.e+d.d)throw new Error('V/E/D nao soma o total de confrontos');
  if(encontros(l,who,r,'sempre',false).length!==d.n)throw new Error('historico do duelo nao bate com o total');
  A.duelo({dataset:{id:r,m:'0'}});
  const mates=Object.keys(SL.PA[who]||{});
  if(mates.length)A.duelo({dataset:{id:mates[0],m:'1'}});
});
step('aba historico',()=>{S.ui.tab='hist';render()});
step('historico agrupa por racha e marca os que sao seus',()=>{
  const l=L(),eu=euId(l);
  if(!eu)throw new Error('ninguem assumiu perfil neste aparelho');
  const jogou=l.matches.filter(m=>ladoNaPartida(l,m,eu)!==null).length;
  const lista=viewHist(l);
  if(lista.indexOf('rachaRow')<0)throw new Error('a aba jogos devia listar rachas, nao partidas');
  if(lista.indexOf('data-a="contest"')>=0)throw new Error('partida solta nao aparece antes de abrir o racha');
  if(jogou&&lista.indexOf('VOCÊ')<0)throw new Error('nao marcou os rachas do dono do perfil');
  A.histMine({dataset:{v:'1'}});render();
  A.histMine({dataset:{v:'0'}});render();
});
step('abrir um racha mostra as partidas dele',()=>{
  const l=L(),sid=l.matches[l.matches.length-1].sessionId||('avulso-'+new Date(l.matches[l.matches.length-1].ts).toDateString());
  A.histRacha({dataset:{id:sid}});
  const dentro=viewHist(l);
  if(dentro.indexOf('data-a="contest"')<0)throw new Error('nao abriu as partidas do racha');
  if(dentro.indexOf('Todos os rachas')<0)throw new Error('faltou o caminho de volta');
  /* ate o 5v5 a partida e identificada por quem jogou; acima disso, pelo nome do time */
  const fmt=l.cfg.format,m0=l.matches[l.matches.length-1];
  const pri=esc(nomesCurtos(l,(m0.startLineups||m0.lineups)[0]).join(', '));
  l.cfg.format=5;
  if(viewHist(l).indexOf(pri)<0)throw new Error('no 5v5 o historico devia mostrar quem jogou');
  l.cfg.format=11;
  if(viewHist(l).indexOf(pri)>=0)throw new Error('acima do 5v5 a lista de nomes nao cabe no historico');
  if(viewHist(l).indexOf(esc(m0.names[0]))<0)throw new Error('sem a lista, o historico precisa do nome do time');
  l.cfg.format=fmt;
  A.histRacha({dataset:{id:''}});
  if(viewHist(l).indexOf('rachaRow')<0)throw new Error('nao voltou para a lista de rachas');
});
step('contestar partida',()=>A.contest({dataset:{id:L().matches[0].id}}));
step('revisar partida mostra a partida inteira',()=>{
  const l=L(),m=l.matches[0];
  A.review({dataset:{id:m.id}});
  const h=els['#sheet'].innerHTML;
  if(!/Linha do tempo/.test(h))throw new Error('revisao sem linha do tempo');
  if(!/Trechos/.test(h)||!/Efeito no nível/.test(h))throw new Error('revisao sem trechos ou efeito no nivel');
  if(h.indexOf(m.names[0])<0||h.indexOf(m.names[1])<0)throw new Error('revisao sem os dois times');
  /* quem esteve em quadra tem que aparecer, mesmo sem gol */
  const em=new Set();matchStints(l,m).forEach(st=>[0,1].forEach(sd=>(st.lineups[sd]||[]).forEach(id=>em.add(id))));
  const ficha=fichaPartida(l,m);
  if(ficha.length!==em.size)throw new Error('a ficha nao lista todo mundo que jogou ('+ficha.length+' de '+em.size+')');
  [...em].forEach(id=>{if(h.indexOf(esc(nameOf(l,id)))<0)throw new Error('quem jogou nao aparece na revisao: '+nameOf(l,id))});
  /* trechos e nivel abrem sob demanda */
  if(/conta 100%|descartado/.test(h))throw new Error('trechos deveriam comecar fechados');
  A.revSec({dataset:{k:'trechos',id:m.id}});
  if(!/conta |descartado/.test(els['#sheet'].innerHTML))throw new Error('trechos nao abriram');
  A.revSec({dataset:{k:'nivel',id:m.id}});
  if(!/Efeito no nível/.test(els['#sheet'].innerHTML))throw new Error('efeito no nivel nao abriu');
  /* D-118: quem fez linha E gol na mesma partida aparece duas vezes no efeito no nivel, uma por papel,
     e o Δ de cada uma soma o total. Partida sintetica de dois trechos (a partida do smoke dura ms e vira um trecho so). */
  {
    const [a,b,c,d]=l.players.slice(0,4).map(p=>p.id);
    const st=(gks,score,result,ended)=>({from:0,to:1,dur:300000,w:.5,counted:true,lineups:[[a,b],[c,d]],gks,score,result,ended});
    const dois={id:'dois',ts:Date.now(),names:['X','Y'],teamIdx:[0,1],mode:'curtas',lineups:[[a,b],[c,d]],startLineups:[[a,b],[c,d]],gks:[b,c],
      stints:[st([a,c],[1,0],0,'troca'),st([b,c],[0,1],1,'apito')],goals:[],events:[],disputes:[],voided:false};
    applyMatch(l,dois);
    try{
      if(!dois.papel[a]||!dois.papel[a].L||!dois.papel[a].G)throw new Error('quem fez gol e linha deveria ter um Δ por papel');
      if(dois.papel[a].L.d+dois.papel[a].G.d!==dois.deltas[a])throw new Error('a soma dos papeis nao bate com o total');
      const h2=revNivel(l,dois),n=h2.split(esc(nameOf(l,a))).length-1;
      if(n!==2||!/no gol/.test(h2))throw new Error('quem fez linha e gol deveria ter uma linha por papel no efeito no nivel (achou '+n+')');
      if(![a,b,c,d].every(id=>typeof dois.pre[id]==='number'))throw new Error('titular sem Elo de largada');
    }finally{rebuildAll(l)}                          // a partida sintetica nao entra no historico: desfaz o efeito dela
  }
  A.revSec({dataset:{k:'tempo',id:m.id}});
  if(/toque para corrigir o gol/.test(els['#sheet'].innerHTML))throw new Error('linha do tempo nao fechou');
  A.revSec({dataset:{k:'tempo',id:m.id}});
});
step('ficha da partida conta tempo e gols de quem jogou',()=>{
  const l=L(),m=[...l.matches].reverse().find(x=>(x.events||[]).some(e=>e.type==='sub'))||l.matches[0];
  const ficha=fichaPartida(l,m);
  const gols=ficha.reduce((a,j)=>a+j.gols+j.contra,0);
  const comDono=(m.goals||[]).filter(g=>g.pid).length;
  if(gols!==comDono)throw new Error('gols com autor na ficha ('+gols+') nao batem com a partida ('+comDono+')');
  ficha.forEach(j=>{if(j.min<0||j.trechos<1)throw new Error('tempo em quadra invalido para '+nameOf(l,j.pid))});
  /* numero solto na ponta da linha nao volta: o +/- tem lugar proprio nos rankings.
     (o delta de nivel continua valendo — ele mora na secao "Efeito no nivel") */
  A.review({dataset:{id:m.id}});
  const quemJogou=els['#sheet'].innerHTML.split('Linha do tempo')[0];
  if(/class="val/.test(quemJogou))throw new Error('voltou numero sem rotulo na ficha de quem jogou');
});
step('anular partida',()=>A.voidMatch({dataset:{id:L().matches[0].id}}));
step('reativar partida',()=>A.voidMatch({dataset:{id:L().matches[0].id}}));
step('sequencia: empate zera as vitorias seguidas; derrotas seguidas contam a parte (D-202)',()=>{
  const l=L(),ids=ativos(l).map(p=>p.id),ini=Date.now()-86400000*3;
  /* uma pessoa nova, sem historico: o que ela tem e so esta serie */
  const eu='seqp';l.players.push({id:eu,name:'Seq Teste',gk:false,role:'jogador'});
  const A0=[eu].concat(ids.slice(0,4)),B0=ids.slice(5,10);
  const feitas=[];
  /* V E V V V D D D — sem o empate zerar, viraria 4V; com ele, 3V e 3D */
  'VEVVVDDD'.split('').forEach((r,i)=>{
    const t0=ini+i*600000,sc=r==='V'?[1,0]:r==='D'?[0,1]:[0,0];
    const m={id:'seq'+i,ts:t0+300000,startedAt:t0,endedAt:t0+300000,sessionId:'sess-seq',mode:'curtas',names:['A','B'],teamIdx:[0,1],
      startLineups:[A0.slice(),B0.slice()],startGks:[A0[4],B0[4]],lineups:[A0.slice(),B0.slice()],gks:[A0[4],B0[4]],
      events:[],goals:[],score:sc,result:stintResult(sc),disputes:[],voided:false,
      stints:[{from:t0,to:t0+300000,dur:300000,w:1,counted:true,lineups:[A0.slice(),B0.slice()],gks:[A0[4],B0[4]],score:sc,result:stintResult(sc),ended:'apito'}]};
    l.matches.push(m);feitas.push(m.id)});
  rebuildAll(l);
  try{
    const x=statsLiga(l,'sempre').J[eu];
    if(x.best!==3)throw new Error('maior sequencia de vitorias deveria ser 3 (o empate zera), deu '+x.best);
    if(x.seq!==0||x.seqD!==3||x.bestD!==3)throw new Error('sequencia de derrotas errada: seq '+x.seq+' seqD '+x.seqD+' bestD '+x.bestD);
    const ui0=JSON.stringify(S.ui);
    S.ui.tab='stats';S.ui.statsTab='jogador';S.ui.statsPer='sempre';S.ui.statsWho=eu;render();   // "trocar jogador": a ficha da pessoa nova
    const h=els['#app'].innerHTML;
    S.ui=JSON.parse(ui0);
    if(!/3D seguidas agora/.test(h)||!/melhor sequência: 3V/.test(h)||!/pior sequência: 3D/.test(h))throw new Error('a ficha nao mostra as sequencias de vitoria e de derrota');
    /* acima do esperado na ficha (D-203): so com as patentes abertas */
    if(vePat(l)&&!/aproveitamento esperado/.test(h))throw new Error('a ficha nao mostra o acima/abaixo do esperado');
    /* ranking Pior sequencia nos gerais do racha */
    const st=statsLiga(l,'sempre'),rk=listasRk(st.J,st.PA,()=>0,1,l).seqD;
    if(!rk.length||rk[0].pid!==eu&&!rk.some(x=>x.pid===eu&&x.bestD===3))throw new Error('a lista da pior sequencia nao tem a pessoa com 3D');
    /* recorde absoluto nao tem piso de rachas (D-238): com o piso la em cima, a pessoa continua nas sequencias */
    {const R=listasRk(st.J,st.PA,()=>0,9999,l);
     if(!R.seqD.some(x=>x.pid===eu)||!R.seq.some(x=>x.pid===eu))throw new Error('sequencias nao podem ter piso de rachas');
     if(R.pct.some(x=>x.pid===eu))throw new Error('taxa (aproveitamento) continua com piso');}
    S.ui.tab='stats';S.ui.statsTab='racha';S.ui.statsPer='sempre';render();
    const hr=els['#app'].innerHTML;S.ui=JSON.parse(ui0);
    if(!/Pior sequência/.test(hr))throw new Error('os gerais do racha nao tem o ranking Pior sequencia');
    if(vePat(l)&&hr.indexOf('Rendeu acima do esperado')>hr.indexOf('Maior aproveitamento'))throw new Error('rendeu acima do esperado deveria abrir os rankings (D-203)');
  }finally{l.matches=l.matches.filter(m=>!feitas.includes(m.id));l.players=l.players.filter(p=>p.id!==eu);rebuildAll(l)}
});
step('craque do periodo em destaque no topo da aba Racha, 2o e 3o numa linha, empate traz todos (D-210, D-212)',()=>{
  const l=L(),ui0=JSON.stringify(S.ui);
  try{
    const ult=ultimoRachaId(l),ano=ANO(l.matches.filter(m=>!m.voided).sort((a,b)=>b.ts-a.ts)[0].ts);
    S.ui.tab='stats';S.ui.statsTab='racha';S.ui.statsPer='racha';S.ui.statsRacha=ult;render();
    let h=els['#app'].innerHTML;
    if(!/Craques? do racha/.test(h))throw new Error('o racha nao mostra o craque em destaque');
    const dq=destaquesPer(l,'racha:'+ult);
    if(dq.craque&&h.indexOf('Craque')<h.indexOf('presentes<'))throw new Error('os numeros gerais vem antes do craque (D-213)');
    if(dq.craque&&h.indexOf(esc(nameOf(l,dq.craque.lista[0].pid).split(' ').slice(0,2).join(' ')))>h.indexOf('Destaques do racha'))throw new Error('o craque do racha devia vir antes dos destaques');
    S.ui.statsPer='ano';S.ui.statsAno=ano;render();h=els['#app'].innerHTML;
    if(!/Craques? do ano/.test(h))throw new Error('o ano nao mostra o craque em destaque');
    if(/Craque/.test(h)&&!/M4 17.5L3 7.5/.test(h))throw new Error('o craque devia vir com a coroa');
    S.ui.statsPer='sempre';render();
    if(/Craques? de/.test(els['#app'].innerHTML))throw new Error('Sempre nao tem card de craque');
    /* empate: os dois aparecem */
    const J={a:{pid:'a',jogos:5,nR:1,v:3,e:0,d:2,over:1,gols:2,golsGk:0},b:{pid:'b',jogos:5,nR:1,v:3,e:0,d:2,over:1,gols:2,golsGk:0},c:{pid:'c',jogos:5,nR:1,v:1,e:0,d:4,over:-1,gols:1,golsGk:0}};
    const t=destaquesPer(l,'racha:'+ult,J);
    if(t.craque.lista.length!==2||t.art.lista.length!==2)throw new Error('empate devia trazer os dois: '+JSON.stringify(t));
  }finally{S.ui=JSON.parse(ui0)}
});
step('leao de fim do racha: so as partidas em que quem comeca ja tem 50+ min nas pernas contam (D-208)',()=>{
  const l=L(),ids=ativos(l).map(p=>p.id),ini=Date.now()-86400000*2;
  const eu='leaop';l.players.push({id:eu,name:'Leao Teste',gk:false,role:'jogador'});
  const A0=[eu].concat(ids.slice(0,4)),B0=ids.slice(5,10);
  const feitas=[];
  /* 12 partidas de 10 min num racha, todo mundo em quadra sempre: antes da 7ª
     cada um tem 60 min nas pernas (>50) — as 6 ultimas sao o fim. So marca
     nas 6 do fim, 1 gol em cada                                            */
  'DDDDDDVVVVVV'.split('').forEach((r,i)=>{
    const t0=ini+i*600000,sc=r==='V'?[2,0]:[1,2];
    /* eu so marca no fim; A0[1] marca em todas — gol por gol o mesmo volume no fim, mas ele nao cresce */
    const goals=r==='V'?[{pid:eu,side:0,t:t0+60000},{pid:A0[1],side:0,t:t0+120000}]:[{pid:A0[1],side:0,t:t0+60000},{pid:B0[0],side:1,t:t0+90000},{pid:B0[1],side:1,t:t0+120000}];
    const m={id:'leao'+i,ts:t0+300000,startedAt:t0,endedAt:t0+600000,sessionId:'sess-leao',mode:'curtas',names:['A','B'],teamIdx:[0,1],
      startLineups:[A0.slice(),B0.slice()],startGks:[A0[4],B0[4]],lineups:[A0.slice(),B0.slice()],gks:[A0[4],B0[4]],
      events:[],goals,score:sc,result:stintResult(sc),disputes:[],voided:false,
      stints:[{from:t0,to:t0+600000,dur:600000,w:1,counted:true,lineups:[A0.slice(),B0.slice()],gks:[A0[4],B0[4]],score:sc,result:stintResult(sc),ended:'apito'}]};
    l.matches.push(m);feitas.push(m.id)});
  rebuildAll(l);
  try{
    const fim=fimDoRacha(l);
    if(!fim.has('leao11')||!fim.has('leao6')||fim.has('leao5')||fim.has('leao4'))throw new Error('o fim sao as partidas que comecam com mais de 50 min nas pernas (da 7ª em diante)');
    const x=statsLiga(l,'sempre').J[eu];
    if(x.fim.gols!==6||x.fim.minL!==3600000)throw new Error('gols e minutos de linha no fim errados: '+JSON.stringify(x.fim));
    if(x.jogos!==12||x.gols!==6||restoDe(x).minL!==3600000||restoDe(x).gols!==0)throw new Error('o resto do racha e o que nao e fim: 60 min sem gol');
    const st=statsLiga(l,'sempre'),R=listasRk(st.J,st.PA,y=>y.min-y.minGk,1,l);
    /* eu: 6/h no fim, 0/h no resto → +6. O companheiro A0[1] fez 1 em cada partida (6/h no fim, 6/h no resto → 0): nao e leao */
    if(!R.leao.length||R.leao[0].pid!==eu||Math.abs(leaoDif(R.leao[0])-6)>1e-9)throw new Error('leao: quem so faz no fim (6/h no fim, 0 no resto) deveria abrir a lista com +6');
    const par=R.leao.find(y=>y.pid===A0[1]);if(!par||leaoDif(par)>1e-9)throw new Error('quem faz gol o racha inteiro aparece, mas com 0');
    const zero=R.leao.find(y=>y.pid===B0[1]);if(!zero||!(leaoDif(zero)<0))throw new Error('quem so fez gol no resto aparece negativo (sem piso de gol no fim)');
    if(!R.leao[0].fim||statsLiga(l,'sempre').J[A0[1]].fim.gols!==6)throw new Error('o companheiro devia ter 6 gols no fim');
    const ui0=JSON.stringify(S.ui);
    S.ui.tab='stats';S.ui.statsTab='racha';S.ui.statsPer='sempre';render();
    let h=els['#app'].innerHTML;
    if(!/Leão de fim do racha/.test(h))throw new Error('os gerais do racha nao tem o Leao de fim do racha');
    S.ui.statsPer='racha';S.ui.statsRacha='sess-leao';render();h=els['#app'].innerHTML;
    /* a dica mora na folha quando ha "Ver todos" (D-112); a lista abre com quem fez os 6 do fim */
    if(!/Leão de fim do racha[\s\S]{0,600}Leao Teste/.test(h))throw new Error('o racha aberto nao tem o leao do fim daquele racha com a pessoa no topo');
    if(!RK.rleao||!/gols por hora nas 6 partidas com 50\+ min nas pernas − no resto/.test(RK.rleao.hint))throw new Error('a dica do leao do racha diz quantas partidas sao o fim');
    S.ui.statsTab='jogador';S.ui.statsPer='sempre';S.ui.statsWho=eu;render();h=els['#app'].innerHTML;
    if(!/fim do racha/.test(h))throw new Error('a ficha nao tem a posicao no ranking do fim do racha');
    S.ui=JSON.parse(ui0);
  }finally{l.matches=l.matches.filter(m=>!feitas.includes(m.id));l.players=l.players.filter(p=>p.id!==eu);rebuildAll(l)}
});
step('stats: a aba Jogador fala do nivel — hoje, melhor/calibrando, e o que andou no periodo (D-188)',()=>{
  const l=L(),eu=euId(l)||(l.players.find(x=>x.L.games>0)||l.players[0]).id,p=P(l,eu);
  const vis0=l.cfg.rankVisibility,who0=S.ui.statsWho,tab0=S.ui.tab;
  l.cfg.rankVisibility='todos';S.ui.tab='stats';S.ui.statsTab='jogador';S.ui.statsPer='sempre';S.ui.statsWho=eu;render();
  let h=els['#app'].innerHTML;
  if(!/class="lvtl"|nível n[ao] [a-z]+: calibrando/.test(h))throw new Error('a aba Jogador não fala do nível');
  const pap=papelJogador(l,'sempre',eu);
  if(temPatente(l,p,pap)&&!/class="lvtl"/.test(h))throw new Error('sem a linha do tempo do nível');
  if(temPatente(l,p,pap)&&(h.match(/class="node /g)||[]).length!==4)throw new Error('a linha do tempo tem sempre 4 marcos (D-191)');
  S.ui.statsPer='mes';render();if(/class="lvtl"/.test(els['#app'].innerHTML))throw new Error('no mês não há linha do tempo (D-191)');S.ui.statsPer='sempre';render();
  if(temPatente(l,p,pap)&&!/Entrada|Início/.test(h))throw new Error('a linha do tempo devia começar na entrada');
  if(temPatente(l,p,pap)&&!/divis(ão|ões) no período|sem mudança no período/.test(h))throw new Error('o título não diz o que o nível fez no período');
  if(!temPatente(l,p,pap)&&!/calibrando · /.test(h))throw new Error('sem nível: devia dizer calibrando');
  if(/1[0-9]{3}/.test((h.match(/class="lvtl"[\s\S]{0,1500}/)||[''])[0].replace(/<[^>]+>/g,'').replace(/\d\d\/\d\d\/\d\d/g,'')))throw new Error('número de Elo vazou no bloco de nível');
  /* nivelApos: antes da primeira mudança registrada é o "de onde" dela; sem mudança é o nível de hoje */
  const mv=[...l.matches].filter(m=>!m.voided&&(m.moves||[]).length).sort((a,b)=>a.ts-b.ts)[0];
  if(mv){const x=mv.moves[0];if(nivelApos(l,x.pid,x.role||'L',mv.ts-1)!==x.from)throw new Error('nivelApos antes da mudança devia ser o "de onde"')}
  if(nivelApos(l,eu,'L',Date.now()+1)!==p.L.rank)throw new Error('nivelApos depois de tudo devia ser o nível de hoje');
  const adm=l.players.filter(q=>q.role==='admin');l.cfg.rankVisibility='admin';adm.forEach(q=>q.role='jogador');
  const me0=S.me.name;S.me.name='ninguem_'+Date.now();render();h=els['#app'].innerHTML;
  if(/lvtl|lvnota/.test(h))throw new Error('com as patentes fechadas o bloco de nível some');
  S.me.name=me0;adm.forEach(q=>q.role='admin');l.cfg.rankVisibility=vis0;S.ui.statsWho=who0;
  S.ui.tab='cfg';render();h=els['#app'].innerHTML;
  if(souAdmin(l)&&(!/class="sw on" data-a="toggleCfg"|class="sw " data-a="toggleCfg"/.test(h)||!/class="cfgn"/.test(h)))throw new Error('ajustes em linhas: interruptor e campo curto (D-189)');
  S.ui.tab=tab0;render();
});
step('aba ajustes',()=>{S.ui.tab='cfg';render()});
step('partida unica nao aceita 3 times',()=>{setMatchMode('unica');const antes=L().live.teams.length;A.nteams({dataset:{v:'3'}});if(L().live.teams.length!==antes)throw new Error('mexeu nos times na partida unica');L().live.stage='times';setMatchMode('unica');if(L().live.teams.length!==2)throw new Error('ao montar times na partida unica deveria dar 2, deu '+L().live.teams.length);setMatchMode('curtas');L().live.stage='jogo';});
step('estabilidade nao e mais opcao da liga',()=>{
  if(A.setStab)throw new Error('setStab ainda existe');
  if(L().cfg.stability!==undefined)throw new Error('cfg.stability ainda existe');
  if(L().cfg.rankMargin!==RANK_MARGIN||L().cfg.protectMatches!==PROTECT)throw new Error('margem/protecao fora do padrao fixo');
});
step('alternar contestacao',()=>A.toggleDispute());
step('ranking de goleiro',()=>{S.ui.tab='ranking';A.rankRole({dataset:{v:'G'}});render();
  const l=L(),novoGk=mkPlayer(l,'Luva Nova',null,true);l.players.push(novoGk);
  if(viewEscada(l).indexOf('Luva Nova')<0)throw new Error('quem costuma ir ao gol e ainda nao pegou devia aparecer na escada de goleiro, em "sem nivel ainda"');
  A.rankRole({dataset:{v:'L'}});
  if(viewEscada(l).indexOf('Luva Nova')>=0)throw new Error('goleiro que nunca jogou na linha nao devia aparecer na escada de linha');
  l.players.pop()});
step('patentes so para o admin',()=>{
  A.setVis({dataset:{v:'admin'}});S.ui.tab='ranking';render();
  A.setVis({dataset:{v:'todos'}});render();
});
step('evitar repetir dupla pode ser desligado',()=>{S.ui.tab='cfg';A.toggleCfg({dataset:{k:'avoidRepeat'}});A.toggleCfg({dataset:{k:'avoidRepeat'}})});
step('voltar para o racha',()=>{S.ui.tab='racha';render()});
step('encerrar racha',()=>A.endRacha());
step('resumo do fim: Compartilhar leva o mesmo resumo em texto (D-215)',()=>{
  const h=$('#sheet').innerHTML;
  if(!/Racha encerrado/.test(h)||!/data-a="resumoShare"/.test(h))throw new Error('resumo sem Compartilhar');
  if(!RESUMO_TXT.includes(L().name)||!/partida/.test(RESUMO_TXT)||!/Times/.test(RESUMO_TXT))throw new Error('texto do resumo incompleto: '+RESUMO_TXT);
  if(/<|undefined|NaN/.test(RESUMO_TXT))throw new Error('texto do resumo com lixo: '+RESUMO_TXT);
  if(/Subiu|Caiu|→/.test(RESUMO_TXT))throw new Error('quem subiu/caiu nao vai para o texto compartilhado (D-220)');
  if(/Artilheir/.test(h)||/Artilheir/.test(RESUMO_TXT))throw new Error('o resumo nao destaca artilheiro (D-221)');
  /* linhas curtas para o WhatsApp (D-222): nenhuma passa de 40 caracteres */
  {const longa=RESUMO_TXT.split(String.fromCharCode(10)).find(x=>[...x.replace(/\*/g,'')].length>40);
   if(longa)throw new Error('linha longa demais no texto compartilhado: '+longa)}
});
step('resumo de um racha que ja passou: pela aba Jogos, com Compartilhar e o craque (D-219)',()=>{
  const l=L(),sess=l.sessions[l.sessions.length-1],txt0=RESUMO_TXT;closeSheet();
  S.ui.tab='hist';S.ui.histRacha=sess.id;render();
  if(!els['#app'].innerHTML.includes('data-a="resumoPassado"'))throw new Error('racha passado sem "Resumo do racha"');
  RESUMO_TXT='';A.resumoPassado({dataset:{id:sess.id}});const h=$('#sheet').innerHTML;
  if(!/Racha de /.test(h)||/Racha encerrado/.test(h))throw new Error('titulo do resumo passado devia ser a data');
  if(!/data-a="resumoShare"/.test(h))throw new Error('resumo passado sem Compartilhar');
  if(!/class="card dest"/.test(h)||!/Craque/.test(RESUMO_TXT))throw new Error('resumo sem o craque do racha');
  if(RESUMO_TXT.split('\n').slice(1).join()!==txt0.split('\n').slice(1).join())throw new Error('o texto do resumo passado difere do resumo do fim');
  closeSheet();S.ui.histRacha=null;S.ui.tab='racha';render();
});
step('sem grafico de gols por racha no mes (D-224)',()=>{
  S.ui.tab='stats';S.ui.statsTab='racha';S.ui.statsPer='mes';render();
  if(/Gols por racha/.test(els['#app'].innerHTML))throw new Error('o grafico de gols por racha devia ter saido');
  S.ui.tab='racha';render();
});
step('quantos jogaram: tiles do periodo, linhas do racha a racha e aba Jogos (D-223)',()=>{
  const l=L(),ms=l.matches.filter(m=>!m.voided),n=jogadoresDe(l,ms);
  if(!n)throw new Error('jogadoresDe nao contou ninguem');
  const ids=new Set();ms.forEach(m=>(m.lineups||[[],[]]).forEach(ld=>ld.forEach(id=>ids.add(id))));
  if(n<ids.size)throw new Error('jogadoresDe contou menos que as escalacoes: '+n+' < '+ids.size);
  S.ui.tab='stats';S.ui.statsTab='racha';S.ui.statsPer='sempre';render();let h=els['#app'].innerHTML;
  if(!h.includes('<b class="num">'+n+'</b><span>jogador'))throw new Error('tile de jogadores do periodo');
  if(!/jogadores por racha/.test(h))throw new Error('tile de jogadores por racha');
  S.ui.tab='hist';S.ui.histRacha=null;render();h=els['#app'].innerHTML;
  if(!/\d+ jogador/.test(h))throw new Error('linha do racha na aba Jogos sem jogadores');
  S.ui.tab='racha';render();
});
step('sessao guarda presenca desde o comeco e os times como montados',()=>{
  const l=L(),sess=l.sessions[l.sessions.length-1];
  if(!sess)throw new Error('sessao nao gravada');
  if(saiuNoMeio&&!sess.presentIds.includes(saiuNoMeio))throw new Error('quem foi embora no meio sumiu da presenca do racha');
  if(!Array.isArray(sess.teams)||!sess.teams.length)throw new Error('sessao sem os times do racha');
  if(!sess.teams.every(t=>t.name&&Array.isArray(t.ids)&&t.ids.length))throw new Error('time gravado sem nome ou sem escalacao');
});
step('numeros: presentes do ultimo racha contam quem saiu no meio',()=>{
  S.ui.tab='stats';A.statsTab({dataset:{v:'racha'}});A.statsPer({dataset:{v:'racha'}});
  const l=L(),sess=l.sessions[l.sessions.length-1];
  const J=statsLiga(l,'racha:'+sess.id).J;
  const esperado=new Set([...sess.presentIds,...Object.keys(J)]).size;
  if(!new RegExp('<b class="num">'+esperado+'</b><span>presentes</span>').test(els['#app'].innerHTML))
    throw new Error('tile de presentes nao mostra '+esperado);
});
step('numeros: as setas andam para o racha anterior e "Ultimo" volta ao mais novo (D-142)',()=>{
  const l=L();
  /* um racha ANTERIOR de mentira: copia da ultima partida, noutra sessao, uma semana antes */
  const ult=l.matches[l.matches.length-1],velha=JSON.parse(JSON.stringify(ult));
  velha.id='r-antigo-m';velha.sessionId='r-antigo';velha.ts=ult.ts-7*86400000;
  if(velha.startedAt)velha.startedAt-=7*86400000;if(velha.endedAt)velha.endedAt-=7*86400000;
  (velha.events||[]).forEach(e=>{if(e.t)e.t-=7*86400000});(velha.goals||[]).forEach(g=>{if(g.t)g.t-=7*86400000});
  delete velha.deltas;delete velha.moves;delete velha.over;
  l.matches.push(velha);rebuildAll(l);
  const ids=idsRachas(l);
  if(ids.length<2||ids[1]!=='r-antigo')throw new Error('o racha antigo devia vir logo depois do mais novo: '+ids.join(','));
  const limpa=()=>{l.matches=l.matches.filter(x=>x.id!=='r-antigo-m');S.ui.statsRacha=null;rebuildAll(l)};
  try{
  A.statsRacha({dataset:{id:ids[1]}});
  if(statsPeriodo(l)!=='racha:'+ids[1])throw new Error('periodo nao virou o racha anterior');
  if(!/data-a="statsRacha" data-id="[^"]+"/.test(els['#app'].innerHTML))throw new Error('setas de racha nao renderizaram');
  if(!/Rendeu acima do esperado|Quem mais ganhou/.test(els['#app'].innerHTML))throw new Error('destaques do racha anterior nao apareceram');
  A.statsPer({dataset:{v:'racha'}});
  if(statsPeriodo(l)!=='racha:'+ids[0])throw new Error('"Ultimo" nao voltou ao racha mais novo');
  /* da aba Jogos: o botao Destaques leva ao mesmo lugar */
  S.ui.tab='hist';A.histRacha({dataset:{id:ids[1]}});
  if(els['#app'].innerHTML.indexOf('Destaques do racha')<0)throw new Error('botao Destaques nao apareceu no racha aberto');
  A.statsRacha({dataset:{id:ids[1],tab:'racha'}});
  if(S.ui.tab!=='stats'||S.ui.statsTab!=='racha'||statsPeriodo(l)!=='racha:'+ids[1])throw new Error('botao Destaques nao levou aos numeros do racha');
  /* na aba Jogador, a seta troca o racha e a pessoa continua na aba Jogador (D-161) */
  A.statsTab({dataset:{v:'jogador'}});A.statsRacha({dataset:{id:ids[0]}});
  if(S.ui.statsTab!=='jogador'||statsPeriodo(l)!=='racha:'+ids[0])throw new Error('a seta do racha tirou a pessoa da aba Jogador');
  A.statsTab({dataset:{v:'racha'}});
  A.statsPer({dataset:{v:'racha'}});
  }finally{limpa()}
  if(statsPeriodo(l)!=='racha:'+idsRachas(l)[0])throw new Error('depois de limpar, o periodo devia ser o ultimo racha');
});
step('periodo por mes e por ano: setas escolhem outro, o botao volta ao atual, graficos por mes/ano (D-149)',()=>{
  const l=L();S.ui.tab='stats';A.statsTab({dataset:{v:'racha'}});
  /* mês: uma partida velha em janeiro do ano passado dá um segundo mês e um segundo ano para andar */
  /* a copia velha precisa ter o jogador da ficha, senao ele fica com um ano so e o grafico some (o sorteio dos times nem sempre o poe na ultima partida) */
  const quem=statsWhoId(l),ult=[...l.matches].reverse().find(m=>temId(matchFacts(m),quem))||l.matches[l.matches.length-1],velha=JSON.parse(JSON.stringify(ult)),ano0=new Date().getFullYear()-1;
  velha.id='m-velho';velha.sessionId='s-velho';velha.ts=new Date(ano0,0,15,20,0).getTime();
  delete velha.deltas;delete velha.moves;delete velha.over;l.matches.push(velha);rebuildAll(l);
  try{
    A.statsPer({dataset:{v:'mes'}});
    if(statsPeriodo(l)!=='mes:'+MES_ATUAL())throw new Error('"Mês" devia abrir no mês de hoje: '+statsPeriodo(l));
    let h=els['#app'].innerHTML;
    if(!/class="pernav"/.test(h)||!/data-a="statsMes"/.test(h))throw new Error('faltou a navegacao de mes');
    A.statsMes({dataset:{v:ano0+'-01'}});
    if(statsPeriodo(l)!=='mes:'+ano0+'-01')throw new Error('seta nao levou a janeiro do ano passado');
    h=els['#app'].innerHTML;
    if(!/jan\/\d{2}/.test(h))throw new Error('o botao do periodo devia mostrar jan/AA');
    if(!/<span>janeiro de \d{4}<\/span>/.test(h))throw new Error('rotulo do mes escolhido nao apareceu na linha das setas');
    A.statsPer({dataset:{v:'mes'}});
    if(statsPeriodo(l)!=='mes:'+MES_ATUAL())throw new Error('tocar "Mês" de novo devia voltar ao mes de hoje');
    /* ano */
    A.statsPer({dataset:{v:'ano'}});
    if(statsPeriodo(l)!==new Date().getFullYear())throw new Error('"Ano" devia abrir no ano de hoje');
    h=els['#app'].innerHTML;
    if(!/data-a="statsAno"/.test(h))throw new Error('faltou a navegacao de ano');
    if(/Rachas <span/.test(h)||/Gols por racha <span/.test(h))throw new Error('aba racha no ano nao tem mais os graficos por mes (D-158)');
    A.statsAno({dataset:{v:String(ano0)}});
    if(statsPeriodo(l)!==ano0)throw new Error('seta nao levou ao ano passado');
    if(els['#app'].innerHTML.indexOf('>'+ano0+'<')<0)throw new Error('o botao do periodo devia mostrar o ano escolhido');
    A.statsPer({dataset:{v:'ano'}});
    if(statsPeriodo(l)!==new Date().getFullYear())throw new Error('tocar "Ano" de novo devia voltar ao ano de hoje');
    /* sempre: graficos por ano */
    A.statsPer({dataset:{v:'sempre'}});
    if(/Gols por racha <span/.test(els['#app'].innerHTML))throw new Error('"Sempre" nao tem mais os graficos por ano (D-158)');
    /* D-153: o destaque de cada ano, com toque que abre o ano; e o card de níveis com a escada de hoje */
    h=els['#app'].innerHTML;
    if(!/Ano a ano/.test(h)||!/class="grow" data-a="statsAno"/.test(h))throw new Error('"Sempre" sem o ano a ano da liga');
    if(vePat(l)&&(!/class="patbar"/.test(h)||!/Quem mais subiu/.test(h)))throw new Error('"Sempre" sem o card de niveis');
    /* um grupo só é o próprio período: no ano com um mês de partidas o "mês a mês" não aparece */
    A.statsPer({dataset:{v:'ano'}});
    if(/Mês a mês/.test(els['#app'].innerHTML))throw new Error('ano com um mes so nao devia ter o mes a mes');
    /* D-192: um ano só ainda mostra a linha ‹ 2026 › com as duas setas apagadas */
    {const h3=els['#app'].innerHTML,ks=chavesPer(l,'ano');if(ks.length===1&&(!/class="pernav"/.test(h3)||(h3.match(/data-a="statsAno"[^>]*disabled/g)||[]).length!==2))throw new Error('um ano so: a linha do periodo devia aparecer com as setas apagadas')}
    /* tocar num ano da lista abre o ano */
    A.statsPer({dataset:{v:'sempre'}});A.statsAno({dataset:{v:String(ano0)}});
    if(statsPeriodo(l)!==ano0)throw new Error('a linha do ano a ano devia abrir o ano');
    A.statsPer({dataset:{v:'sempre'}});
    /* ficha: ano a ano com grafico */
    A.statsTab({dataset:{v:'jogador'}});
    if(!/Momento.*por ano/.test(els['#app'].innerHTML))throw new Error('ficha em "Sempre" sem o ano a ano (Momento por ano)');   // sem o título "Ano a ano" (D-191)
    /* D-150: o gráfico de momento (gols em barra, % acima do esperado em linha) */
    if(vePat(l)){if(!/class="chart momento"/.test(els['#app'].innerHTML)||!/<polyline points="/.test(els['#app'].innerHTML)){const h2=els['#app'].innerHTML,i=h2.indexOf('Momento');throw new Error('ficha em "Sempre" sem o grafico de momento: '+h2.slice(i,i+400).replace(/</g,'<'))}}
    else if(!/Aproveitamento <span/.test(els['#app'].innerHTML))throw new Error('com as patentes fechadas a ficha devia ter o grafico de aproveitamento');
    /* com as patentes abertas o momento tem que sair — liga e desliga só para o teste */
    const vis0=l.cfg.rankVisibility;l.cfg.rankVisibility='todos';render();
    if(!/class="chart momento"/.test(els['#app'].innerHTML))throw new Error('patentes abertas e sem o grafico de momento');
    l.cfg.rankVisibility=vis0;render();
    A.statsPer({dataset:{v:'ano'}});A.statsTab({dataset:{v:'racha'}});
  }finally{l.matches=l.matches.filter(x=>x.id!=='m-velho');S.ui.statsMes=null;S.ui.statsAno=null;rebuildAll(l)}
});
step('times do racha: toque abre a escalacao original',()=>{
  const l=L(),sess=l.sessions[l.sessions.length-1],t=sess.teams[0];
  A.rachaTime({dataset:{sid:sess.id,n:t.name}});
  const sh=els['#sheet'].innerHTML;
  /* um de linha: goleiro fixo que trocou de time na montagem vira 'rodizio' na leitura do racha e some da composicao */
  const quem=t.ids.find(x=>!(P(l,x)||{}).gk)||t.ids[0];
  if(sh.indexOf(esc(nameOf(l,quem)))<0)throw new Error('escalacao original nao apareceu na folha');
  A.closeSheet();
});
step('vitoria e do time que jogou, nao do nome no placar',()=>{
  const l=L();
  const TA=['a1','a2','a3','a4','a5'],TB=['b1','b2','b3','b4','b5'],TC=['c1','c2','c3','c4','c5'];
  const times=[{name:'Time A',ids:TA},{name:'Time B',ids:TB},{name:'Time C',ids:TC}];
  const st=(dur,l0,l1)=>({dur,counted:true,w:1,lineups:[l0.slice(),l1.slice()],gks:[null,null],score:[1,0],result:0,ended:'apito'});
  const part=sts=>({id:'x',ts:Date.now(),names:['Time A','Time B'],score:[1,0],result:0,stints:sts});
  const dono=(m,s)=>(timeDoLado(l,m,s,times)||{name:null}).name;
  if(dono(part([st(420000,TA,TB)]),0)!=='Time A')throw new Error('partida normal deveria contar para o time A');
  if(dono(part([st(420000,TC,TB)]),0)!=='Time C')throw new Error('com o time inteiro trocado, a vitoria e de quem jogou');
  if(dono(part([st(60000,TA,TB),st(540000,TC,TB)]),0)!=='Time C')throw new Error('trocou o time inteiro no meio: conta para quem ficou mais tempo');
  const umaTroca=[TA[0],TA[1],TA[2],TA[3],'z9'];
  if(dono(part([st(60000,TA,TB),st(540000,umaTroca,TB)]),0)!=='Time A')throw new Error('uma substituicao nao tira a vitoria do time');
  const metade=[TA[0],TA[1],TC[0],TC[1],'z9'];
  if(dono(part([st(600000,metade,TB)]),0)!==null)throw new Error('sem maioria de nenhum time, a partida nao conta para time nenhum');
  /* goleiro de rodizio nao e de time nenhum: fica fora da composicao */
  const comGk=timesDoRacha(l,[],{teams:[{name:'X',ids:['a','b','c']}],gkPool:['c']});
  if(comGk[0].ids.indexOf('c')>=0)throw new Error('goleiro do rodizio entrou na composicao do time');
  const doLance=timesDoRacha(l,[{ts:1,names:['X','Y'],startLineups:[['a','b','g'],['d','e','g2']]}],{gkPool:['g']});
  if(doLance[0].ids.indexOf('g')>=0)throw new Error('goleiro do rodizio entrou na composicao vinda da escalacao');
  if(doLance[1].ids.length!==3)throw new Error('goleiro fixo do outro time nao devia sair da composicao');
  /* sem lista de rodizio gravada, vale a evidencia: pegou no gol pelos dois times */
  const stq=(l0,l1,g0,g1)=>({dur:6e5,counted:true,w:1,lineups:[l0,l1],gks:[g0,g1],score:[1,0],result:0,ended:'apito'});
  const semLista=timesDoRacha(l,[
    {ts:1,names:['X','Y'],startLineups:[['a','b','g'],['d','e','h']],stints:[stq(['a','b','g'],['d','e','h'],'g','h')]},
    {ts:2,names:['Y','X'],startLineups:[['d','e','g'],['a','b','h']],stints:[stq(['d','e','g'],['a','b','h'],'g','h')]}],null);
  if(semLista.some(t=>t.ids.indexOf('g')>=0||t.ids.indexOf('h')>=0))
    throw new Error('goleiro que pegou no gol pelos dois times e do rodizio, nao do time');
  /* o card da noite usa isso: nome do time some do titulo, entram os jogadores */
  const fmt=l.cfg.format;l.cfg.format=5;
  A.statsTab({dataset:{v:'racha'}});A.statsPer({dataset:{v:'racha'}});
  const rotulo=()=>((els['#app'].innerHTML).match(/class="rk3 time[^"]*"[\s\S]*?<div class="nm">([^<]*)</)||[])[1]||'';
  if(els['#app'].innerHTML.indexOf('Times do racha')<0)throw new Error('card dos times sumiu');
  if(rotulo().indexOf(', ')<0)throw new Error('ate o 5v5 o time e rotulado pelos jogadores originais, veio "'+rotulo()+'"');
  l.cfg.format=11;render();
  if(rotulo().indexOf(', ')>=0)throw new Error('acima do 5v5 a lista nao cabe: o rotulo devia ser o nome do time');
  l.cfg.format=fmt;
  A.statsPer({dataset:{v:'ano'}});A.statsTab({dataset:{v:'jogador'}});
});
step('rankings da noite abrem ate 10, sem quem-mais-perdeu (a setinha cobre, D-72)',()=>{
  A.statsTab({dataset:{v:'racha'}});A.statsPer({dataset:{v:'racha'}});
  const h=els['#app'].innerHTML;
  if(h.indexOf('Quem mais perdeu')>=0)throw new Error('quem mais perdeu saiu no D-72: a setinha do "quem mais ganhou" cobre a leitura');
  if(h.indexOf('Melhor +/−')<0)throw new Error('o +/- da noite tem que aparecer tambem no racha curto (depois das vitorias)');
  if(h.indexOf('Ver ')>=0){A.rkSheet({dataset:{k:'rvenc'}});closeSheet()}
  A.statsPer({dataset:{v:'sempre'}});
  /* D-134: derrota nao e ranking em lugar nenhum — nem no ultimo racha, nem na temporada */
  if(els['#app'].innerHTML.indexOf('Mais derrotas')>=0)throw new Error('Mais derrotas saiu no D-134');
});
step('historico mostra a chance de cada lado no apito',()=>{
  S.ui.tab='hist';render();
  const g=rachasDe(L(),L().matches)[0];
  A.histRacha({dataset:{id:g.id}});
  if(!/prob. de vitória no apito/.test(els['#app'].innerHTML))throw new Error('chance ao lado do placar nao apareceu nas partidas do racha aberto');
  A.histRacha({dataset:{id:''}});S.ui.tab='stats';render();
});
step('partida a partida na tela do jogador, com paginacao',()=>{
  A.statsTab({dataset:{v:'jogador'}});A.statsPer({dataset:{v:'sempre'}});
  const h=els['#app'].innerHTML;
  if(!/Partida a partida/.test(h))throw new Error('secao partida a partida nao apareceu');
  if(!/prob\. de vitória/.test(h))throw new Error('o rotulo prob. de vitoria deveria aparecer');
  if(/data-a="ppPage"/.test(h)){
    A.ppPage({dataset:{d:'1'}});
    if(!S.ui.ppPage)throw new Error('paginacao nao avancou');
    A.ppPage({dataset:{d:'-1'}});
    if(S.ui.ppPage)throw new Error('paginacao nao voltou');
  }
});
step('sem o interruptor "Sem goleiros" (D-160): o goleiro conta em tudo',()=>{
  A.statsTab({dataset:{v:'racha'}});
  if(/sem goleiros/i.test(els['#app'].innerHTML))throw new Error('o interruptor de goleiros saiu (D-160)');
  A.statsPer({dataset:{v:'sempre'}});
});
step('aba Jogador: quem ja pegou no gol escolhe entre Linha e Gol (D-135)',()=>{
  const l=L();A.statsTab({dataset:{v:'jogador'}});A.statsPer({dataset:{v:'sempre'}});
  const JL=statsLiga(l,'sempre','L').J,JG=statsLiga(l,'sempre','G').J;
  const gk=l.players.find(p=>JL[p.id]&&JL[p.id].minGk>0&&JG[p.id]&&JG[p.id].jogos);
  if(!gk)throw new Error('o smoke precisa de alguem que pegou no gol');
  const linha=l.players.find(p=>JL[p.id]&&JL[p.id].jogos&&!(JL[p.id].minGk>0));
  A.setStatsWho({dataset:{id:linha.id}});
  if(els['#app'].innerHTML.indexOf('data-a="statsPapel"')>=0)throw new Error('quem nunca pegou no gol nao tem o que escolher');
  A.setStatsWho({dataset:{id:gk.id}});
  if(els['#app'].innerHTML.indexOf('data-a="statsPapel"')<0)throw new Error('faltou o seletor Linha/Gol para quem pegou no gol');
  A.statsPapel({dataset:{v:'G'}});
  const h=els['#app'].innerHTML;
  if(h.indexOf('min no gol')<0)throw new Error('na leitura do gol os minutos sao os do gol');
  if(h.indexOf('Duelos')>=0||h.indexOf('Parcerias')>=0)throw new Error('duelo e parceria nao existem no gol: o goleiro do rodizio troca de lado');
  if(!new RegExp('<b class="num">'+JG[gk.id].jogos+'</b><span>partidas</span>').test(h))
    throw new Error('as partidas da leitura do gol sao so as que ele pegou no gol');
  A.statsPapel({dataset:{v:'L'}});
  const h2=els['#app'].innerHTML;
  if(!new RegExp('<b class="num">'+(JL[gk.id].jogos||0)+'</b><span>partidas</span>').test(h2))
    throw new Error('a leitura de linha conta so as partidas de linha');
  if(h2.indexOf('Duelos')<0)throw new Error('na linha os duelos voltam');
  /* acima do esperado por funcao (D-214): linha + gol = total, e o gol nao vaza para a linha */
  const JT=statsLiga(l,'sempre',null).J,dif=(JL[gk.id].over||0)+(JG[gk.id].over||0)-(JT[gk.id].over||0);
  if(Math.abs(dif)>1e-6)throw new Error('over de linha + over do gol devia dar o total: '+dif);
  if(JG[gk.id].jogos&&JG[gk.id].over!==0&&JL[gk.id].over===JT[gk.id].over)throw new Error('a leitura de linha esta somando o que a pessoa rendeu no gol');
});
step('corrigir escalacao e trocas: rascunho ate o Salvar',()=>{
  const l=L(),ps=l.players.map(p=>p.id);
  /* partida de 10 min com uma troca aos 4: o relogio do smoke nao anda, entao
     a partida do teste e montada na mao (mesma forma que o app grava)       */
  const fim=Date.now(),ini=fim-600000;
  const A0=ps.slice(0,5),B0=ps.slice(5,10),banco=ps[10];
  const m={id:'edit1',ts:fim,startedAt:ini,endedAt:fim,sessionId:null,mode:'curtas',
    names:['Verde','Preto'],teamIdx:[0,1],
    startLineups:[A0.slice(),B0.slice()],lineups:[A0.slice(),B0.slice()],
    startGks:[A0[4],B0[4]],gks:[A0[4],B0[4]],
    events:[{t:ini+240000,type:'sub',side:0,out:A0[1],in:banco,gks:[A0[4],B0[4]]},
            {t:ini+300000,type:'goal',side:0,pid:banco,own:false}],
    goals:[{pid:banco,side:0,own:false,t:ini+300000,min:300000}],
    score:[1,0],result:0,disputes:[],voided:false};
  l.matches.push(m);recalcPartida(l,m);rebuildAll(l);
  const nT=matchStints(l,m).length;
  if(nT!==2)throw new Error('a partida de teste deveria ter 2 trechos, tem '+nT);
  const real=()=>JSON.stringify([m.startLineups,m.lineups,m.events,m.goals,m.stints]);
  const antesDeTudo=real();
  A.editEsc({dataset:{id:m.id}});
  const h=els['#sheet'].innerHTML;
  if(!/Começaram/.test(h)||!/＋ troca/.test(h)||!/＋ gol/.test(h)||!/Como fica/.test(h))throw new Error('tela de escalacao incompleta');
  if(/Salvar/.test(h))throw new Error('sem mudanca nenhuma nao deveria ter botao de salvar');
  /* era outra pessoa: some da partida inteira, mas so no rascunho */
  const alvo=A0[0],novo=l.players.find(p=>!genteDaPartida(m).has(p.id));
  if(!novo)throw new Error('sem ninguem de fora para trocar');
  A.escSwap({dataset:{id:m.id,s:'0',pid:alvo,por:novo.id}});
  if(!ESC||ESC.mud.length!==1)throw new Error('a mudanca nao entrou na lista do rascunho');
  if(real()!==antesDeTudo)throw new Error('o rascunho mexeu na partida antes de salvar');
  if(!/Salvar 1 mudança/.test(els['#sheet'].innerHTML))throw new Error('faltou o botao de salvar com a conta das mudancas');
  if(JSON.stringify(ESC.m.startLineups).indexOf(alvo)>=0)throw new Error('quem foi trocado ainda aparece no rascunho');
  if(!emQuadraNo(l,ESC.m,0).has(novo.id))throw new Error('quem entrou no lugar nao aparece nos trechos do rascunho');
  /* troca nova no meio da partida vira mais um trecho (na previa) */
  A.novaTroca({dataset:{id:m.id}});
  A.ntSet({dataset:{k:'side',v:'1'}});
  const t=tDoMinuto(ESC.m,ESC.nt.min),emq=escalaEm(l,ESC.m,t,1),livres=foraDeQuadra(l,ESC.m,t);
  if(!emq.length||!livres.length)throw new Error('sem gente para montar a troca nova');
  A.ntSet({dataset:{k:'out',v:emq[0]}});A.ntSet({dataset:{k:'in',v:livres[0]}});
  A.ntOk({dataset:{id:m.id}});
  if(matchStints(l,ESC.m).length!==nT+1)throw new Error('a troca nova nao virou trecho');
  if(!emQuadraNo(l,ESC.m,1).has(livres[0]))throw new Error('quem entrou pela troca nova nao esta em quadra');
  /* e apagar a troca devolve os trechos de antes */
  const i=(ESC.m.events||[]).findIndex(e=>e.type==='sub'&&e.in===livres[0]);
  A.evDel({dataset:{id:m.id,i:String(i)}});
  if(matchStints(l,ESC.m).length!==nT)throw new Error('apagar a troca nao devolveu os trechos');
  /* corrigir quem entrou numa troca ja existente */
  const iSub=(ESC.m.events||[]).findIndex(e=>e.type==='sub');
  A.evSet({dataset:{id:m.id,i:String(iSub),k:'in',v:livres[0]}});
  if(!matchStints(l,ESC.m)[1].lineups[0].includes(livres[0]))throw new Error('quem entrou corrigido nao entrou no trecho');
  /* goleiro de largada corrigido vale desde o primeiro trecho */
  const gk=ESC.m.startLineups[0][1];
  A.escGk({dataset:{id:m.id,s:'0',pid:gk}});
  if((matchStints(l,ESC.m)[0].gks||[])[0]!==gk)throw new Error('o goleiro corrigido nao valeu para o primeiro trecho');
  if(stintPart(matchStints(l,ESC.m)[0])[gk].role!=='G')throw new Error('o goleiro corrigido nao conta como goleiro no trecho');
  /* nao jogou: sai da escalacao e perde a autoria dos gols */
  const autor=(ESC.m.goals||[])[0].pid,ladoAutor=ESC.m.startLineups[0].includes(autor)?0:1;
  A.escDel({dataset:{id:m.id,s:String(ladoAutor),pid:autor}});
  if((ESC.m.goals||[])[0].pid)throw new Error('gol de quem nao jogou continuou com autor');
  if(real()!==antesDeTudo)throw new Error('a partida real mudou antes do Salvar');
  /* Salvar: agora sim a partida muda, cada mudanca vira registro e o nivel e refeito */
  const nMud=ESC.mud.length,logAntes=(l.log||[]).filter(e=>e.a==='esc').length;
  A.escSalvar({dataset:{id:m.id}});
  if(ESC)throw new Error('o rascunho deveria acabar no Salvar');
  if(real()===antesDeTudo)throw new Error('o Salvar nao escreveu na partida');
  if((l.log||[]).filter(e=>e.a==='esc').length!==logAntes+nMud)throw new Error('as correcoes nao foram todas para o log');
  if(emQuadraNo(l,m,0).has(alvo))throw new Error('quem foi trocado continua na partida salva');
  if((m.goals||[])[0].pid)throw new Error('a autoria do gol voltou depois de salvar');
  const elos=l.players.map(p=>p.L.elo+'/'+p.G.elo).join(',');
  rebuildAll(l);
  if(l.players.map(p=>p.L.elo+'/'+p.G.elo).join(',')!==elos)throw new Error('o nivel nao bate com o recalculo do zero');
  /* descartar: mexe e volta atras, sem deixar nada */
  const salvo=real();
  A.editEsc({dataset:{id:m.id}});
  A.escAddDo({dataset:{id:m.id,s:'1',pid:alvo}});
  if(!ESC||!ESC.mud.length)throw new Error('a mudanca nao entrou no rascunho');
  A.escDescartar({dataset:{id:m.id}});
  if(ESC)throw new Error('descartar deveria apagar o rascunho');
  if(real()!==salvo)throw new Error('descartar mexeu na partida');
  l.matches=l.matches.filter(x=>x.id!=='edit1');rebuildAll(l);   // o teste nao deixa resto
});
step('relogio da partida: mover e esticar sem atropelar outra partida (D-199)',()=>{
  const l=L(),ms=[...l.matches].filter(podeCorrigirEsc).sort((a,b)=>a.ts-b.ts);
  if(ms.length<2)return;
  const m=ms[ms.length-1],outra=ms[0],jogo0=gameTime(m,m.endedAt);
  const fracs=m.events.map(e=>gameTime(m,e.t)/Math.max(1,jogo0));
  A.editEsc({dataset:{id:m.id}});
  if(!/Começou às/.test(els['#sheet'].innerHTML))throw new Error('tela de correcao sem a linha do relogio');
  A.quando({dataset:{id:m.id}});
  if(!ESC.qd||!/Quando foi/.test(els['#sheet'].innerHTML))throw new Error('folha do relogio nao abriu');
  /* em cima de outra partida: a folha avisa e o Aplicar recusa */
  ESC.qd.ini=outra.startedAt-1000;ESC.qd.dur=Math.max(jogo0,60000);
  openSheet(viewQuando(l,ESC.m,ESC.qd));
  if(!/Em cima de outra partida/.test(els['#sheet'].innerHTML))throw new Error('a folha nao avisou o choque de horario');
  A.qdOk({dataset:{id:m.id}});
  if(ESC.mud.length||ESC.m.startedAt!==m.startedAt)throw new Error('aplicou um horario em cima de outra partida');
  /* janela livre: 30 min antes da primeira partida, 7 min de jogo */
  const ini=ms[0].startedAt-1800000,dur=420000;
  ESC.qd={ini,dur};openSheet(viewQuando(l,ESC.m,ESC.qd));
  if(/Em cima de outra partida/.test(els['#sheet'].innerHTML)||!/livre/.test(els['#sheet'].innerHTML))throw new Error('janela livre nao reconhecida');
  A.qdOk({dataset:{id:m.id}});
  const d=ESC.m;
  if(ESC.mud.length!==1||d.startedAt!==ini||Math.abs(gameTime(d,d.endedAt)-dur)>1000)throw new Error('o relogio do rascunho nao mudou: '+ESC.mud.join(';'));
  d.events.forEach((e,i)=>{if(Math.abs(gameTime(d,e.t)/dur-fracs[i])>0.01)throw new Error('evento '+i+' nao guardou a fracao do jogo')});
  if(d.goals.some(g=>g.min<0||g.min>dur))throw new Error('gol fora da partida depois de mover');
  if(d.ts!==d.endedAt)throw new Error('ts nao acompanhou o fim');
  if(m.startedAt===ini)throw new Error('a partida real mudou antes do Salvar');
  A.escSalvar({dataset:{id:m.id}});
  if(m.startedAt!==ini||m.ts!==m.endedAt)throw new Error('o Salvar nao gravou o relogio');
  if(partidaNoMesmoRelogio(l,m.id,m.startedAt,m.endedAt))throw new Error('a partida salva atropela outra');
  if([...l.matches].sort((a,b)=>a.ts-b.ts)[0].id!==m.id)throw new Error('a partida movida nao virou a primeira na ordem do recalculo');
  const elos=l.players.map(p=>p.L.elo).join(',');rebuildAll(l);
  if(elos!==l.players.map(p=>p.L.elo).join(','))throw new Error('o nivel nao bate com o recalculo do zero');
  if(!l.log.some(e=>e.a==='esc'&&/Relógio/.test(e.txt||'')))throw new Error('mover o relogio sem registro');
});
step('por alguem / era outra pessoa: quem estava no racha vem primeiro (D-199)',()=>{
  const l=L(),m=[...l.matches].reverse().find(x=>podeCorrigirEsc(x)&&x.sessionId&&(l.sessions||[]).some(s=>s.id===x.sessionId&&(s.presentIds||[]).length));
  if(!m)return;
  const c=candidatos(l,m),racha=genteDoRacha(l,m),naPartida=genteDaPartida(m);
  if(c.racha.some(p=>!racha.has(p.id)||naPartida.has(p.id)))throw new Error('lista do racha com gente errada');
  if(c.fora.some(p=>racha.has(p.id)))throw new Error('gente do racha caiu na lista de fora');
  A.editEsc({dataset:{id:m.id}});
  A.escAdd({dataset:{id:m.id,s:'0'}});
  const h=els['#sheet'].innerHTML;
  if(c.racha.length&&(!/Estava no racha/.test(h)||h.indexOf(esc(c.racha[0].name))<0))throw new Error('por alguem nao lista quem estava no racha primeiro');
  if(c.racha.length&&c.fora.length&&h.indexOf('Estava no racha')>h.indexOf('Não estava no racha'))throw new Error('quem estava no racha deveria vir antes');
  const t=tDoMinuto(m,1000),fq=foraDeQuadra(l,ESC.m,t),iR=fq.findIndex(id=>c.racha.some(p=>p.id===id)),iF=fq.findIndex(id=>c.fora.some(p=>p.id===id));
  if(iR>=0&&iF>=0&&iF<iR)throw new Error('na troca, quem estava no racha deveria vir antes de quem nao estava');
  A.escDescartar({dataset:{id:m.id}});
});
step('partida curta com troca de goleiro: o goleiro de largada e o que comecou, e quem entrou pela troca pode ser "era outra pessoa" (D-200)',()=>{
  const l=L(),ids=ativos(l).map(p=>p.id);
  const A0=ids.slice(0,5),B0=ids.slice(5,10),leley=B0[4],jpx=ids[10],ini=Date.now()-3600000;
  const m={id:'curta1',ts:ini+37000,startedAt:ini,endedAt:ini+37000,sessionId:null,mode:'curtas',names:['A','B'],teamIdx:[0,1],
    startLineups:[A0.slice(),B0.slice()],lineups:[A0.slice(),B0.slice(0,4).concat([jpx])],gks:[A0[4],jpx],
    events:[{t:ini+8000,type:'sub',side:1,out:leley,in:jpx,gks:[A0[4],jpx]},{t:ini+20000,type:'goal',side:0,pid:A0[0],own:false}],
    goals:[{pid:A0[0],side:0,own:false,t:ini+20000,min:20000}],score:[1,0],result:0,disputes:[],voided:false,
    stints:[{from:ini,to:ini+37000,dur:37000,w:1,counted:true,lineups:[A0.slice(),B0.slice(0,4).concat([jpx])],gks:[A0[4],jpx],score:[1,0],result:0,ended:'apito'}]};
  l.matches.push(m);rebuildAll(l);
  try{
    if(gksIni(m)[1]!==leley)throw new Error('o goleiro de largada deveria ser quem comecou no gol, nao quem entrou pela troca');
    A.editEsc({dataset:{id:m.id}});
    const h=els['#sheet'].innerHTML;
    if(h.indexOf('🧤 '+esc(nameOf(l,leley)))<0)throw new Error('quem comecou no gol nao aparece com a luva em Começaram');
    /* caminho "nao jogou": tirar quem comecou no gol e por quem entrou pela troca como titular */
    A.escDel({dataset:{id:m.id,s:'1',pid:leley}});
    A.escAdd({dataset:{id:m.id,s:'1'}});
    if(els['#sheet'].innerHTML.indexOf('data-pid="'+jpx+'"')<0)throw new Error('depois de tirar quem comecou no gol, quem entrou pela troca nao aparece em "por alguem"');
    A.escAddDo({dataset:{id:m.id,s:'1',pid:jpx}});A.escGk({dataset:{id:m.id,s:'1',pid:jpx}});
    if(!ESC.m.startLineups[1].includes(jpx)||gksIni(ESC.m)[1]!==jpx||matchStints(l,ESC.m)[0].lineups[1].filter(id=>id===jpx).length!==1)throw new Error('por alguem + luva nao deixou quem entrou como titular no gol');
    A.escDescartar({dataset:{id:m.id}});
    /* caminho "era outra pessoa" */
    A.editEsc({dataset:{id:m.id}});
    A.escPick({dataset:{id:m.id,s:'1',pid:leley}});
    if(els['#sheet'].innerHTML.indexOf('data-por="'+jpx+'"')<0)throw new Error('quem entrou pela troca nao e oferecido em "era outra pessoa"');
    A.escSwap({dataset:{id:m.id,s:'1',pid:leley,por:jpx}});
    const d=ESC.m;
    if(!d.startLineups[1].includes(jpx)||d.startLineups[1].includes(leley))throw new Error('a troca de pessoa nao valeu na largada');
    if(gksIni(d)[1]!==jpx)throw new Error('a luva nao foi junto');
    if(d.events.some(e=>e.type==='sub'))throw new Error('a troca "sai X, entra X" deveria sumir');
    const st=matchStints(l,d)[0];
    if(st.lineups[1].filter(id=>id===jpx).length!==1||st.lineups[1].includes(leley))throw new Error('o trecho ficou com gente repetida ou com quem nao jogou');
    if(!/troca sem efeito apagada/.test(ESC.mud[0]))throw new Error('a mudanca nao avisou que a troca sumiu');
    A.escSalvar({dataset:{id:m.id}});
    if(m.startGks[1]!==jpx||m.events.some(e=>e.type==='sub'))throw new Error('o Salvar nao gravou');
  }finally{l.matches=l.matches.filter(x=>x.id!=='curta1');rebuildAll(l)}
});
step('goleiro de largada gravado fora da escalacao entra nela ao abrir a correcao (D-200)',()=>{
  const l=L(),ids=ativos(l).map(p=>p.id);
  const A0=ids.slice(0,5),B0=ids.slice(5,9),jpx=ids[10],ini=Date.now()-7200000;
  const m={id:'fant1',ts:ini+37000,startedAt:ini,endedAt:ini+37000,sessionId:null,mode:'curtas',names:['A','B'],teamIdx:[0,1],
    startLineups:[A0.slice(),B0.slice()],startGks:[A0[4],jpx],lineups:[A0.slice(),B0.slice()],gks:[A0[4],jpx],
    events:[{t:ini+20000,type:'goal',side:0,pid:A0[0],own:false}],goals:[{pid:A0[0],side:0,own:false,t:ini+20000,min:20000}],score:[1,0],result:0,disputes:[],voided:false,
    stints:[{from:ini,to:ini+37000,dur:37000,w:1,counted:true,lineups:[A0.slice(),B0.slice()],gks:[A0[4],jpx],score:[1,0],result:0,ended:'apito'}]};
  l.matches.push(m);rebuildAll(l);
  try{
    A.editEsc({dataset:{id:m.id}});
    const h=els['#sheet'].innerHTML;
    if(!ESC.mud.length||!/estava no gol desde o começo/.test(ESC.mud[0]))throw new Error('o fantasma nao virou mudanca do rascunho');
    if(h.indexOf('🧤 '+esc(nameOf(l,jpx)))<0||!/Salvar 1 mudança/.test(h))throw new Error('o goleiro nao apareceu em Começaram com a luva e o Salvar');
    if(ESC.m.startLineups[1].length!==5)throw new Error('o time deveria ter 5 na largada');
    A.escSalvar({dataset:{id:m.id}});
    if(!m.startLineups[1].includes(jpx)||m.startGks[1]!==jpx||matchStints(l,m)[0].lineups[1].filter(id=>id===jpx).length!==1)throw new Error('o Salvar nao gravou o goleiro na escalacao');
    /* e quem chegou por uma troca nao era o goleiro de largada */
    m.startLineups[1]=B0.slice();m.events.push({t:ini+8000,type:'sub',side:1,out:B0[0],in:jpx,gks:[A0[4],jpx]});m.events.sort((a,b)=>a.t-b.t);
    A.editEsc({dataset:{id:m.id}});
    if(gksIni(ESC.m)[1]!==null||!/sem goleiro fixo/.test(ESC.mud[0]))throw new Error('quem entrou por troca nao devia virar titular');
    A.escDescartar({dataset:{id:m.id}});
  }finally{l.matches=l.matches.filter(x=>x.id!=='fant1');rebuildAll(l)}
});
step('corrigir os times do racha: toque no nome, escolha o time; vale nas stats e no registro (D-201)',()=>{
  const l=L(),sess=[...(l.sessions||[])].reverse().find(x=>Array.isArray(x.teams)&&x.teams.length>=2&&x.teams[0].ids.length);
  if(!sess)return;
  const pid=sess.teams[0].ids[0],ms=l.matches.filter(m=>m.sessionId===sess.id);
  A.rachaTime({dataset:{sid:sess.id,n:sess.teams[0].name}});
  if(!/Corrigir os times do racha/.test(els['#sheet'].innerHTML))throw new Error('folha do time sem o botao de corrigir');
  A.sessTimes({dataset:{sid:sess.id}});
  const h=els['#sheet'].innerHTML;
  if(!/Times do racha/.test(h)||h.indexOf('data-pid="'+pid+'"')<0)throw new Error('folha dos times sem o jogador');
  A.sessPick({dataset:{sid:sess.id,pid}});
  if(!/Era de que time/.test(els['#sheet'].innerHTML))throw new Error('folha do jogador nao abriu');
  const logAntes=(l.log||[]).length;
  A.sessSet({dataset:{sid:sess.id,pid,t:'1'}});
  if(sess.teams[0].ids.includes(pid)||!sess.teams[1].ids.includes(pid))throw new Error('o jogador nao mudou de time');
  if(!timesDoRacha(l,ms,sess)[1].ids.includes(pid))throw new Error('as stats nao leem o time corrigido');
  if((l.log||[]).length!==logAntes+1||l.log[l.log.length-1].a!=='sessTeams')throw new Error('sem registro da correcao');
  A.sessSet({dataset:{sid:sess.id,pid,t:'gk'}});
  if(!(sess.gkPool||[]).includes(pid)||sess.teams.some(t=>t.ids.includes(pid)))throw new Error('rodizio nao valeu');
  A.sessSet({dataset:{sid:sess.id,pid,t:'0'}});
  if(!sess.teams[0].ids.includes(pid)||(sess.gkPool||[]).includes(pid))throw new Error('voltar ao time nao valeu');
  /* quem nao e admin nao mexe */
  const eu=l.players[0],papel=eu.role;eu.role='lancador';l.players[1].owner='outro';l.players[1].role='admin';
  try{A.sessSet({dataset:{sid:sess.id,pid,t:'1'}});if(sess.teams[1].ids.includes(pid))throw new Error('lancador corrigiu os times')}
  finally{eu.role=papel;l.players[1].owner=null;l.players[1].role='lancador'}
  closeSheet();
});
step('partida antiga nao aceita correcao de escalacao',()=>{
  const l=L(),m={id:'velha',ts:Date.now(),names:['A','B'],score:[1,0],result:0,lineups:[[],[]]};
  l.matches.push(m);
  openSheet('<h2>outra folha</h2>');
  A.editEsc({dataset:{id:'velha'}});
  if(/Corrigir partida/.test(els['#sheet'].innerHTML))throw new Error('abriu a tela para partida sem cronometro');
  l.matches.pop();
});
step('voltar para home',()=>A.home());
step('lista de ligas: o meu nivel em cada cartao (D-205)',()=>{
  const l=L()||S.ligas[0];
  const eu=l.players.find(p=>p.owner&&p.owner===S.me.name)||l.players[0];
  eu.owner=eu.owner||'eu';S.me.name=eu.owner;
  const vis=l.cfg.rankVisibility,def=eu.L.def,g=eu.L.games;
  eu.L.def=true;eu.L.rank=Math.max(eu.L.rank||0,0);eu.gk=false;
  l.cfg.rankVisibility='todos';S.active=null;render();
  let h=els['#app'].innerHTML;
  if(!/class="pat /.test(h)||h.indexOf(l.cfg.patNames[Math.floor(eu.L.rank/3)])<0)throw new Error('cartao da liga sem a minha patente');
  eu.L.def=false;eu.L.games=0;eu.L.sessions=0;render();
  if(!/⏳ 0\//.test(els['#app'].innerHTML))throw new Error('calibrando: cartao sem o ⏳ com a contagem');
  l.cfg.rankVisibility='admin';eu.role='jogador';l.players.forEach(p=>{if(p!==eu&&!p.owner)p.owner='outro'});render();
  if(/class="pat |⏳/.test(els['#app'].innerHTML))throw new Error('niveis so para o admin: o cartao nao pode mostrar o meu');
  l.cfg.rankVisibility=vis;eu.L.def=def;eu.L.games=g;l.players.forEach(p=>{if(p.owner==='outro')delete p.owner});
});

/* estado salvo pela versao antiga (schema v1) sendo lido pela versao nova */
console.log('\n[smoke] de proximo: fila, vencedor fica, completar');
step('13 na linha no 5v5: 2 times cheios de 5 e 3 na fila',()=>{
  S=defState();A.demo();A.startRacha();
  const l=L(),lv=l.live;
  lv.presentIds=l.players.filter(p=>!p.gk).slice(0,13).map(p=>p.id);
  lv.gkToday=[];
  A.toTimes();
  const t=L().live.teams;
  if(t.length!==2)throw new Error('time so existe cheio: esperava 2 times, veio '+t.length);
  if(!t.every(x=>x.ids.length===5))throw new Error('times nao cheios: '+t.map(x=>x.ids.length).join('/'));
  if(filaDe(lv).length!==3)throw new Error('os 3 que sobram tem que virar fila');
});
step('quem ganhou fica, quem perdeu roda com a fila (entram 3, ficam 2)',()=>{
  const lv=L().live,antesA=lv.teams[0].ids.slice(),antesB=lv.teams[1].ids.slice(),fila=filaDe(lv).slice();
  A.startMatch();A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});
  const A2=lv.teams[0].ids,B2=lv.teams[1].ids;
  if(A2.join()!==antesA.join())throw new Error('o time que ganhou tinha que ficar inteiro');
  if(B2.length!==5)throw new Error('o time que entra tem que estar cheio: '+B2.length);
  const entraram=B2.filter(id=>antesB.indexOf(id)<0);
  if(entraram.length!==3)throw new Error('esperava 3 entrando da fila, veio '+entraram.length);
  if(!entraram.every(id=>fila.indexOf(id)>=0))throw new Error('entrou alguem que nao estava na fila');
  const nova=filaDe(lv);
  if(nova.length!==3||!nova.every(id=>antesB.indexOf(id)>=0))
    throw new Error('quem saiu tem que ir para o fim da fila');
  render();
});
step('a roda com 16 na linha + 3 goleiros: 4 grupos de 4 e 3 goleiros no rodizio (D-140); dois lados de 4 + fila de 8; quem perde sai inteiro e o goleiro que esperava pega no gol de quem perdeu (D-129)',()=>{
  const salvo=S;S=defState();A.demo();A.startRacha();
  const l=L(),lv=l.live;
  lv.presentIds=l.players.map(p=>p.id);lv.gkToday=l.players.filter(p=>p.gk).map(p=>p.id);
  A.toTimes();
  try{
    if(lv.teams.length!==4)throw new Error('na montagem, 4 times: veio '+lv.teams.length);
    if(lv.gkPool.length!==3||!comRodizio(lv))throw new Error('3 goleiros para 4 grupos: rodizio');
    A.startJogo();
    if(lv.teams.length!==2)throw new Error('esperava 2 lados, veio '+lv.teams.length);
    if(!lv.teams.every(t=>t.ids.length===4&&!t.ids.some(id=>ehGkHoje(lv,id))))throw new Error('cada lado = 4 de linha (goleiro entra por fora): '+lv.teams.map(t=>t.ids.length));
    const fila=filaDe(lv);
    if(fila.length!==8||fila.some(id=>ehGkHoje(lv,id)))throw new Error('fila devia ter 8 de linha: '+fila.length);
    const A0=lv.teams[0].ids.slice(),B0=lv.teams[1].ids.slice(),prox=fila.slice(0,4),gkFila=lv.gkPool[2];
    A.startMatch();
    const c0=lv.cur;if(!c0.gks[0]||!c0.gks[1]||c0.gks[0]===c0.gks[1]||c0.lineups.some(x=>x.length!==5))throw new Error('um goleiro em cada gol, 5 em quadra por lado: '+c0.gks+' / '+c0.lineups.map(x=>x.length));
    const gA=c0.gks[0],gB=c0.gks[1];
    A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});      // A vence: B sai inteiro, entram os 4 da frente; o goleiro que esperava vai para o gol de B
    if(lv.teams[0].ids.join()!==A0.join())throw new Error('quem ganhou tinha que ficar inteiro');
    const B1=lv.teams[1].ids;
    if(!prox.every(id=>B1.includes(id))||B1.length!==4)throw new Error('deviam entrar os 4 da frente da fila: '+B1);
    const gp=planGks(l,lv,[0,1]);
    if(gp.gks[0]!==gA||!gp.fica[0]||gp.gks[1]!==gkFila)throw new Error('o goleiro do vencedor fica; o que esperava pega no gol de quem perdeu: '+gp.gks+' (esperava '+gA+','+gkFila+')');
    const f1=filaDe(lv);
    if(f1.slice(-4).sort().join()!==B0.slice().sort().join())throw new Error('quem saiu vai para o fim da fila: '+f1);
    if(!lv.ult||lv.ult.mov.length!==1||lv.ult.mov[0].entram.length!==4)throw new Error('o resumo da roda devia dizer quem saiu e quem entrou');
    const h=viewProxima(l,lv);
    if(!/Voltar a partida/.test(h)||!/Saem /.test(h)||!/Entram /.test(h)||!/entrou/.test(h))throw new Error('a tela da proxima nao mostra o placar, o voltar e quem entrou');
    if(!/entram no próximo/.test(h))throw new Error('a fila devia marcar quem entra no proximo');
    A.startMatch();A.goal({dataset:{s:'1'}});A.finish({dataset:{r:'1'}});      // B (novo) vence: A sai inteiro, entram os 4 que esperavam ha mais tempo
    const A2=lv.teams[0].ids;
    if(A0.some(id=>A2.includes(id)))throw new Error('quem perdeu inteiro sai inteiro');
    if(!f1.slice(0,4).every(id=>A2.includes(id)))throw new Error('entra quem esta ha mais tempo fora');
    const gp2=planGks(l,lv,[0,1]);
    if(gp2.gks[1]!==gkFila||!gp2.fica[1]||gp2.gks[0]!==gB)throw new Error('o goleiro do vencedor (B) fica; o gol de A recebe quem esperava ha mais tempo (o antigo de B): '+gp2.gks);
  }finally{S=salvo;render()}
});
step('12 na linha + 2 goleiros: 3 grupos de 4 e os goleiros a parte, um em cada gol (D-140); no racha, dois lados e fila de 4; empate roda o lado que esta ha mais tempo em quadra (D-129)',()=>{
  const salvo=S;S=defState();A.demo();A.startRacha();
  const l=L(),lv=l.live;
  lv.presentIds=l.players.filter(p=>!p.gk).slice(0,12).map(p=>p.id).concat(l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id));
  lv.gkToday=l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id);
  A.toTimes();
  try{
    if(lv.teams.length!==3||filaDe(lv).length)throw new Error('na montagem, 3 times inteiros: veio '+lv.teams.length+' / fora '+filaDe(lv).length);
    if(lv.gkPool.length!==2||lv.teams.some(t=>t.ids.length!==4||t.ids.some(id=>ehGkHoje(lv,id))))throw new Error('3 grupos de 4 de linha e 2 goleiros no rodizio: '+lv.teams.map(t=>t.ids.length)+' / '+lv.gkPool.length);
    const h=viewTimes(l,lv);
    if(!/um em cada gol/.test(h)||/cada um fica no seu gol/.test(h))throw new Error('o card devia dizer "um em cada gol" no titulo, sem a frase de ajuda (D-186)');
    if(!/goleiros à parte/.test(h)||/goleiro reveza/.test(h))throw new Error('com 2 goleiros o cabecalho diz "(goleiros à parte)", nao "reveza" (D-162)');
    /* "2 times" escolhido na mao com 12 de linha: a linha enche 3, entao os 2 goleiros continuam a parte (D-163) */
    A.nteams({dataset:{v:'2'}});
    if(lv.gkPool.length!==2||lv.teams.some(t=>t.ids.some(id=>ehGkHoje(lv,id))))throw new Error('com "2 times" forcado os goleiros nao podem virar de time: '+lv.gkPool.length);
    A.nteams({dataset:{v:'3'}});
    A.startJogo();
    if(lv.teams.length!==2||filaDe(lv).length!==4)throw new Error('esperava 2 lados e fila de 4, veio '+lv.teams.length+' / '+filaDe(lv).length);
    const A0=lv.teams[0].ids.slice(),B0=lv.teams[1].ids.slice(),C0=filaDe(lv).slice();
    A.startMatch();const g0=lv.cur.gks.slice();
    if(!g0[0]||!g0[1]||lv.cur.lineups.some(x=>x.length!==5))throw new Error('um goleiro em cada gol e 5 por lado: '+g0+' / '+lv.cur.lineups.map(x=>x.length));
    A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});      // A vence B: o grupo da fila entra inteiro no lugar de B; o goleiro fica no gol
    const B1=lv.teams[1].ids;
    if(!C0.every(id=>B1.includes(id))||B1.length!==4)throw new Error('o grupo da fila entra inteiro: '+B1);
    if(filaDe(lv).slice().sort().join()!==B0.slice().sort().join())throw new Error('B inteiro vai para a fila; os goleiros nao sao de time nenhum');
    A.startMatch();
    if(lv.cur.gks[0]!==g0[0]||lv.cur.gks[1]!==g0[1])throw new Error('com 2 goleiros, cada um fica no seu gol: '+lv.cur.gks+' antes '+g0);
    A.finish({dataset:{r:'draw'}});                            // empate: a fila repoe um lado -> roda o que esta ha mais tempo (A)
    const A2=lv.teams[0].ids;
    if(A0.some(id=>A2.includes(id)))throw new Error('no empate, o lado que esta ha mais tempo em quadra (A) devia rodar: '+A2);
    if(!B0.every(id=>A2.includes(id)))throw new Error('quem esperava (B) devia entrar no lugar de A');
    if(!(lv.lastStay&&lv.lastStay.length===1&&lv.lastStay[0]===1))throw new Error('o lado que entrou por ultimo fica');
    A.startMatch();
    if(lv.cur.gks[0]!==g0[0]||lv.cur.gks[1]!==g0[1])throw new Error('depois do empate cada goleiro segue no seu gol: '+lv.cur.gks);
    A.finish({dataset:{r:'draw'}});
  }finally{S=salvo;render()}
});
step('sem cabecalho de liga nas telas; a liga mora em Ajustes (D-137)',()=>{
  render();
  if(/class="hdr"/.test(els['#app'].innerHTML))throw new Error('o cabecalho com o nome da liga nao devia existir');
  const tab=S.ui.tab;S.ui.tab='cfg';render();
  const h=els['#app'].innerHTML;
  if(!/ligahdr/.test(h)||!/Trocar de liga/.test(h)||h.indexOf(esc(L().name))<0)throw new Error('Ajustes devia trazer a liga e o "Trocar de liga"');
  S.ui.tab=tab;render();
});
step('sem botao de girar: a troca na mao e toque/arraste entre fila e time',()=>{
  const lv=L().live;render();
  if(/Girar no/.test(els['#app'].innerHTML))throw new Error('botao de girar ainda aparece');
  const fila=filaDe(lv),tit=lv.teams[1].ids[0];
  if(fila.length){onDrop(fila[0],{dataset:{dropPlayer:tit}});
    if(!lv.teams[1].ids.includes(fila[0]))throw new Error('arrastar da fila sobre um titular nao trocou');
    onDrop(tit,{dataset:{dropPlayer:fila[0]}});}
});
step('3 goleiros e 3 times: o goleiro sai e entra com o time, nao e rodizio (D-129)',()=>{
  const salvo=S;S=defState();A.demo();A.startRacha();
  const l=L(),lv=l.live;
  lv.presentIds=l.players.filter(p=>!p.gk).slice(0,12).map(p=>p.id).concat(l.players.filter(p=>p.gk).slice(0,3).map(p=>p.id));
  lv.gkToday=l.players.filter(p=>p.gk).slice(0,3).map(p=>p.id);
  A.toTimes();
  try{
    if(lv.teams.length!==3||!lv.teams.every(t=>t.ids.length===5&&t.ids.filter(id=>ehGkHoje(lv,id)).length===1))throw new Error('3 times de 4 + goleiro: '+lv.teams.map(t=>t.ids.length));
    if(!/um por time/.test(viewTimes(l,lv)))throw new Error('a montagem devia dizer que e um goleiro por time');
    const gk=t=>t.ids.find(id=>ehGkHoje(lv,id)),A0=lv.teams[0].ids.slice(),B0=lv.teams[1].ids.slice(),C0=lv.teams[2].ids.slice(),gA=gk(lv.teams[0]),gB=gk(lv.teams[1]),gC=gk(lv.teams[2]);
    A.startJogo();
    const f=filaDe(lv);if(f.length!==5||!C0.every(id=>f.includes(id)))throw new Error('a fila e o time C inteiro, com o goleiro: '+f.length);
    A.startMatch();A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});          // A vence: B sai inteiro (goleiro junto), C entra inteiro (goleiro junto)
    const B1=lv.teams[1].ids;
    if(!C0.every(id=>B1.includes(id))||B1.includes(gB)||gk(lv.teams[1])!==gC)throw new Error('o time C devia entrar inteiro, com o goleiro dele: '+B1);
    const f1=filaDe(lv);if(f1.length!==5||!B0.every(id=>f1.includes(id)))throw new Error('o time B inteiro, goleiro junto, vai para a fila: '+f1);
    if(!lv.ult.mov[0].saem.includes(gB)||!lv.ult.mov[0].entram.includes(gC))throw new Error('o resumo devia listar os goleiros saindo e entrando com o time');
    A.startMatch();A.goal({dataset:{s:'1'}});A.finish({dataset:{r:'1'}});          // C vence: A sai inteiro, B volta inteiro
    const A2=lv.teams[0].ids;
    if(!B0.every(id=>A2.includes(id))||gk(lv.teams[0])!==gB||A0.some(id=>A2.includes(id)))throw new Error('o time B devia voltar inteiro, com o goleiro: '+A2);
  }finally{S=salvo;render()}
});
step('nome em quadra para a fila: vai para o fim, e a frente da fila entra no lugar; tem desfazer',()=>{
  const lv=L().live,x=lv.teams[1].ids[0],f0=filaDe(lv)[0],n=lv.teams[1].ids.length;
  onDrop(x,{dataset:{dropZone:'bench'}});
  if(lv.teams[1].ids.length!==n||lv.teams[1].ids.includes(x)||!lv.teams[1].ids.includes(f0))throw new Error('devia sair x e entrar o primeiro da fila');
  const fila=filaDe(lv);if(fila[fila.length-1]!==x)throw new Error('quem saiu vai para o fim da fila');
  if(!(lv.preHist||[]).length)throw new Error('a mexida na mao tem desfazer');
  A.preUndo();
  if(!lv.teams[1].ids.includes(x)||filaDe(lv)[0]!==f0)throw new Error('desfazer nao devolveu');
});
step('lado curto sem fila: a vaga fica a vista; quem chega entra nela por toque',()=>{
  const l=L(),lv=l.live;
  filaDe(lv).slice().forEach(id=>A.leaveDo({dataset:{id,modo:'foi'}}));          // esvazia a fila
  const x=lv.teams[1].ids[0];A.leaveDo({dataset:{id:x,modo:'foi'}});
  if(lv.teams[1].ids.length!==4)throw new Error('sem fila, o lado fica curto: '+lv.teams[1].ids.length);
  const h=viewProxima(l,lv);
  if(!h.includes('data-drop-slot="vaga:1"'))throw new Error('a vaga devia estar a vista');
  A.prePick({dataset:{slot:'vaga',s:'1'}});
  if(lv.teams[1].ids.length!==4)throw new Error('sem ninguem na fila, a vaga nao tem quem entrar');
  const novo=l.players.find(p=>!lv.presentIds.includes(p.id));
  A.lateIn({dataset:{id:novo.id}});A.lateFila({dataset:{id:novo.id}});
  if(filaDe(lv)[0]!==novo.id)throw new Error('quem chegou vai para a fila');
  A.prePick({dataset:{slot:'vaga',s:'1'}});
  if(lv.teams[1].ids.length!==5||!lv.teams[1].ids.includes(novo.id))throw new Error('toque na vaga devia por o proximo da fila');
});
step('a partida entra 5v5 com quem entrou na vaga; ninguem joga emprestado',()=>{
  A.startMatch();
  const c=L().live.cur;
  if(c.lineups[0].length!==5||c.lineups[1].length!==5)throw new Error('lados: '+c.lineups[0].length+'x'+c.lineups[1].length);
  const todos=[...c.lineups[0],...c.lineups[1]];
  if(new Set(todos).size!==todos.length)throw new Error('alguem entrou nos dois lados');
  if(c.fill[0].length||c.fill[1].length)throw new Error('no racha curto nao existe emprestimo');
  A.finish({dataset:{r:'0'}});
});
step('quem entra na vaga e escolha sua: foi embora com fila = a frente entra; desfazer; ou toque no nome e em quem eu quiser',()=>{
  const l=L(),lv=l.live;
  const novos=l.players.filter(p=>!lv.presentIds.includes(p.id)).slice(0,2);
  if(novos.length<2)throw new Error('cenario pede dois nomes fora do racha');
  novos.forEach(p=>{A.lateIn({dataset:{id:p.id}});A.lateFila({dataset:{id:p.id}})});
  const x=lv.teams[1].ids[0];A.leaveDo({dataset:{id:x,modo:'foi'}});                 // com fila, a frente entra na hora
  if(!lv.teams[1].ids.includes(novos[0].id))throw new Error('a frente da fila devia entrar na vaga de quem foi embora');
  A.preUndo();
  if(lv.teams[1].ids.includes(novos[0].id)||!lv.teams[1].ids.includes(x)||!lv.presentIds.includes(x))throw new Error('desfazer devia devolver quem foi embora');
  A.prePick({dataset:{id:x}});A.prePick({dataset:{id:'fora:'+novos[1].id}});         // troca de lugar com quem eu escolher
  if(!lv.teams[1].ids.includes(novos[1].id)||lv.teams[1].ids.includes(x))throw new Error('a troca escolhida nao ficou de pe');
  A.startMatch();
  if(!L().live.cur.lineups[1].includes(novos[1].id))throw new Error('quem foi escolhido nao entrou');
  A.finish({dataset:{r:'draw'}});
});
step('empate com fila maior que um lado: os dois rodam, o maximo que der (D-136)',()=>{
  const salvo=S;S=defState();A.demo();A.startRacha();
  const l=L(),lv=l.live;
  lv.presentIds=l.players.filter(p=>!p.gk).slice(0,14).map(p=>p.id).concat(l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id));
  lv.gkToday=l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id);
  A.toTimes();A.startJogo();
  try{
    if(filaDe(lv).length!==6)throw new Error('cenario pede fila de 6, veio '+filaDe(lv).length);
    const A0=lv.teams[0].ids.slice(),B0=lv.teams[1].ids.slice(),F0=filaDe(lv).slice();
    A.startMatch();A.finish({dataset:{r:'draw'}});                           // empate: a fila tem mais que um lado -> A sai inteiro, B roda 2
    const lin=ids=>ids.filter(id=>!ehGkHoje(lv,id));
    if(lin(A0).some(id=>lv.teams[0].ids.includes(id)))throw new Error('A devia sair inteiro: '+lv.teams[0].ids);
    if(lin(B0).filter(id=>lv.teams[1].ids.includes(id)).length!==2)throw new Error('B devia rodar 2 (o que sobrou da fila): '+lv.teams[1].ids);
    if(!F0.slice(0,6).every(id=>lv.teams[0].ids.includes(id)||lv.teams[1].ids.includes(id)))throw new Error('a fila inteira devia entrar');
    if(!(lv.ult&&lv.ult.rodou.length===2))throw new Error('o resumo devia dizer que os dois rodaram');
    if(podeTrocarFica(lv))throw new Error('com os dois rodando nao ha "trocar quem fica"');
  }finally{S=salvo;render()}
});
step('primeira partida empatada: da para trocar qual lado fica (D-136)',()=>{
  const salvo=S;S=defState();A.demo();A.startRacha();
  const l=L(),lv=l.live;
  lv.presentIds=l.players.filter(p=>!p.gk).slice(0,12).map(p=>p.id).concat(l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id));
  lv.gkToday=l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id);
  A.toTimes();A.startJogo();
  try{
    const A0=lv.teams[0].ids.slice(),B0=lv.teams[1].ids.slice(),F0=filaDe(lv).slice();
    A.startMatch();A.finish({dataset:{r:'draw'}});                           // empate na primeira: a regua empata, o app tira o A
    if(lv.teams[1].ids.join()!==B0.join())throw new Error('na primeira, o app deixa o B');
    if(!podeTrocarFica(lv))throw new Error('devia oferecer a troca');
    render();const h=els['#app'].innerHTML;
    if(!/data-a="trocaFica"/.test(h)||!/trocar: fica o Time A/.test(h))throw new Error('faltou o botao "trocar: fica o Time A"');
    A.trocaFica();
    if(lv.teams[0].ids.join()!==A0.join())throw new Error('depois da troca, A devia estar como antes: '+lv.teams[0].ids);
    const lin=ids=>ids.filter(id=>!ehGkHoje(lv,id));
    if(lin(B0).some(id=>lv.teams[1].ids.includes(id)))throw new Error('depois da troca, B devia ter rodado: '+lv.teams[1].ids);
    if(!F0.slice(0,4).every(id=>lv.teams[1].ids.includes(id)))throw new Error('a fila devia ter entrado no B');
    if(filaDe(lv).slice().sort().join()!==lin(B0).slice().sort().join())throw new Error('a fila agora e a linha do B');
    if(!(lv.lastStay&&lv.lastStay.length===1&&lv.lastStay[0]===0))throw new Error('lastStay devia ser A');
    render();if(!/trocar: fica o Time B/.test(els['#app'].innerHTML))throw new Error('a troca devia continuar disponivel, agora para o B');
    A.trocaFica();
    if(lv.teams[1].ids.join()!==B0.join()||lin(A0).some(id=>lv.teams[0].ids.includes(id)))throw new Error('trocar de novo volta ao primeiro giro');
    if(!L().matches.length)throw new Error('a partida registrada nao pode sumir na troca');
    A.voltarPartida();
    if(lv.teams[0].ids.join()!==A0.join()||lv.teams[1].ids.join()!==B0.join()||!lv.cur)throw new Error('o Voltar a partida ainda funciona depois da troca');
  }finally{S=salvo;render()}
});
step('empate com fila curta: fica o lado que esta ha menos tempo em quadra, o outro roda o que a fila repoe',()=>{
  const salvo=S;S=defState();A.demo();A.startRacha();
  const l=L(),lv=l.live;
  lv.presentIds=l.players.filter(p=>!p.gk).slice(0,10).map(p=>p.id).concat(l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id));
  lv.gkToday=l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id);
  A.toTimes();A.startJogo();
  try{
    if(filaDe(lv).length!==2)throw new Error('cenario pede fila de 2');
    A.startMatch();A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});     // A vence: B roda 2
    const B1=lv.teams[1].ids.slice(),A1=lv.teams[0].ids.slice();
    A.startMatch();A.finish({dataset:{r:'draw'}});                           // empate: A esta ha mais tempo -> roda 2; B fica
    if(lv.teams[1].ids.join()!==B1.join())throw new Error('quem esta ha menos tempo (B) devia ficar');
    if(A1.filter(id=>!ehGkHoje(lv,id)).filter(id=>lv.teams[0].ids.includes(id)).length!==2)throw new Error('A devia rodar 2: '+lv.teams[0].ids);
    if(!(lv.lastStay&&lv.lastStay.length===1&&lv.lastStay[0]===1))throw new Error('lastStay devia ser B');
  }finally{S=salvo;render()}
});
step('quem entrou no meio da partida e perdeu volta para a fila sem perder a vez; quem entrou e ganhou fica (D-129)',()=>{
  const salvo=S;S=defState();A.demo();A.startRacha();
  const l=L(),lv=l.live;
  lv.presentIds=l.players.filter(p=>!p.gk).slice(0,13).map(p=>p.id).concat(l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id));
  lv.gkToday=l.players.filter(p=>p.gk).slice(0,2).map(p=>p.id);
  A.toTimes();A.startJogo();
  try{
    const f0=filaDe(lv);if(f0.length!==5)throw new Error('cenario pede fila de 5');
    A.startMatch();const c=lv.cur;
    const out=c.lineups[1].find(id=>!ehGkHoje(lv,id)),inn=f0[0];
    A.doSub({dataset:{s:'1',out,id:inn}});                       // o 1º da fila entra no lugar de alguem do lado B
    if(!lv.teams[1].ids.includes(inn)||filaDe(lv)[filaDe(lv).length-1]!==out)throw new Error('a troca devia valer para o lado e mandar quem saiu para o fim');
    A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});       // B perde inteiro (fila repoe 4): quem entrou volta ao lugar 1
    if(filaDe(lv)[0]!==inn)throw new Error('quem entrou no meio e perdeu devia voltar para a frente da fila: '+filaDe(lv).map(id=>nameOf(l,id)));
    if(Object.keys(lv.pref||{}).length)throw new Error('a preferencia acaba no fim da partida');
    /* agora entra de novo, o lado ganha: fica como qualquer um */
    A.startMatch();const c2=lv.cur;
    const out2=c2.lineups[0].find(id=>!ehGkHoje(lv,id));
    A.doSub({dataset:{s:'0',out:out2,id:inn}});
    A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});
    if(!lv.teams[0].ids.includes(inn))throw new Error('quem entrou e ganhou fica no lado');
  }finally{S=salvo;render()}
});
step('nome inteiro no chip, com a fonte um degrau menor nos nomes longos (D-129)',()=>{
  if(tamNome('Igor')!==''||tamNome('Guilherme Alves')!==''||tamNome('Guilherme Almeida')!=='n3')throw new Error('a fonte so desce a partir de 16 letras');
});
step('sem ninguem na fila, os dois lados entram menores e iguais',()=>{
  const lv=L().live;
  filaDe(lv).slice().forEach(id=>A.leaveDo({dataset:{id,modo:'foi'}}));
  const x=lv.teams[1].ids[0];A.leaveDo({dataset:{id:x,modo:'foi'}});
  A.startMatch();
  const c=L().live.cur;
  if(c.lineups[0].length!==c.lineups[1].length)throw new Error('lados desiguais sem fila');
  if(c.lineups[0].length!==4)throw new Error('esperava 4v4, veio '+c.lineups[0].length);
  A.finish({dataset:{r:'draw'}});
});
console.log('\n[smoke] as opinioes que um membro deu: so o admin ve (D-124)');
step('ficha: admin ve o botao com a contagem; a folha lista por posicao; nao-admin nem ve o botao nem abre',()=>{
  S=defState();A.demo();const l=L();
  S.me.name='tester';l.players[0].owner='tester';
  const eu=euId(l);if(!eu)throw new Error('faltou vincular o usuario logado a um jogador');
  const me=P(l,eu);me.role='admin';
  const alvo=l.players.find(p=>p.id!==eu),alvo2=l.players.find(p=>p.id!==eu&&p.id!==alvo.id);
  alvo.L.op=(alvo.L.op||[]).filter(o=>o.by!==eu).concat([{e:1700,by:eu,ts:Date.now()}]);
  alvo2.G.op=(alvo2.G.op||[]).filter(o=>o.by!==eu).concat([{e:null,by:eu,ts:Date.now()}]);
  const dadas=opinioesDadas(l,eu);
  if(dadas.length<2||!dadas.some(x=>x.pid===alvo.id&&x.r==='L'&&x.e===1700)||!dadas.some(x=>x.pid===alvo2.id&&x.r==='G'&&x.e===null))throw new Error('opinioesDadas nao achou as duas');
  A.pSheet({dataset:{id:eu}});
  let h=$('#sheet').innerHTML;
  if(!h.includes('data-a="opDe"')||!h.includes('('+dadas.length+')'))throw new Error('admin devia ver o botao com a contagem');
  A.opDe({dataset:{id:eu}});h=$('#sheet').innerHTML;
  if(!h.includes(alvo.name)||!h.includes(alvo2.name)||!h.includes('não sabe')||!h.includes('🧤 Gol')||!h.includes('Linha'))throw new Error('a folha devia listar as duas opinioes por posicao');
  if(!h.includes('valem na entrada'))throw new Error('admin: as opinioes valem');
  /* D-194: nota a 4+ divisões da entrada da pessoa fica marcada; e a ficha mostra quantas de cada patente, para qualquer papel */
  {const outros=l.players.filter(p=>p.id!==eu&&p.id!==alvo.id).slice(0,3);
   alvo.L.op=outros.map(o=>({e:1500,by:o.id,ts:Date.now()})).concat([{e:1100,by:eu,ts:Date.now()}]);outros.forEach(o=>o.role='lancador');
   rebuildAll(l);A.opDe({dataset:{id:eu}});const h2=$('#sheet').innerHTML;
   if(!/oprow2 destoa/.test(h2)||!/\d divisões abaixo da opinião média/.test(h2))throw new Error('Ferro contra três Prata devia estar marcado como destoante');
   A.opDe({dataset:{id:outros[0].id}});if(/oprow2 destoa/.test($('#sheet').innerHTML))throw new Error('Prata igual à entrada não destoa');
   me.role='moderador';A.pSheet({dataset:{id:alvo.id}});const h3=$('#sheet').innerHTML;   // moderador: vê o consolidado (D-197); a nota dele ainda vale
   if(!/class="opcnt"/.test(h3)||!/Prata <b class="num">3<\/b>/.test(h3)||!/Ferro <b class="num">1<\/b>/.test(h3))throw new Error('a ficha devia dizer quantas de cada patente, para moderador');
   if(outros.some(o=>h3.indexOf(o.name)>=0&&h3.indexOf(o.name)>h3.indexOf('opcnt')))throw new Error('o consolidado não leva nome');
   me.role='lancador';A.pSheet({dataset:{id:alvo.id}});const h4=$('#sheet').innerHTML;   // lançador e jogador: só "4 opiniões" e a entrada (D-197)
   if(/class="opcnt"/.test(h4)||/Ferro <b class="num">/.test(h4))throw new Error('lançador não devia ver quantas de cada patente');
   if(!/4 opiniões/.test(h4))throw new Error('lançador devia ver a contagem');
   me.role='admin';}
  me.role='jogador';A.opDe({dataset:{id:eu}});h=$('#sheet').innerHTML;
  if(h.includes('não valem'))throw new Error('quem nao e admin nao abre a folha');
  me.role='admin';const outro=alvo;outro.role='jogador';A.opDe({dataset:{id:outro.id}});h=$('#sheet').innerHTML;
  if(!h.includes('não valem'))throw new Error('membro que hoje e Jogador: a folha diz que as opinioes dele nao valem');
  me.role='lancador';A.pSheet({dataset:{id:alvo2.id}});
  if($('#sheet').innerHTML.includes('data-a="opDe"'))throw new Error('lancador nao ve o botao');
  me.role='admin';
});
step('ficha: quem deu qual opiniao so o admin ve; os outros veem a contagem e o aviso (D-125)',()=>{
  const l=L(),eu=euId(l),me=P(l,eu);
  const autor=l.players.find(p=>p.id!==eu&&p.role!=='jogador')||l.players.find(p=>p.id!==eu);autor.role='lancador';
  const alvo=l.players.find(p=>p.id!==eu&&p.id!==autor.id);
  alvo.L.op=[{by:autor.id,e:1700,ts:1},{by:eu,e:1500,ts:2}];rebuildAll(l);
  /* ninguém vê opinião individual na ficha, nem o admin: fica a contagem; o admin tem o botão da D-124 */
  ['admin','lancador'].forEach(papel=>{me.role=papel;A.pSheet({dataset:{id:alvo.id,r:'L'}});const h=$('#sheet').innerHTML;
    const painel=h.slice(h.indexOf('opiniões</div>'));
    if(painel.includes(autor.name))throw new Error(papel+' nao pode ver quem deu cada opiniao na ficha');
    if(!h.includes('2 opiniões'))throw new Error(papel+': a contagem tem que ficar');
    if(h.includes('data-a="opSet"')||h.includes('data-a="opIr"'))throw new Error(papel+': sem escada nem botao de opinar na ficha (D-127/D-196)');
    if((papel==='admin')!==h.includes('data-a="opDe"'))throw new Error('o botao das opinioes dadas e so do admin')});
  me.role='admin';alvo.L.op=[];rebuildAll(l);
});
step('minhas opinioes: a lista de baixo ordena sem opiniao > Diamante … Ferro > nao sei (D-126)',()=>{
  const l=L(),eu=euId(l),me=P(l,eu);me.role='lancador';
  const gente=l.players.filter(p=>p.id!==eu&&!p.gk).slice(0,4);if(gente.length<4)throw new Error('cenario pede 4 de linha');
  gente.forEach(p=>p.L.op=(p.L.op||[]).filter(o=>o.by!==eu));
  gente[0].L.op.push({by:eu,e:null,ts:1});                 // não sei
  gente[1].L.op.push({by:eu,e:stepMid(13),ts:1});          // Diamante
  gente[2].L.op.push({by:eu,e:stepMid(1),ts:1});           // Ferro
  /* gente[3]: sem opinião */
  S.ui.opRole='L';OPV.ordem=[];A.opSheet();
  const h=$('#sheet').innerHTML,lista=h.slice(h.indexOf('class="oplist"'));
  const pos=p=>lista.indexOf('>'+p.name+'<')>=0?lista.indexOf('>'+p.name+'<'):lista.indexOf(p.name);
  const semOp=l.players.filter(p=>p.id!==eu&&!p.gk&&!(p.L.op||[]).some(o=>o.by===eu));
  const ultimoSem=Math.max(...semOp.map(pos));
  if(!(ultimoSem<pos(gente[1])&&pos(gente[1])<pos(gente[2])&&pos(gente[2])<pos(gente[0])))
    throw new Error('ordem errada: sem opiniao '+ultimoSem+' < Diamante '+pos(gente[1])+' < Ferro '+pos(gente[2])+' < nao sei '+pos(gente[0]));
  /* a descricao aparece no cartao, abaixo do nome (D-128) */
  gente[3].bio='amigo do Matheus';A.opIr({dataset:{pid:gente[3].id,r:'L'}});   // abre no cartao DELE
  const h2=$('#sheet').innerHTML,card=h2.slice(h2.indexOf('class="opcard"'),h2.indexOf('class="opnav"'));
  if(!card.includes(gente[3].name)||!card.includes('amigo do Matheus'))throw new Error('o cartao da pessoa devia mostrar a descricao dela');
  delete gente[3].bio;
  gente.forEach(p=>p.L.op=p.L.op.filter(o=>o.by!==eu));rebuildAll(l);me.role='admin';closeSheet();
});

console.log('\n[smoke] arquivar em vez de remover; ficha por blocos; ajustes por papel (D-128)');
step('arquivar guarda tudo: some do elenco, historico e opinioes ficam, reativar devolve; apagar so sem historico',()=>{
  S=defState();A.demo();const l=L();S.me.name='tester';l.players[0].owner='tester';l.players[0].role='admin';
  const eu=euId(l),me=P(l,eu);
  /* um racha rapido para haver partida e sessao no historico */
  A.startRacha();l.players.slice(0,12).forEach(q=>A.pres({dataset:{id:q.id}}));A.toTimes();A.startJogo();
  A.startMatch();A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});A.endRacha();closeSheet();
  const p=l.players.find(x=>x.id!==eu&&x.L.games>0);if(!p)throw new Error('cenario pede alguem com partidas');
  const alvo=l.players.find(x=>x.id!==eu&&x.id!==p.id);
  p.role='lancador';alvo.L.op=[{by:p.id,e:1700,ts:1}];rebuildAll(l);
  if(!alvo.L.def)throw new Error('a opiniao do futuro arquivado devia valer antes');
  const nM=l.matches.length,nome=p.name,elo=p.L.elo,nJog=l.players.length;
  A.pSheet({dataset:{id:p.id}});let h=$('#sheet').innerHTML;
  if(!h.includes('data-a="arquivar"')||h.includes('data-a="delPlayer"'))throw new Error('com historico: arquivar sim, apagar nao');
  A.arquivar({dataset:{id:p.id}});
  if(!P(l,p.id)||!P(l,p.id).arq)throw new Error('devia continuar no cadastro, marcado como arquivado');
  if(l.players.length!==nJog||l.matches.length!==nM||nameOf(l,p.id)!==nome)throw new Error('arquivar nao pode apagar nada');
  if(alvo.L.def)throw new Error('quem saiu nao conta: a opiniao dele deixa de valer');
  A.startRacha();if(viewPresenca(l,l.live).includes('data-id="'+p.id+'"'))throw new Error('arquivado nao aparece na presenca');
  A.lateSheet();if($('#sheet').innerHTML.includes('data-id="'+p.id+'"'))throw new Error('arquivado nao aparece no "Chegou"');
  A.cancelRacha();
  S.ui.tab='ranking';if(viewEscada(l).includes('data-id="'+p.id+'"'))throw new Error('arquivado nao aparece na escada');
  S.ui.opRole='L';OPV.ordem=[];A.opSheet();if($('#sheet').innerHTML.includes(p.name))throw new Error('arquivado nao aparece em Minhas opinioes');
  if(!viewCfgBody(l).includes('data-a="pSheet" data-id="'+p.id+'"'))throw new Error('ajustes devia listar o arquivado');
  A.pSheet({dataset:{id:p.id}});h=$('#sheet').innerHTML;
  if(!h.includes('data-a="reativar"')||!h.includes('arquivado'))throw new Error('ficha do arquivado devia ter Reativar');
  A.reativar({dataset:{id:p.id}});
  if(P(l,p.id).arq)throw new Error('reativar nao tirou a marca');
  if(P(l,p.id).L.elo!==elo)throw new Error('o nivel dele voltou diferente: '+P(l,p.id).L.elo+' vs '+elo);
  if(!alvo.L.def)throw new Error('reativado: a opiniao dele volta a valer');
  if(!l.log.some(e=>e.a==='arquivar')||!l.log.some(e=>e.a==='reativar'))throw new Error('log');
  A.delPlayer({dataset:{id:p.id}});if(!P(l,p.id))throw new Error('apagar com historico tem que ser recusado');
  const novo=mkPlayer(l,'Engano',null,false,eu);l.players.push(novo);
  A.pSheet({dataset:{id:novo.id}});if(!$('#sheet').innerHTML.includes('data-a="delPlayer"'))throw new Error('sem historico: apagar aparece');
  A.delPlayer({dataset:{id:novo.id}});if(P(l,novo.id))throw new Error('sem historico devia apagar');
  alvo.L.op=[];rebuildAll(l);closeSheet();
});
step('ficha: nome e descricao no cabecalho (quem lanca); gol, permissao e arquivar so admin; grava no toque, sem Salvar (D-215); "Sou eu" so sem perfil',()=>{
  const l=L(),eu=euId(l),me=P(l,eu);me.role='admin';
  const p=l.players.find(x=>x.id!==eu);
  A.pSheet({dataset:{id:p.id}});let h=$('#sheet').innerHTML;
  const at=s=>{const i=h.indexOf(s);if(i<0)throw new Error('faltou na ficha: '+s);return i};
  if(!(at('aria-label="nome do jogador"')<at('class="lv2"')&&at('class="lv2"')<at('class="stat four"')&&at('class="stat four"')<at('data-a="pdGk"')&&at('data-a="pStats"')<at('data-a="pdGk"')&&at('data-a="pdGk"')<at('>Admin</div>')&&at('>Admin</div>')<at('data-a="arquivar"')))throw new Error('ordem da ficha errada');
  if(h.includes('>Cadastro<'))throw new Error('sem bloco "Cadastro": o nome se edita no proprio nome');
  if(h.includes('data-a="pdSave"'))throw new Error('ficha grava no toque: sem botao Salvar (D-215)');
  /* o interruptor e a permissao valem no toque, e a folha fica aberta */
  {const g0=!!p.gk;A.pdGk();if(!!P(l,p.id).gk===g0)throw new Error('costuma ir ao gol nao gravou no toque');
   if(!$('#sheet').innerHTML.includes('data-a="pdGk"'))throw new Error('a ficha fechou depois do toque');A.pdGk();
   const r0=p.role||'jogador';A.pdRole({dataset:{r:'moderador'}});if(P(l,p.id).role!=='moderador')throw new Error('permissao nao gravou no toque');
   A.pdRole({dataset:{r:r0}});if((P(l,p.id).role||'jogador')!==r0)throw new Error('permissao nao voltou');
   A.pSheet({dataset:{id:p.id}});h=$('#sheet').innerHTML}
  /* da ficha para os numeros da pessoa na aba Stats (D-215) */
  A.pStats({dataset:{id:p.id}});if(S.ui.tab!=='stats'||S.ui.statsWho!==p.id||S.ui.statsTab!=='jogador')throw new Error('Ver numeros nao abriu o Stats da pessoa');
  S.ui.tab='ranking';A.pSheet({dataset:{id:p.id}});h=$('#sheet').innerHTML;
  if(!h.includes('Permissão'))throw new Error('admin ve a permissao');
  if(h.includes('>Sou eu<'))throw new Error('quem ja tem perfil vinculado nao ve "Sou eu"');
  /* lancador: edita nome e descricao, e so isso */
  me.role='lancador';A.pSheet({dataset:{id:p.id}});h=$('#sheet').innerHTML;
  if(!h.includes('aria-label="nome do jogador"')||!h.includes('aria-label="descrição"')||!h.includes('data-a="pdGk"'))throw new Error('lancador edita nome, descricao e habito de gol');
  if(h.includes('Permissão')||h.includes('data-a="arquivar"')||h.includes('>Admin</div>'))throw new Error('lancador nao ve permissao, arquivar nem bloco admin');
  PD.bio='amigo do Matheus';const gk0=!!P(l,p.id).gk;PD.gk=!gk0;A.pdSave();
  if(P(l,p.id).bio!=='amigo do Matheus')throw new Error('descricao nao salvou');
  if(!!P(l,p.id).gk===gk0)throw new Error('lancador muda o habito de gol');
  if(!l.log.some(e=>e.a==='bio'&&e.pid===p.id))throw new Error('descricao sem log');
  P(l,p.id).gk=gk0;
  /* moderador: como o lancador aqui (arquivar e permissao sao do admin) */
  me.role='moderador';A.pSheet({dataset:{id:p.id}});h=$('#sheet').innerHTML;
  if(!h.includes('data-a="pdGk"')||h.includes('data-a="arquivar"')||h.includes('Permissão'))throw new Error('moderador muda gol, nao arquiva, nao da permissao');
  PD=null;closeSheet();
  /* jogador: le a descricao, sem campo; "Sou eu" so sem perfil */
  me.role='jogador';A.pSheet({dataset:{id:p.id}});h=$('#sheet').innerHTML;
  if(h.includes('aria-label="descrição"')||!h.includes('amigo do Matheus'))throw new Error('jogador le a descricao, sem editar');
  if(h.includes('>Sou eu<'))throw new Error('com perfil vinculado nao ve "Sou eu"');
  me.owner=null;A.pSheet({dataset:{id:p.id}});h=$('#sheet').innerHTML;
  if(!h.includes('>Sou eu<'))throw new Error('sem perfil vinculado, "Sou eu" aparece');
  me.owner='tester';me.role='admin';delete P(l,p.id).bio;closeSheet();
});
step('novo jogador: descricao opcional no cadastro',()=>{
  const l=L();A.addPlayer();
  if(!$('#sheet').innerHTML.includes('id="pb"'))throw new Error('a folha de novo jogador devia ter o campo de descricao');
  ['#pn','#ps','#pg','#pb'].forEach(k=>els[k]=new El(k));
  els['#pn'].value='Bruninho';els['#ps'].value='';els['#pg'].value='0';els['#pb'].value='  amigo do Matheus  ';
  A.savePlayer();
  const p=l.players.find(x=>x.name==='Bruninho');if(!p)throw new Error('nao cadastrou');
  if(p.bio!=='amigo do Matheus')throw new Error('descricao nao entrou no cadastro: '+p.bio);
  els['#pn'].value='Sem descrição';els['#pb'].value='';A.savePlayer();
  const q=l.players.find(x=>x.name==='Sem descrição');if(!q||q.bio!==undefined)throw new Error('descricao vazia nao vira campo');
  ['#pn','#ps','#pg','#pb'].forEach(k=>delete els[k]);
  l.players=l.players.filter(x=>x!==p&&x!==q);
});
step('minhas opinioes nao diz se a opiniao vale; ajustes de quem nao e admin so mostram, sem controles',()=>{
  const l=L(),eu=euId(l),me=P(l,eu);
  me.role='jogador';S.ui.opRole='L';OPV.ordem=[];A.opSheet();
  if($('#sheet').innerHTML.includes('passa a valer'))throw new Error('nao avisa que a opiniao nao vale');
  closeSheet();
  let h=viewCfgBody(l);
  if(/data-a="setVis"|data-a="toggleCfg"|data-cfg=|data-pat=|data-a="export"|data-a="import"/.test(h))throw new Error('jogador nao pode ver os controles dos ajustes');
  if(!h.includes('Formato')||!h.includes('data-a="setTheme"'))throw new Error('jogador ve formato e aparencia');
  me.role='admin';h=viewCfgBody(l);
  if(!/data-a="setVis"/.test(h)||!/data-cfg=/.test(h))throw new Error('admin continua com os controles');
});

console.log('\n[smoke] elenco no meio do racha: sair e voltar, goleiro que chega, refazer times (D-122)');
/* racha novo do zero: `line` de linha + `gk` goleiros presentes, times montados, pré-partida */
const rachaNovo=(line,gk)=>{S=defState();A.demo();const l=L();l.cfg.format=5;l.cfg.matchMode='curtas';
  l.players.forEach((p,i)=>p.gk=i<gk);A.startRacha();
  l.players.slice(0,gk+line).forEach(p=>A.pres({dataset:{id:p.id}}));A.toTimes();A.startJogo();return l.live};
step('foi embora em quadra + ↶: volta a presenca, ao time e a escalacao, e segue no racha',()=>{
  const lv=rachaNovo(11,2);A.startMatch();const c=lv.cur;
  const x=c.lineups[0][1],ti=lv.teams.findIndex(t=>t.ids.includes(x)),ix=lv.teams[ti].ids.indexOf(x);
  onDrop(x,{dataset:{dropZone:'leave'}});
  if(c.lineups[0].includes(x)||lv.presentIds.includes(x)||lv.teams[ti].ids.includes(x))throw new Error('nao saiu');
  A.undo();
  if(c.lineups[0][1]!==x)throw new Error('nao voltou a escalacao na mesma posicao');
  if(!lv.presentIds.includes(x)||(lv.leftIds||[]).includes(x))throw new Error('nao voltou a presenca');
  if(lv.teams[ti].ids[ix]!==x)throw new Error('nao voltou ao time na mesma posicao');
  A.finish({dataset:{r:'0'}});
  if(!viewProxima(L(),lv).includes(esc(nameOf(L(),x))))throw new Error('sumiu da tela da proxima partida');
});
step('goleiro do rodizio que foi embora em quadra + ↶: volta ao rodizio e ao gol',()=>{
  const lv=rachaNovo(12,2);A.startMatch();const c=lv.cur;const g=c.gks[0],pool=lv.gkPool.slice();
  onDrop(g,{dataset:{dropZone:'leave'}});
  if(lv.gkPool.includes(g)||c.gks[0])throw new Error('nao saiu do rodizio');
  A.undo();
  if(c.gks[0]!==g||JSON.stringify(lv.gkPool)!==JSON.stringify(pool)||!lv.gkToday.includes(g))throw new Error('nao voltou ao rodizio: '+lv.gkPool);
});
step('goleiro posto no gol na mao foi embora: a escolha cai e o goleiro que esperava volta ao gol',()=>{
  const lv=rachaNovo(12,3),l=L();const pair=(lv.nextPair||suggestPair(l,lv)).slice();
  const g=filaDe(lv).find(id=>ehGkHoje(lv,id)),g0=escalPre(l,lv,pair).gks[0];
  if(!g)throw new Error('cenario pede um goleiro esperando na fila');
  onDrop(g,{dataset:{dropPlayer:g0}});
  if(escalPre(l,lv,pair).gks[0]!==g)throw new Error('o goleiro da fila devia estar no gol');
  A.leaveDo({dataset:{id:g,modo:'foi'}});
  if(lv.nextGks)throw new Error('a escolha manual devia cair');
  if(escalPre(l,lv,pair).gks[0]!==g0)throw new Error('sem ele, o goleiro que esperava volta ao gol: '+escalPre(l,lv,pair).gks);
  A.startMatch();const c=lv.cur;
  if(c.lineups[0].includes(g)||c.lineups[1].includes(g)||c.gks.includes(g))throw new Error('quem foi embora entrou em quadra');
  if(c.gks.filter(Boolean).length!==2)throw new Error('cada lado com o seu goleiro: '+c.gks);
});
step('rodizio (um goleiro so): alguem do lado improvisa no gol e a frente da fila entra na vaga da linha (nao 4v5)',()=>{
  const lv=rachaNovo(13,1),l=L();const pair=(lv.nextPair||suggestPair(l,lv)).slice();
  if(!comRodizio(lv))throw new Error('com um goleiro so ele reveza');
  const sd=escalPre(l,lv,pair).gks[0]?0:1,imp=lv.teams[pair[sd]].ids[0],f0=filaDe(lv)[0];
  A.prePick({dataset:{id:imp}});A.prePick({dataset:{id:escalPre(l,lv,pair).gks[sd]}});
  if(escalPre(l,lv,pair).gks[sd]!==imp)throw new Error('nao improvisou: '+escalPre(l,lv,pair).gks);
  if(!lv.teams[pair[sd]].ids.includes(f0))throw new Error('a frente da fila devia entrar na vaga de linha');
  A.startMatch();const c=lv.cur;
  if(c.gks[sd]!==imp)throw new Error('o improvisado nao esta no gol');
  if(c.lineups[sd].filter(id=>id!==imp).length!==4)throw new Error('largou com a linha incompleta: '+c.lineups[sd].length);
  A.finish({dataset:{r:'draw'}});
});
step('goleiro que chega no racha de goleiros fixos: vai para a fila com o 🧤 e entra no gol de quem perder',()=>{
  const lv=rachaNovo(11,2),l=L();
  if(comRodizio(lv))throw new Error('o cenario pede goleiros fixos');
  const novo=l.players.find(p=>!lv.presentIds.includes(p.id));
  A.lateIn({dataset:{id:novo.id}});A.lateGk({dataset:{id:novo.id}});
  if((lv.gkPool||[]).length)throw new Error('entrou num rodizio inexistente');
  if(!ehGkHoje(lv,novo.id)||filaDe(lv)[filaDe(lv).length-1]!==novo.id)throw new Error('devia estar no fim da fila, marcado como goleiro');
  const gB=lv.teams[1].ids.find(id=>ehGkHoje(lv,id));
  A.startMatch();const c=lv.cur;
  if(c.lineups[0].length!==c.lineups[1].length)throw new Error('largou '+c.lineups[0].length+'v'+c.lineups[1].length);
  A.finish({dataset:{r:'0'}});                                  // B perdeu: o goleiro que esperava entra no gol de B, o de B vai para a fila
  const tB=lv.teams[1];
  if(!tB.ids.includes(novo.id)||tB.ids.includes(gB))throw new Error('o goleiro da fila devia entrar no gol de quem perdeu: '+tB.ids);
  if(!filaDe(lv).includes(gB)||!ehGkHoje(lv,gB))throw new Error('o goleiro que saiu espera na fila, com o 🧤');
  A.startMatch();
  if(lv.cur.gks[1]!==novo.id)throw new Error('quem chegou com o 🧤 devia ser o goleiro do lado: '+lv.cur.gks);
  if(lv.cur.lineups[0].length!==lv.cur.lineups[1].length)throw new Error('largou '+lv.cur.lineups[0].length+'v'+lv.cur.lineups[1].length);
  A.finish({dataset:{r:'draw'}});
});
step('aviso de time incompleto vale para os dois lados',()=>{
  const lv=rachaNovo(12,2),l=L();A.startMatch();const c=lv.cur;
  onDrop(c.gks[1],{dataset:{dropZone:'leave'}});          // o lado DIREITO ficou com um a menos
  if(!viewJogo(l,lv).includes('incompleto'))throw new Error('lado direito curto e a tela nao avisou');
});
step('refazer times no meio do racha: o "🧤 fica" e o goleiro do time antigo nao passam para o time novo de mesmo numero',()=>{
  const lv=rachaNovo(12,2),l=L();A.startMatch();A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});
  A.teamsBack();A.balance();A.startJogo();
  if(lv.lastStay||lv.lastGks||lv.nextGks)throw new Error('estado da rodada antiga sobreviveu ao refazer');
  const gp=planGks(l,lv,suggestPair(l,lv));
  if(gp.fica.some(Boolean))throw new Error('time recem-montado com "🧤 fica"');
});

console.log('\n[smoke] pré-partida com a gramática da partida ao vivo: 🧤, vaga e nomes como slots (D-123)');
const parPre_=(lv,l)=>(lv.nextPair||suggestPair(l,lv)).slice();
step('rodizio (um goleiro): de fora (fila) sobre o 🧤 = goleiro so desta partida; o do rodizio descansa e aparece na fila',()=>{
  const lv=rachaNovo(12,1),l=L();
  const novo=l.players.find(p=>!lv.presentIds.includes(p.id));A.lateIn({dataset:{id:novo.id}});A.lateFila({dataset:{id:novo.id}});
  const pair=parPre_(lv,l),e0=escalPre(l,lv,pair),sd=e0.gks[0]?0:1,g0=e0.gks[sd];
  onDrop(novo.id,{dataset:{dropPlayer:g0}});
  const e=escalPre(l,lv,pair);
  if(e.gks[sd]!==novo.id)throw new Error('quem veio de fora devia estar no gol: '+e.gks);
  if(lv.teams.some(t=>t.ids.includes(novo.id)))throw new Error('no rodizio o goleiro nao entra no time');
  if(!viewProxima(l,lv).includes('data-drop-player="fora:'+g0+'"'))throw new Error('o goleiro que descansa devia aparecer na fila');
  A.startMatch();if(lv.cur.gks[sd]!==novo.id||!lv.cur.lineups[sd].includes(novo.id))throw new Error('a largada nao respeitou o goleiro escolhido por toque');
  A.finish({dataset:{r:'draw'}});
});
step('goleiro fixo: toque no goleiro e depois no goleiro que espera na fila = trocam de lugar; tocar de novo desfaz',()=>{
  const lv=rachaNovo(12,3),l=L();const pair=parPre_(lv,l);   // 3 goleiros para 3 grupos: fixos; o time C espera na fila com o goleiro dele (D-140)const pair=parPre_(lv,l);
  const e0=escalPre(l,lv,pair),g0=e0.gks[0],desc=filaDe(lv).find(id=>ehGkHoje(lv,id));
  if(!desc)throw new Error('cenario precisa de goleiro esperando');
  A.prePick({dataset:{id:g0}});if(lv.sel!==g0)throw new Error('primeiro toque devia marcar');
  A.prePick({dataset:{id:'fora:'+desc}});
  if(escalPre(l,lv,pair).gks[0]!==desc||lv.sel)throw new Error('segundo toque devia por o outro no gol');
  if(!filaDe(lv).includes(g0)||!lv.teams[pair[0]].ids.includes(desc))throw new Error('com goleiro fixo, trocam de lugar: um no lado, outro na fila');
  A.prePick({dataset:{id:desc}});A.prePick({dataset:{id:'fora:'+g0}});
  if(escalPre(l,lv,pair).gks[0]!==g0)throw new Error('trocar de volta nao funcionou');
});
step('rodizio (um goleiro): de linha sobre o 🧤 = improvisa e a frente da fila entra na vaga; desfazer volta; a vaga aceita quem eu escolher',()=>{
  const lv=rachaNovo(12,1),l=L();const pair=parPre_(lv,l);
  const sd=escalPre(l,lv,pair).gks[0]?0:1,imp=lv.teams[pair[sd]].ids[1],f0=filaDe(lv)[0],f2=filaDe(lv)[2];
  A.prePick({dataset:{id:imp}});A.prePick({dataset:{id:escalPre(l,lv,pair).gks[sd]}});
  const e=escalPre(l,lv,pair);if(e.gks[sd]!==imp)throw new Error('nao improvisou');
  if(!lv.teams[pair[sd]].ids.includes(f0))throw new Error('a frente da fila devia entrar na vaga do improvisado');
  A.preUndo();
  if(lv.teams[pair[sd]].ids.includes(f0)||escalPre(l,lv,pair).gks[sd]===imp)throw new Error('desfazer devia voltar o gol e a vaga');
  A.setPreGk({dataset:{sd:String(sd),id:imp}});                   // pela folha: improvisa sem preencher
  const h=viewProxima(l,lv);if(!h.includes('data-drop-slot="vaga:'+sd+'"'))throw new Error('a vaga do improvisado devia aparecer');
  A.prePick({dataset:{id:'fora:'+f2}});A.prePick({dataset:{slot:'vaga',s:String(sd)}});
  if(!lv.teams[pair[sd]].ids.includes(f2))throw new Error('toque em quem esta fora + toque na vaga devia por ele no lado');
  A.startMatch();const c=lv.cur;
  if(c.gks[sd]!==imp||!c.lineups[sd].includes(f2)||c.lineups[sd].filter(id=>id!==imp).length!==4)throw new Error('largada errada: '+c.lineups.map(x=>x.length)+' gk '+c.gks);
  A.finish({dataset:{r:'draw'}});
});
step('goleiro fixo: de fora sobre o goleiro = entra no time no lugar dele e e o goleiro; o antigo vai para a fila',()=>{
  const lv=rachaNovo(11,2),l=L();const pair=parPre_(lv,l);
  const g0=escalPre(l,lv,pair).gks[0],ti=pair[0],ix=lv.teams[ti].ids.indexOf(g0),f0=filaDe(lv)[0];
  onDrop(f0,{dataset:{dropPlayer:g0}});
  if(lv.teams[ti].ids[ix]!==f0||lv.teams[ti].ids.includes(g0))throw new Error('devia trocar de lugar no time');
  if(!filaDe(lv).includes(g0)||!ehGkHoje(lv,g0)||!ehGkHoje(lv,f0))throw new Error('o antigo vai para a fila com o 🧤; o novo ganha o 🧤 do dia');
  if(escalPre(l,lv,pair).gks[0]!==f0)throw new Error('o novo devia estar no gol');
  A.startMatch();if(lv.cur.gks[0]!==f0||lv.cur.lineups[0].length!==5||lv.cur.lineups[1].length!==5)throw new Error('largada errada');
  A.finish({dataset:{r:'draw'}});
});
step('goleiro fixo: de linha sobre o 🧤 do mesmo lado = trocam de papel so nesta partida; 🧤 ⇄ 🧤 entre lados troca os goleiros de time',()=>{
  const lv=rachaNovo(11,2),l=L();const pair=parPre_(lv,l);
  const e0=escalPre(l,lv,pair),g0=e0.gks[0],lin=e0.escal[0].find(id=>id!==g0);
  A.prePick({dataset:{id:lin}});A.prePick({dataset:{id:g0}});
  const e1=escalPre(l,lv,pair);
  if(e1.gks[0]!==g0&&e1.gks[0]!==lin)throw new Error('?');
  if(e1.gks[0]!==lin||!e1.escal[0].includes(g0))throw new Error('de linha sobre o goleiro devia por o de linha no gol e o goleiro na linha');
  if(lv.teams[pair[0]].ids.length!==5)throw new Error('o time nao muda de tamanho');
  A.setPreGk({dataset:{sd:'0',id:'auto'}});
  const g1=escalPre(l,lv,pair).gks[1];
  A.prePick({dataset:{id:g0}});A.prePick({dataset:{id:g1}});
  const e2=escalPre(l,lv,pair);
  if(e2.gks[0]!==g1||e2.gks[1]!==g0)throw new Error('🧤 ⇄ 🧤 devia trocar os goleiros de lado: '+e2.gks);
  if(!lv.teams[pair[0]].ids.includes(g1)||!lv.teams[pair[1]].ids.includes(g0))throw new Error('com goleiro fixo a troca e de time');
});
step('sem fila, o lado curto mostra a vaga e larga 4v4; quem chega entra nela por toque',()=>{
  const lv=rachaNovo(8,2),l=L();const pair=parPre_(lv,l);
  if(filaDe(lv).length)throw new Error('cenario pede fila vazia');
  const x=lv.teams[pair[1]].ids.find(id=>!ehGkHoje(lv,id));A.leaveDo({dataset:{id:x,modo:'foi'}});
  const h=viewProxima(l,lv);
  if(!h.includes('data-drop-slot="vaga:1"'))throw new Error('a vaga tem que ficar a vista');
  A.startMatch();const c=lv.cur;
  if(c.lineups[0].length!==c.lineups[1].length||c.lineups[0].length!==4)throw new Error('sem fila os dois lados entram com 4: '+c.lineups.map(v=>v.length));
  A.finish({dataset:{r:'draw'}});
  const novo=l.players.find(p=>!lv.presentIds.includes(p.id));A.lateIn({dataset:{id:novo.id}});A.lateFila({dataset:{id:novo.id}});
  A.prePick({dataset:{slot:'vaga',s:'1'}});
  if(!lv.teams[pair[1]].ids.includes(novo.id))throw new Error('toque na vaga devia por quem chegou');
});
step('troca de lugar continua: linha ⇄ linha entre os lados, e linha ⇄ fila (definitiva)',()=>{
  const lv=rachaNovo(11,2),l=L();const pair=parPre_(lv,l);
  const e=escalPre(l,lv,pair),a=e.escal[0].find(id=>id!==e.gks[0]),b=e.escal[1].find(id=>id!==e.gks[1]);
  onDrop(a,{dataset:{dropPlayer:b}});
  if(!lv.teams[pair[0]].ids.includes(b)||!lv.teams[pair[1]].ids.includes(a))throw new Error('nao trocou entre os lados');
  const f=filaDe(lv)[0];A.prePick({dataset:{id:b}});A.prePick({dataset:{id:f}});
  if(!lv.teams[pair[0]].ids.includes(f)||!filaDe(lv).includes(b))throw new Error('nao trocou com a fila');
  A.prePick({dataset:{id:f}});A.toTeam({dataset:{i:'-1'}});
  if(lv.teams[pair[0]].ids.includes(f))throw new Error('toque no card "Fora" devia tirar do time');
  A.prePick({dataset:{slot:'gk',s:'0'}});A.toTeam({dataset:{i:'-1'}});   // marca num slot nao "se move"
});

step('na fila, arrastar um nome sobre o outro troca a ordem de entrada',()=>{
  const lv=rachaNovo(16,3),l=L();
  const f=filaDe(lv),x=f[0],y=f[3];
  onDrop('fora:'+x,{dataset:{dropPlayer:'fora:'+y}});
  const g=filaDe(lv);
  if(g[0]!==y||g[3]!==x)throw new Error('devia trocar de posicao na fila: '+g.indexOf(x)+'/'+g.indexOf(y));
  if(!viewProxima(l,lv).includes('data-drop-player="fora:'+x+'"'))throw new Error('x continua na fila como pessoa');
});
step('a fila e numerada e diz quem entra no proximo; quem chega vai para o fim; nome do lado sobre a fila sai e entra o primeiro',()=>{
  const lv=rachaNovo(15,3),l=L();
  const novo=l.players.find(p=>!lv.presentIds.includes(p.id));A.lateIn({dataset:{id:novo.id}});A.lateFila({dataset:{id:novo.id}});
  const f=filaDe(lv);if(f[f.length-1]!==novo.id)throw new Error('quem chegou vai para o fim da fila');
  const h=viewProxima(l,lv);
  if(!/entram no próximo/.test(h)||!/class="corte">depois</.test(h))throw new Error('a fila devia mostrar o corte de quem entra no proximo e quem espera mais um');
  if(/filapos/.test(h))throw new Error('a fila nao leva numero: o que importa e o corte (D-129)');
  const pair=parPre_(lv,l),e=escalPre(l,lv,pair),lin=e.escal[0].find(id=>id!==e.gks[0]),f0=f.find(id=>!ehGkHoje(lv,id));
  onDrop(lin,{dataset:{dropZone:'bench'}});
  if(lv.teams[pair[0]].ids.includes(lin)||!lv.teams[pair[0]].ids.includes(f0))throw new Error('devia sair para a fila e entrar o primeiro');
  const g=filaDe(lv);if(g[g.length-1]!==lin)throw new Error('quem sai vai para o fim');
});
console.log('\n[smoke] confirmacao de presenca pelo app: chamada, espera, quem e voce (D-165/D-166)');
step('ajustes: ligar a chamada, escolher o dia, vagas por papel; jogador ve so o resumo',()=>{
  S=defState();A.demo();const l=L();S.me.name='tester';l.players[0].owner='tester';l.players[0].role='admin';
  S.ui.tab='cfg';render();
  let h=els['#app'].innerHTML;
  if(!/Confirmação de presença/.test(h)||!/data-a="chamadaOn"/.test(h))throw new Error('faltou o card da chamada nos ajustes');
  if(/data-a="chamadaDow"/.test(h))throw new Error('desligada, nao mostra dia/hora');
  A.chamadaOn();h=els['#app'].innerHTML;
  if(!l.cfg.chamada.on||!/data-a="chamadaDow"/.test(h)||!/data-ch="linha"/.test(h))throw new Error('ligar nao abriu os campos');
  if(l.cfg.chamada.linha!==12||l.cfg.chamada.gol!==3)throw new Error('5v5 sugere 12 na linha + 3 no gol: '+l.cfg.chamada.linha+'/'+l.cfg.chamada.gol);
  A.chamadaDow({dataset:{i:'0',v:String(new Date().getDay())}});
  if(l.cfg.chamada.dias[0].dow!==new Date().getDay())throw new Error('dia nao gravou');
  /* mais de uma vez por semana (D-170): adiciona, aparece "Racha 1/2" e o ✕, tira */
  A.chamadaAddDia();h=els['#app'].innerHTML;
  if(l.cfg.chamada.dias.length!==2||!/Racha 2/.test(h)||!/data-a="chamadaDelDia"/.test(h))throw new Error('outro dia na semana');
  A.chamadaDow({dataset:{i:'1',v:'6'}});if(l.cfg.chamada.dias[1].dow!==6)throw new Error('dia do segundo racha');
  if(!/sáb/.test(chamadaResumo(l)))throw new Error('resumo lista os dois dias: '+chamadaResumo(l));
  A.chamadaDelDia({dataset:{i:'1'}});if(l.cfg.chamada.dias.length!==1)throw new Error('tirar o segundo dia');
  A.chamadaDelDia({dataset:{i:'0'}});if(l.cfg.chamada.dias.length!==1)throw new Error('o ultimo dia nao sai');
  l.players[0].role='jogador';render();h=els['#app'].innerHTML;
  if(/data-a="chamadaOn"/.test(h)||!/confirmação de presença/i.test(h))throw new Error('jogador devia ver so o resumo');
  l.players[0].role='admin';
  S.ui.tab='racha';l.cfg.chamada.on=false;render();
  if(!/data-a="tab" data-v="cfg"/.test(els['#app'].innerHTML))throw new Error('desligada: o admin ve o convite para ligar na aba Racha');
  l.players[0].role='jogador';render();
  if(/Confirmação de presença/.test(els['#app'].innerHTML))throw new Error('desligada: jogador nao ve nada');
  if(!/Sem racha marcado/.test(els['#app'].innerHTML))throw new Error('aba Racha vazia devia dizer "Sem racha marcado" (D-174)');
  l.players[0].role='admin';l.cfg.chamada.on=true;
});
step('aba Racha: abre N dias antes; Vou / Vou no gol; corte e espera; trocar de lista vai para o fim; jogador so mexe em si',()=>{
  const l=L(),c=l.cfg.chamada;S.ui.tab='racha';
  c.dias[0].dow=(new Date().getDay()+2)%7;c.abre=1;render();
  let h=els['#app'].innerHTML;
  if(!/Próximo racha/.test(h)||!/A lista abre \w{3} \d\d\/\d\d\./.test(h)||/data-a="vou"/.test(h))throw new Error('fechada devia mostrar so quando abre (0h: sem hora)');
  c.abreHora='20:30';render();h=els['#app'].innerHTML;
  if(!/A lista abre \w{3} \d\d\/\d\d · 20h30\./.test(h))throw new Error('fechada com hora de abrir devia dizer a hora (D-184): '+h.slice(h.indexOf('A lista abre'),h.indexOf('A lista abre')+40));
  if(!/data-ch="abreHora"/.test(cfgChamadaCard(l)))throw new Error('ajustes sem a hora em que a lista abre');
  c.abreHora='00:00';
  c.abre=4;render();h=els['#app'].innerHTML;
  if(!/data-a="vou" data-p="L"/.test(h)||!/data-a="vou" data-p="G"/.test(h))throw new Error('aberta sem os botoes Vou');
  const ch=proximaChamada(l);
  A.vou({dataset:{p:'L'}});
  if(l.rsvps.length!==1||l.rsvps[0].pid!==euId(l)||l.rsvps[0].papel!=='L'||l.rsvps[0].at!==undefined)throw new Error('vou nao confirmou (e nao pode inventar `at`)');
  h=els['#app'].innerHTML;
  if(!/Você vai na linha</.test(h)||/na linha · 1º/.test(h)||!/data-a="naoVou"/.test(h))throw new Error('depois de confirmar devia dizer "Você vai na linha", sem posicao (D-178)');
  const outros=l.players.filter(p=>p.id!==euId(l)&&!p.gk);
  outros.slice(0,12).forEach((p,i)=>confirmar(l,ch.dia,p.id,'L','tester',1000+i));
  const L1=listaChamada(l,ch.dia);
  if(L1.L.dentro.length!==12||L1.L.espera.length!==1)throw new Error('corte errado: '+L1.L.dentro.length+' dentro, '+L1.L.espera.length+' espera');
  if(L1.L.espera[0].pid!==euId(l))throw new Error('o ultimo a chegar (eu, carimbo de agora) e quem espera');
  render();h=els['#app'].innerHTML;
  if(/Linha 12\/12 \+1 na espera/.test(h)||!/Linha · <span class="num">12\/12<\/span>/.test(h)||!/Espera · <span class="num">1<\/span>/.test(h)||!/Você é o 1º da espera da linha/.test(h))throw new Error('contador so no titulo de cada lista (D-181), espera com o numero dela');
  if(h.indexOf('Gol · <span')<0||h.indexOf('Gol · <span')>h.indexOf('Linha · <span'))throw new Error('o gol vem antes da linha (D-169)');
  A.chamadaTroca({dataset:{id:euId(l),p:'G'}});
  const L2=listaChamada(l,ch.dia);
  if(L2.G.dentro.length!==1||L2.G.dentro[0].pid!==euId(l))throw new Error('troca nao levou ao gol');
  if(L2.L.espera.length||L2.L.dentro.length!==12)throw new Error('quem esperava devia subir');
  const meu=l.rsvps.find(r=>r.pid===euId(l));if(meu.at!==undefined)throw new Error('trocar de lista tem que zerar o carimbo');
  h=els['#app'].innerHTML;if(!/Você vai no gol</.test(h))throw new Error('estado depois da troca');
  A.naoVou();if(minhaChamada(l,ch.dia,euId(l)))throw new Error('nao vou nao tirou');
  if(!l.rsvps.some(r=>r.pid===euId(l)&&r.papel===null&&r.by==='tester'))throw new Error('sair fica registrado como evento (D-171)');
  const p=outros[0];l.players[0].role='jogador';
  A.chamadaTirar({dataset:{id:p.id}});
  if(!minhaChamada(l,ch.dia,p.id))throw new Error('jogador tirou outro da lista');
  A.chamadaChip({dataset:{id:p.id}});const shJ=els['#sheet'].innerHTML;
  if(/Tirar da lista/.test(shJ)||shJ.indexOf(p.name)<0||!/na linha · /.test(shJ))throw new Error('jogador ve a folha do outro so de leitura, com a linha do tempo (D-174): '+shJ.slice(0,200));
  l.players[0].role='admin';
  A.chamadaChip({dataset:{id:p.id}});if(!/Tirar da lista/.test(els['#sheet'].innerHTML))throw new Error('quem lanca abre a folha de qualquer um');
  A.chamadaTirar({dataset:{id:p.id}});
  if(minhaChamada(l,ch.dia,p.id))throw new Error('quem lanca nao tirou');
  closeSheet();els['#sheet'].innerHTML='';A.chamadaChip({dataset:{id:euId(l)}});   // quem saiu nao tem folha (nao esta em lista)
  if(/Tirar da lista/.test(els['#sheet'].innerHTML))throw new Error('quem saiu nao abre folha');
});
step('sem texto de ajuda parado (D-186): presenca, montagem, partida, proxima, painel, opinioes, quem e voce',()=>{
  const l=L(),h=els['#app'].innerHTML;
  const ruim=/Toque em quem chegou|marca goleiro|por time\.|Os dois primeiros começam|Não são de time nenhum|Todo mundo em quadra|toque no nome para corrigir|use a aba Jogos|toque para abrir a escada|divisões ganhas no período|Pense no que o|toque para ir|Toque no seu nome|toque para abrir<|<div class="k"[^>]*>(Rankings|O racha|Níveis)<\/div>/;
  if(ruim.test(h))throw new Error('texto de ajuda parado na tela: '+h.match(ruim)[0]);
  S.ui.tab='stats';S.ui.statsTab='racha';S.ui.statsPer='sempre';render();
  if(ruim.test(els['#app'].innerHTML))throw new Error('texto de ajuda parado no painel: '+els['#app'].innerHTML.match(ruim)[0]);
  S.ui.tab='racha';render();
});
step('stats: filtro fixo no topo e titulos sem o periodo (D-185)',()=>{
  S.ui.tab='stats';S.ui.statsTab='jogador';S.ui.statsPer='ano';render();
  let h=els['#app'].innerHTML;
  if(!/class="sfilt"/.test(h))throw new Error('sem o filtro');
  if(/>Mês a mês<|>Ano a ano<|>Racha a racha</.test(h))throw new Error('título do grupo em cima do Momento (D-191)');
  if(/Rankings em \d{4}|O racha em \d{4}|Você · em|Jogador · em|Posição nos rankings <span/.test(h))throw new Error('titulo repetindo o periodo');
  S.ui.statsTab='racha';S.ui.statsPer='sempre';render();h=els['#app'].innerHTML;
  if(/Rankings|O racha<|Níveis</.test(h))throw new Error('titulo repetindo "desde sempre"');
  /* primeira vez na aba (sem periodo guardado): ano atual, nunca "NaN" (D-215) */
  delete S.ui.statsPer;S.ui.statsTab='jogador';render();h=els['#app'].innerHTML;
  if(/NaN/.test(h))throw new Error('Stats sem periodo guardado mostra NaN');
  if(!h.includes('<span>'+new Date().getFullYear()+'</span>'))throw new Error('Stats sem periodo guardado devia abrir no ano atual');
  S.ui.tab='racha';render();
});
step('confirmado por outro: o proprio assume com "Confirmo" sem perder a vez (D-178); nada de endereco (D-183)',()=>{
  const l=L(),ch=proximaChamada(l),eu=euId(l);
  l.rsvps=l.rsvps.filter(r=>r.pid!==eu);                     // limpa a historia do tester nesta data
  const outros=l.players.filter(p=>p.id!==eu&&!p.gk).slice(0,3);
  l.rsvps=l.rsvps.filter(r=>!outros.some(p=>p.id===r.pid));
  outros.forEach((p,i)=>confirmar(l,ch.dia,p.id,'L','tester',2000+i));
  confirmar(l,ch.dia,eu,'L','igor',2001);                    // igor me pos na lista, entre o 1o e o 2o
  render();let h=els['#app'].innerHTML;
  if(!/igor confirmou você na linha/.test(h)||!/data-a="confirmo"/.test(h)||!/data-a="naoVou"/.test(h)||/data-a="chamadaTroca" data-id="'+eu+'"/.test(h))throw new Error('confirmado por outro devia ver "igor confirmou você na linha" + Confirmo / Nao vou: '+h.slice(h.indexOf('Próximo racha'),h.indexOf('Próximo racha')+600));
  const antes=listaChamada(l,ch.dia).L.dentro.map(r=>r.pid).indexOf(eu),n0=l.rsvps.length;
  A.confirmo();
  const meu=estadoChamada(l,ch.dia)[eu];
  if(l.rsvps.length!==n0+1||meu.by!=='tester'||meu.papel!=='L'||meu.ref!==2001||meu.at!==undefined)throw new Error('Confirmo e um evento novo, meu, com ref = a hora que valia na fila');
  if(listaChamada(l,ch.dia).L.dentro.map(r=>r.pid).indexOf(eu)!==antes)throw new Error('assumir a confirmacao nao muda a vez na fila');
  if(minhaChamada(l,ch.dia,eu).por)throw new Error('depois do Confirmo nao e mais "por outro"');
  h=els['#app'].innerHTML;
  if(!/Você vai na linha</.test(h)||/data-a="confirmo"/.test(h))throw new Error('depois do Confirmo: "Você vai na linha", sem o botao');
  if(!assumir(l,ch.dia,eu,'tester')===false)throw new Error('assumir de novo nao gera evento');
  A.chamadaChip({dataset:{id:eu}});
  if(!/na linha · [^<]*por igor<br>confirmou · /.test(els['#sheet'].innerHTML))throw new Error('linha do tempo: "na linha · por igor" e depois "confirmou": '+els['#sheet'].innerHTML.slice(0,300));
  closeSheet();
  /* endereco da quadra saiu (D-183): liga gravada com `local`/`geo` perde os dois na normalizacao, e nada aparece */
  l.cfg.chamada=chamadaNorm(Object.assign({},l.cfg.chamada,{local:'Rua X',geo:{lat:1,lon:2}}),l.cfg.format);
  if('local' in l.cfg.chamada||'geo' in l.cfg.chamada)throw new Error('local/geo deviam sumir na normalizacao');
  if(/data-ch="local"|localSug/.test(cfgChamadaCard(l))||/maps|class="tiny mapa"/.test(chamadaCard(l)+textoChamada(l,ch,'L')))throw new Error('sobrou endereco na tela');
  l.rsvps=l.rsvps.filter(r=>r.pid!==eu&&!outros.some(p=>p.id===r.pid));render();
});
step('confirmar alguem (folha fica aberta), texto para o grupo, cancelar o racha e desfazer',()=>{
  const l=L(),ch=proximaChamada(l);
  A.chamadaAlguem();let h=els['#sheet'].innerHTML;
  if(!/Confirmar alguém/.test(h)||!/data-a="chamadaAdd"/.test(h))throw new Error('folha de confirmar alguem');
  const gk=l.players.find(p=>p.gk&&p.id!==euId(l)&&!minhaChamada(l,ch.dia,p.id));
  A.chamadaAdd({dataset:{id:gk.id,p:'G'}});
  if(!l.rsvps.some(r=>r.pid===gk.id&&r.papel==='G'&&r.by==='tester'))throw new Error('nao confirmou no gol por outro');
  if(!/Confirmar alguém/.test(els['#sheet'].innerHTML))throw new Error('a folha devia continuar aberta (acao repetida)');
  if(new RegExp('data-id="'+gk.id+'"').test(els['#sheet'].innerHTML))throw new Error('quem ja esta na lista sai da folha');
  closeSheet();
  const txt=textoChamada(l,ch,'https://x/raxa/'),X=listaChamada(l,ch.dia);
  if(!/^Racha /.test(txt)||!txt.includes('Linha ('+X.L.dentro.length+'/12)')||!txt.includes('Gol (1/'+X.G.max+')')||!/1\. /.test(txt)||!/Confirme no app: https:\/\/x\/raxa\//.test(txt))throw new Error('texto: '+txt);
  A.chamadaShare();                                            // sem navigator.share nem clipboard: so avisa
  render();h=els['#app'].innerHTML;
  if(/por tester/.test(h))throw new Error('o chip nao carrega quem confirmou (D-168)');
  A.chamadaChip({dataset:{id:gk.id}});if(!/no gol · \w{3} \d\d:\d\d · por tester/.test(els['#sheet'].innerHTML))throw new Error('a folha do nome mostra a linha do tempo com quem confirmou: '+els['#sheet'].innerHTML.slice(0,300));closeSheet();
  const comPat=l.players.find(p=>!p.gk&&temPatente(l,p,'L')&&(minhaChamada(l,ch.dia,p.id)||{}).papel==='L');
  if(comPat){const i=h.indexOf('data-id="'+comPat.id+'"');if(!/class="pdot/.test(h.slice(i,i+400)))throw new Error('chip da chamada sem o badge da patente')}
  A.chamadaCancelar({dataset:{d:ch.dia}});
  const ch2=proximaChamada(l);
  if(!l.cfg.chamada.pula.includes(ch.dia)||ch2.dia===ch.dia)throw new Error('cancelar nao pulou a data');
  if(chamadaCancelada(l)!==ch.dia)throw new Error('cancelada devia ficar a vista para desfazer');
  h=els['#app'].innerHTML;if(!/cancelado/.test(h)||!/data-a="chamadaVoltar"/.test(h))throw new Error('sem o aviso de cancelado');
  A.chamadaVoltar({dataset:{d:ch.dia}});
  if(proximaChamada(l).dia!==ch.dia)throw new Error('desfazer nao voltou');
  /* vagas so deste racha (D-170): 4 na espera, o admin abre mais um time */
  ['#vl','#vg'].forEach(k=>els[k]=new El(k));
  A.chamadaVagas({dataset:{d:ch.dia}});if(!/Vagas de /.test(els['#sheet'].innerHTML)||!/Voltar ao padrão" disabled|data-a="chamadaVagasPadrao"[^>]*disabled/.test(els['#sheet'].innerHTML))throw new Error('folha de vagas (padrao ainda)');
  els['#vl'].value='16';els['#vg'].value='3';A.chamadaVagasOk({dataset:{d:ch.dia}});
  const X3=listaChamada(l,ch.dia);
  if(!l.cfg.chamada.vagas[ch.dia]||X3.L.max!==16||X3.G.max!==3||!X3.proprio)throw new Error('vagas proprias nao valeram: '+JSON.stringify(l.cfg.chamada.vagas));
  if(!/Vagas deste racha · 16 \+ 3/.test(els['#app'].innerHTML))throw new Error('o botao mostra as vagas proprias');
  const outraData=proximaChamada(l,deIso(ch.dia).getTime()+8*DIA_MS).dia;
  if(listaChamada(l,outraData).L.max!==12)throw new Error('a outra data segue no padrao');
  l.cfg.chamada.vagas['2000-01-01']={linha:1,gol:1};els['#vl'].value='12';els['#vg'].value='3';A.chamadaVagasOk({dataset:{d:ch.dia}});
  if(l.cfg.chamada.vagas[ch.dia]||l.cfg.chamada.vagas['2000-01-01'])throw new Error('igual ao padrao apaga a propria; data passada e limpa');
  ['#vl','#vg'].forEach(k=>delete els[k]);
});
step('no dia: iniciar racha ja marca quem esta dentro, goleiro com a luva; a espera sobe na lista mas nao entra marcada',()=>{
  const l=L(),c=l.cfg.chamada;c.dias[0].dow=new Date().getDay();c.dias[0].hora='23:59';
  const ch=proximaChamada(l);if(!ch||!ch.hoje||!ch.aberta)throw new Error('cenario: a chamada devia ser hoje e aberta');
  const X=listaChamada(l,ch.dia);
  A.startRacha();const lv=l.live;
  if(lv.chamada!==ch.dia)throw new Error('o racha nao apontou a chamada');
  const dentro=X.L.dentro.concat(X.G.dentro).map(r=>r.pid);
  if(lv.presentIds.length!==dentro.length||!dentro.every(id=>lv.presentIds.includes(id)))throw new Error('presenca nao veio da chamada');
  if(!X.G.dentro.every(r=>lv.gkToday.includes(r.pid))||!lv.gkTouched)throw new Error('goleiro confirmado devia entrar com a luva');
  const nD=X.L.dentro.length+X.G.dentro.length;
  if(nD&&!new RegExp(nD+' de '+nD+' confirmados').test(viewPresenca(l,lv)))throw new Error('contador "N de N confirmados" (D-174)');
  if(nD){A.pres({dataset:{id:X.L.dentro[0].pid}});if(!new RegExp((nD-1)+' de '+nD+' confirmados').test(viewPresenca(l,lv)))throw new Error('desmarcar um baixa o contador');A.pres({dataset:{id:X.L.dentro[0].pid}})}
  const esp=l.players.find(p=>!lv.presentIds.includes(p.id)&&!p.gk);
  confirmar(l,ch.dia,esp.id,'L','tester',5e12);
  const outro=l.players.find(p=>!lv.presentIds.includes(p.id)&&p.id!==esp.id);
  const h=viewPresenca(l,lv),iE=h.indexOf('data-id="'+esp.id+'"'),iO=h.indexOf('data-id="'+outro.id+'"');
  if(lv.presentIds.includes(esp.id))throw new Error('a espera nao entra marcada');
  if(iE<0||iO<0||iE>iO)throw new Error('quem confirmou (espera) devia vir antes dos demais');
  if(/Próximo racha/.test(viewRacha(l)))throw new Error('com racha em andamento o card da chamada some');
  A.cancelRacha();
  /* lista aberta mas o racha nao e hoje (teste, ou o dia virou): ninguem entra marcado, mas quem confirmou vem na frente — de dentro antes da espera (D-169) */
  c.dias[0].dow=(new Date().getDay()+2)%7;const ch2=proximaChamada(l);if(!ch2.aberta||ch2.hoje)throw new Error('cenario: aberta e nao hoje');
  const X2=listaChamada(l,ch2.dia);A.startRacha();const lv2=l.live;
  if(lv2.presentIds.length||lv2.chamada!==ch2.dia)throw new Error('fora do dia nao marca ninguem, mas guarda a chamada');
  const h2=viewPresenca(l,lv2),pos=id=>h2.indexOf('data-id="'+id+'"');
  const dentroIds=X2.L.dentro.concat(X2.G.dentro).map(r=>r.pid),espIds=X2.L.espera.concat(X2.G.espera).map(r=>r.pid);
  const fora=l.players.find(p=>!dentroIds.includes(p.id)&&!espIds.includes(p.id));
  if(!dentroIds.every(id=>espIds.every(e=>pos(id)<pos(e))))throw new Error('quem esta dentro vem antes da espera');
  if(!espIds.every(e=>pos(e)<pos(fora.id)))throw new Error('a espera vem antes de quem nao confirmou');
  /* um toque marca todos os confirmados (dentro), goleiro com a luva; a espera fica (D-172) */
  if(!new RegExp('Marcar os '+dentroIds.length+' confirmados').test(h2))throw new Error('sem o botao de marcar os confirmados: '+dentroIds.length);
  A.presConf();
  if(lv2.presentIds.length!==dentroIds.length||!dentroIds.every(id=>lv2.presentIds.includes(id)))throw new Error('nao marcou os confirmados');
  if(!X2.G.dentro.every(r=>ehGkHoje(lv2,r.pid)))throw new Error('goleiro confirmado sem a luva');
  if(espIds.some(id=>lv2.presentIds.includes(id)))throw new Error('a espera nao entra');
  if(/Marcar os \d+ confirmados/.test(viewPresenca(l,lv2)))throw new Error('todos marcados: o botao some');
  A.cancelRacha();
  /* racha encerrado: o resumo e o historico dizem quem confirmou e nao veio, e quem saiu em cima da hora (D-171) */
  c.dias[0].dow=new Date().getDay();c.dias[0].hora='23:59';const ch3=proximaChamada(l);
  /* as confirmacoes ficam ANTES de agora: o apito e agora, e a lista do racha so le o que veio antes dele (de madrugada, "hoje 13:59" e futuro) */
  const base=Math.min(ch3.ts-10*3600000,Date.now()-2*3600000);
  confirmar(l,ch3.dia,euId(l),'L','tester',base-5000);   // eu, confirmado por mim: 1o da linha
  l.players.filter(p=>!p.gk&&p.id!==euId(l)&&!p.owner).slice(0,10).forEach((p,i)=>confirmar(l,ch3.dia,p.id,'L','tester',base+i*1000));
  l.players.filter(p=>p.gk&&p.id!==euId(l)).slice(0,2).forEach((p,i)=>confirmar(l,ch3.dia,p.id,'G','tester',base+3600000+i*1000));
  const X3=listaChamada(l,ch3.dia),fujao=X3.L.dentro[0].pid,tardio=X3.L.dentro[1].pid,posto=X3.L.dentro[2].pid;
  if(fujao!==euId(l)||P(l,posto).owner)throw new Error('o teste conta comigo em 1o (confirmei a mim mesmo) e dentro[2] sem dono (posto por outro)');
  desconfirmar(l,ch3.dia,tardio,'tester',ch3.ts-30*60000);
  A.startRacha();const lv3=l.live;
  if(lv3.chamadaTs!==ch3.ts)throw new Error('o racha guarda a hora marcada');
  lv3.presentIds=lv3.presentIds.filter(id=>id!==fujao&&id!==posto);lv3.gkTouched=true;
  A.toTimes();A.startJogo();A.startMatch();A.goal({dataset:{s:'0'}});A.finish({dataset:{r:'0'}});A.endRacha();
  const sh=els['#sheet'].innerHTML,sess=l.sessions[l.sessions.length-1];
  if(sess.chamada!==ch3.dia||sess.chamadaTs!==ch3.ts||!sess.started)throw new Error('a sessao guarda chamada, hora marcada e apito');
  const mF=sh.match(/Confirmou e não veio:<\/b> ([^<]*)/),mP=sh.match(/Confirmado por outro e não veio:<\/b> ([^<]*)/);
  if(!mF||mF[1].indexOf(nameOf(l,fujao))<0||mF[1].indexOf(nameOf(l,posto))>=0)throw new Error('resumo sem quem confirmou a si mesmo e faltou (D-178): '+(mF&&mF[1]));
  if(!mP||mP[1].indexOf(nameOf(l,posto)+' (por tester)')<0||mP[1].indexOf(nameOf(l,fujao))>=0)throw new Error('resumo sem quem foi confirmado por outro e faltou (D-178): '+(mP&&mP[1]));
  if(!/Saiu em cima da hora:<\/b> [^<]*30 min antes/.test(sh)||sh.indexOf(nameOf(l,tardio))<0)throw new Error('resumo sem quem saiu em cima da hora: '+sh.slice(sh.indexOf('Chamada'),sh.indexOf('Chamada')+300));
  closeSheet();
  S.ui.tab='hist';A.histRacha({dataset:{id:sess.id}});
  if(!/Confirmou e não veio/.test(els['#app'].innerHTML))throw new Error('o historico do racha tambem mostra a chamada');
  S.ui.tab='racha';
});
step('quem e voce: membro sem perfil escolhe o nome ou cria o seu com apelido proprio (D-166)',()=>{
  const l=L();l.players[0].owner=null;l.players[0].role='jogador';S.ui.tab='racha';
  render();let h=els['#app'].innerHTML;
  if(!/Quem é você nesta liga\?/.test(h)||!/data-a="euSou"/.test(h)||!/data-a="euNovo"/.test(h))throw new Error('sem o card de quem e voce');
  if(/data-a="vou"/.test(h))throw new Error('sem perfil nao tem "Vou"');
  const n0=l.rsvps.length;A.vou({dataset:{p:'L'}});if(l.rsvps.length!==n0)throw new Error('vou sem perfil');
  const chq=proximaChamada(l),p=l.players.find(x=>!x.owner&&!x.arq&&!minhaChamada(l,chq.dia,x.id));   // um perfil livre e fora da lista de hoje
  A.euSou({dataset:{id:p.id}});if(!/Sou eu/.test(els['#sheet'].innerHTML))throw new Error('folha de confirmar quem sou');
  const outroAdmin=l.players.some(x=>x!==p&&x.owner&&x.role==='admin');
  A.euSouOk({dataset:{id:p.id}});
  if(p.owner!=='tester'||euId(l)!==p.id)throw new Error('sou eu nao vinculou');
  /* D-207: o primeiro vinculado vira admin, senao a liga fica sem admin */
  if(!outroAdmin&&p.role!=='admin')throw new Error('primeiro vinculado devia virar admin');
  if(!souAdmin(l)&&!outroAdmin)throw new Error('vinculou e perdeu o admin');
  p.role='jogador';
  h=els['#app'].innerHTML;if(/Quem é você/.test(h)||!/data-a="vou"/.test(h))throw new Error('com perfil, o card some e o Vou aparece');
  p.owner=null;render();
  ['#pn','#pg'].forEach(k=>els[k]=new El(k));
  A.euNovo();if(!/Seu jogador/.test(els['#sheet'].innerHTML))throw new Error('folha de criar');
  els['#pn'].value=l.players[1].name;els['#pg'].value='0';A.euNovoOk();
  if(euId(l))throw new Error('nome repetido devia recusar');
  const n=l.players.length;els['#pn'].value='  Mauro Bernardes  ';els['#pg'].value='1';A.euNovoOk();
  const novo=l.players[l.players.length-1];
  if(l.players.length!==n+1||novo.name!=='Mauro Bernardes'||novo.owner!=='tester'||!novo.gk||novo.L.def||novo.role!==(l.players.some(x=>x!==novo&&x.owner&&x.role==='admin')?'jogador':'admin'))throw new Error('criar meu jogador: '+JSON.stringify({n:novo.name,o:novo.owner,gk:novo.gk,def:novo.L.def}));
  if(!l.log.some(e=>e.a==='newPlayer'&&e.pid===novo.id))throw new Error('sem registro no log');
  if(!/data-a="vou"/.test(els['#app'].innerHTML))throw new Error('criado: ja pode confirmar');
  ['#pn','#pg'].forEach(k=>delete els[k]);
});

console.log('\n[smoke] login com convite pendente');
step('convidado sem conta abre em criar, mas consegue ir para entrar',()=>{
  delete store['raxa_last_user'];localStorage.setItem(CONVITE_KEY,'abc123');
  authAberto=false;authMode='entrar';renderAuth();
  if(!/class="on" data-a="authMode" data-v="criar"/.test(els['#app'].innerHTML))throw new Error('convidado sem conta devia abrir em criar');
  A.authMode({dataset:{v:'entrar'}});
  if(!/class="on" data-a="authMode" data-v="entrar"/.test(els['#app'].innerHTML))throw new Error('clicar em Entrar nao trocou a aba (voltou para criar)');
  if(!/data-a="doLogin"/.test(els['#app'].innerHTML))throw new Error('botao devia ser Entrar');
  renderAuth('Senha errada.');
  if(!/class="on" data-a="authMode" data-v="entrar"/.test(els['#app'].innerHTML))throw new Error('erro de login devolveu para criar');
  delete store[CONVITE_KEY];authAberto=false;authMode='entrar';
});

console.log('\n[smoke] ver partida: todo membro le, so o admin edita (D-233, D-234)');
step('membro ve a partida inteira sem botao de corrigir nem Elo; admin continua com Revisar',()=>{
  const l=S.ligas.find(x=>x.matches.some(m=>(m.events||[]).length));if(!l)throw new Error('nenhuma liga com partida gravada');
  S.active=l.id;S.me.name='tester';l.players.forEach(p=>{if(p.owner==='tester')p.owner=null});
  l.players[0].owner='tester';l.players[0].role='jogador';
  l.players[1].owner='outro';l.players[1].role='admin';
  if(souAdmin(l))throw new Error('o tester devia ser jogador');
  const m=l.matches.find(x=>(x.events||[]).length)||l.matches[0];if(!m)throw new Error('a liga de exemplo devia ter partidas');
  const linha=mrow(l,m,false,euId(l));
  if(!linha.includes('data-a="verPartida"')||linha.includes('data-a="review"'))throw new Error('membro devia ver "Ver partida", nao "Revisar"');
  A.verPartida({dataset:{id:m.id}});let h=els['#sheet'].innerHTML;
  if(!h.includes('Linha do tempo')||!h.includes('Trechos'))throw new Error('o membro devia ver o detalhe da partida');
  if(h.includes('Efeito no nível')||/data-a="(editEsc|voidMatch|delMatch|clearDisputes|golPick)"/.test(h))throw new Error('o membro nao pode ver Elo nem botao de correcao');
  A.revSec({dataset:{id:m.id,k:'trechos'}});h=els['#sheet'].innerHTML;
  if(!h.includes('Linha do tempo'))throw new Error('abrir uma secao fechou a partida do membro');
  l.players[0].role='admin';
  if(!mrow(l,m,false,euId(l)).includes('data-a="review"'))throw new Error('admin devia ver Revisar');
  A.review({dataset:{id:m.id}});if(!els['#sheet'].innerHTML.includes('Efeito no nível'))throw new Error('admin devia ver o efeito no nivel');
});
step('dar Admin a um perfil sem conta avisa que so vale depois de vincular',()=>{
  const l=L(),p=l.players.find(x=>!x.owner);
  P(l,euId(l)).role='admin';
  A.pSheet({dataset:{id:p.id}});A.pdRole({dataset:{r:'admin'}});
  if(P(l,p.id).role!=='admin')throw new Error('o papel devia ficar gravado');
  if(!/só vale depois de vincular/.test((els['#toast'].textContent||'')+(els['#toast'].innerHTML||'')))throw new Error('faltou o aviso de perfil sem conta: '+els['#toast'].textContent);
});

console.log('\n[smoke] dados antigos no localStorage');
const antigo={v:1,me:{id:'x',name:''},active:'old',ui:{tab:'racha'},ligas:[{id:'old',name:'Antiga',
  cfg:{startElo:1500,kNew:40,kBase:24,placement:5,tiers:[1700,1600,1450,1350],tierNames:['a','b','c','d','e'],
       targetGoals:2,targetMin:7,winnerStays:true,askScorer:true,gkOutOfElo:false,teamCount:2},
  players:[{id:'a1',name:'Velho',gk:false,elo:1520,peak:1520,games:3,w:2,l:1,d:0,goals:1,form:['V'],owner:null,role:'lancador'}],
  matches:[],sessions:[],live:null}]};
localStorage.setItem('raxa_v1',JSON.stringify(antigo));
step('carregar estado antigo e renderizar',()=>{
  S=normalize(JSON.parse(localStorage.getItem('raxa_v1')));
  render();
  S.active='old';S.ui.tab='ranking';render();
  S.ui.tab='cfg';render();
  const p=L().players[0];
  if(!p.L||!p.G)throw new Error('nao migrou para duas trilhas');
  if(p.L.elo!==1520||p.L.games!==3)throw new Error('perdeu o historico na migracao');
  if(p.G.def||p.G.games!==0)throw new Error('quem nunca pegou no gol nao pode ter patente de goleiro');
  if(p.G.elo!==entradaImproviso(1500))throw new Error('sem patente no gol, quem nao e goleiro entra no improviso (D-110/D-237), nao na patente da linha');
});

console.log(fails?'\n*** '+fails+' TELA(S) QUEBRADA(S) ***':'\nSMOKE OK: nenhuma tela quebrou');
process.exit(fails?1:0);
"""

out = os.path.join(SP, 'smoke.js')
io.open(out, 'w', encoding='utf-8').write(stub + js + smoke)
sys.exit(subprocess.run(['node', out]).returncode)
