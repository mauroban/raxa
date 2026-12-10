# -*- coding: utf-8 -*-
"""
Suite de testes do motor de patentes do Raxa.

Extrai o bloco de logica de index.html (tudo antes do bloco RENDER, que nao
depende do DOM), injeta um harness e roda em Node.

Uso:  python scripts/test.py
"""
import io, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'scripts', '.tmp')
os.path.isdir(OUT) or os.makedirs(OUT)

html = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
js = html.split('<script>')[1].split('</script>')[0]
io.open(os.path.join(OUT, 'full.js'), 'w', encoding='utf-8').write(js)

# O motor termina no marcador explicito; mover funcao para baixo dele a tira daqui.
assert '@@FIM-DO-MOTOR@@' in js, 'marcador @@FIM-DO-MOTOR@@ sumiu de index.html'
core = js.split('/* @@FIM-DO-MOTOR@@')[0]
# save() do app fala com o sincronizador; aqui vira no-op (e o teste avisa se mudar de cara)
alvo = 'const save=()=>{saveUI();markDirty(S.active)}'
assert alvo in core, 'save() mudou em index.html; ajuste o stub em test.py'
core = core.replace(alvo, 'const save=()=>{}')

harness = r"""
/* ---------------- harness ---------------- */
let _i=0; const nid=()=>'p'+(++_i);
function mk(name,elo,gk){return{id:nid(),name,gk:!!gk,L:newTrack(elo),G:newTrack(elo),
  goals:0,sessions:0,lastSession:null,owner:null,role:'lancador'};}
const liga={id:'x',name:'t',cfg:defCfg(),players:[],matches:[],sessions:[],live:null};
[['Rafa',1810,0],['Leo',1720,0],['Bruno',1660,0],['Dudu',1600,0],['Matheus',1560,0],['Gabriel',1530,0],
 ['Thiago',1500,0],['Pedro',1480,0],['Caio',1450,0],['Vitor',1420,0],['Jhonny',1380,0],['Sergio',1330,0],
 ['Marcelo',1280,0],['Paulo',1180,0],['Nenem',1500,1],['Tiago',1500,1]].forEach(a=>liga.players.push(mk(a[0],a[1],a[2])));
S.ligas=[liga];S.active=liga.id;
let fails=0;
function ok(c,m){ if(!c){fails++;console.log('  FALHOU: '+m);} else console.log('  ok: '+m); }

const MIN=60000;
let CLOCK=new Date(new Date().getFullYear(),0,2,9,0,0).getTime();
/* Monta uma partida como o app monta: escalacao de largada, eventos com o
   tempo relativo (at, em ms) e duracao total.                               */
function partida(lineA,lineB,o){
  o=o||{};
  const t0=(CLOCK+=30*MIN),dur=o.dur||7*MIN;
  const c={a:0,b:1,startedAt:t0,score:o.score||[1,0],
    events:(o.events||[]).map(e=>Object.assign({},e,{t:t0+e.at})),
    lineups:[[...(o.fimA||lineA)],[...(o.fimB||lineB)]],
    startLineups:[[...lineA],[...lineB]],
    gks:o.gks?[...o.gks]:[null,null],startGks:o.gks?[...o.gks]:[null,null]};
  const stints=splitStints(c,t0+dur,liga.cfg);
  return {c,stints,t0,dur};
}
function lanca(lineA,lineB,result,o){
  o=o||{};
  const {c,stints,t0,dur}=partida(lineA,lineB,o);
  if(o.resultados)stints.forEach((s,i)=>{if(o.resultados[i]!==undefined)s.result=o.resultados[i]});
  else stints.forEach(s=>s.result=result);
  /* partida unica usa o placar do trecho (margem): trecho sem gol registrado ganha o placar do resultado */
  stints.forEach(s=>{if(!s.score||s.score[0]+s.score[1]===0)s.score=s.result===0?[1,0]:s.result===1?[0,1]:[0,0]});
  const m={id:'m'+liga.matches.length,ts:t0+dur,startedAt:t0,endedAt:t0+dur,sessionId:o.sid||'s1',
    mode:o.mode,names:['Time A','Time B'],teamIdx:[0,1],
    lineups:c.lineups.map(x=>[...x]),startLineups:[[...lineA],[...lineB]],
    gks:c.gks,stints,score:o.score||[1,0],result,
    goals:o.goals===undefined?[{pid:lineA[0],side:0}]:o.goals,disputes:[],voided:false};
  applyMatch(liga,m);liga.matches.push(m);
  return m;
}
const elo=(id,role)=>rt(P(liga,id),role||'L').elo;

console.log('\n[1] escada de patentes');
ok(rankLabel(liga,stepOf(1500))==='Prata 2','1500 (padrao de entrada) = Prata 2, no meio da escada');
ok(Math.round(1500-stepMin(0))===500&&Math.round(stepMin(TOP+1)-1500)===500,'a entrada fica no centro: 500 pontos para cada lado');
ok(rankLabel(liga,14)==='Diamante 3'&&rankLabel(liga,12)==='Diamante 1','no topo: Diamante 3 e o melhor, Diamante 1 o primeiro degrau');
ok(rankLabel(liga,0)==='Ferro 1','o degrau mais baixo da escada e Ferro 1');
ok(patOf(stepOf(1399))===1&&patOf(stepOf(1400))===2,'corte Bronze/Prata em 1400');
ok(patOf(stepOf(1799))===3&&patOf(stepOf(1800))===4,'corte Ouro/Diamante em 1800');
ok(patOf(stepOf(2100))===4&&stepOf(2100)===14,'acima de 2000 fica preso em Diamante 3');
ok(stepOf(500)===0&&stepOf(9000)===14,'extremos ficam presos no primeiro/ultimo degrau');
{ const n=mk('Novo',1500,0);n.L.def=false;
  ok(!temPatente(liga,n,'L'),'novato sem nivel manual e sem calibrar NAO tem nivel');
  n.L.games=CAL_GAMES;ok(temPatente(liga,n,'L'),'depois de calibrar, tem');
  const m2=mk('Manual',1500,0);m2.L.def=true;ok(temPatente(liga,m2,'L'),'nivel dado a mao aparece desde o inicio');
  /* subiu/caiu no fim do racha: quem nao tem nivel nao aparece */
  const sem=mk('SemNivel',stepMid(3),0);sem.L.def=false;liga.players.push(sem);
  const cia=[];for(let i=0;i<9;i++){const q=mk('Cia'+i,stepMid(3),0);q.L.def=true;liga.players.push(q);cia.push(q.id)}
  let moveuSem=false;
  for(let i=0;i<6;i++){const m=lanca([sem.id,...cia.slice(0,4)],cia.slice(4,9),0,{sid:'s-sem'});if((m.moves||[]).some(x=>x.pid===sem.id))moveuSem=true}
  ok(sem.L.rank>3&&!moveuSem,'quem calibra sem nivel manual sobe por baixo mas nao entra em subiu/caiu');
  liga.players=liga.players.filter(p=>p.id!==sem.id&&!cia.includes(p.id));liga.matches=liga.matches.filter(m=>m.sessionId!=='s-sem');rebuildAll(liga); }
ok(Math.round(stepMin(3)-stepMin(0))===200,'patente tem 200 pontos (intervalo de classe do Elo)');

console.log('\n[2] equilibrio de times');
const ids=liga.players.map(p=>p.id);
for(const n of [2,3,4]){
  const t=buildTeams(liga,ids,n);
  const avgs=t.map(x=>teamAvg(liga,x)),diff=Math.max(...avgs)-Math.min(...avgs);
  const gks=t.map(x=>x.ids.filter(i=>P(liga,i).gk).length),sizes=t.map(x=>x.ids.length);
  console.log('  '+n+' times: diff='+Math.round(diff)+' gks='+gks.join('/')+' tam='+sizes.join('/'));
  ok(diff<=40,'diferenca de nivel <= 40 com '+n+' times');
  ok(Math.max(...sizes)-Math.min(...sizes)<=1,'times de tamanho parelho');
  ok(Math.max(...gks)-Math.min(...gks)<=1,'goleiros distribuidos');
  ok(t.flatMap(x=>x.ids).length===ids.length,'ninguem sumiu nem duplicou');
}

console.log('\n[2b] equilibrar varia, e quem fica de fora tambem sai equilibrado');
{
  const ids13=liga.players.filter(p=>!p.gk).slice(0,13).map(p=>p.id);
  const todos=ids13.map(id=>P(liga,id));
  const mediaGeral=todos.reduce((a,p)=>a+p.L.elo,0)/todos.length;
  const piores=[...todos].sort((a,b)=>a.L.elo-b.L.elo).slice(0,3).reduce((a,p)=>a+p.L.elo,0)/3;
  const arranjos={},difs=[],forasMedia=[];let n=0;
  for(let i=0;i<14;i++){
    const t=buildTeams(liga,ids13,2,[5,5],[],true);
    const chave=t.map(x=>x.ids.slice().sort().join(',')).sort().join('|');
    if(!arranjos[chave]){arranjos[chave]=1;n++}
    const avgs=t.map(x=>teamAvg(liga,x));
    difs.push(Math.max(...avgs)-Math.min(...avgs));
    const dentro=t.reduce((a,x)=>a.concat(x.ids),[]);
    const fora=ids13.filter(id=>dentro.indexOf(id)<0);
    forasMedia.push(fora.reduce((a,id)=>a+P(liga,id).L.elo,0)/fora.length);
  }
  const mediaFora=forasMedia.reduce((a,b)=>a+b,0)/forasMedia.length;
  console.log('  14 montagens: '+n+' arranjos diferentes, pior desequilibrio '+Math.round(Math.max(...difs)));
  console.log('  nivel medio de quem fica de fora: '+Math.round(mediaFora)
    +' | media do racha: '+Math.round(mediaGeral)+' | media dos 3 piores: '+Math.round(piores));
  ok(n>=4,'equilibrar de novo devolve outro arranjo (o ruido de montagem varia)');
  ok(Math.max(...difs)<=40,'e todos os arranjos continuam equilibrados de verdade');
  ok(Math.abs(mediaFora-mediaGeral)<60,'quem fica de fora tem o nivel medio do racha, nao o fundo dele');
  ok(mediaFora-piores>60,'a fila nao e a lista dos piores');
}

console.log('\n[3] tamanho dos times respeita o formato');
liga.cfg.format=5;liga.cfg.matchMode='curtas';
const gk2=liga.players.filter(p=>p.gk).map(p=>p.id);
const linha=liga.players.filter(p=>!p.gk).map(p=>p.id);
function monta(nLinha,nGk,modo){
  liga.cfg.matchMode=modo||'curtas';
  const ids=[...linha.slice(0,nLinha),...gk2.slice(0,nGk)];
  const pl=planTeams(liga,ids);
  const curto=(modo||'curtas')!=='unica';
  const times=buildTeams(liga,pl.ids,pl.n,pl.caps,pl.gkIds,curto);
  const dentro=times.reduce((a,t)=>a+t.ids.length,0);
  return {pl,times,tam:times.map(t=>t.ids.length),fora:pl.ids.length-dentro};
}
let r3=monta(12,2);
console.log('  5v5, 12 de linha + 2 goleiros: '+r3.pl.n+' times de '+r3.tam.join('/')+' (linha por time = '+r3.pl.per+')');
ok(r3.pl.rotating&&r3.pl.gkPool.length===2,'2 goleiros para 3 grupos: a conta nao fecha, e rodizio — um em cada gol, sem time (D-140)');
ok(r3.pl.per===4,'no 5v5 com rodizio, cada grupo e 4 de linha');
ok(r3.pl.n===2&&r3.pl.grupos===3&&r3.tam.every(x=>x===4),'3 grupos de 4 de linha; os dois primeiros sao os lados');
ok(planTeams(liga,[...linha.slice(0,12),...gk2.slice(0,2)],{n:2}).rotating,'forcando 2 grupos com 2 goleiros: a linha enche 3, os goleiros seguem a parte (D-163)');
ok(planTeams(liga,[...linha.slice(0,12),...gk2.slice(0,2)],{rotating:false}).per===5&&!planTeams(liga,[...linha.slice(0,12),...gk2.slice(0,2)],{rotating:false}).rotating,'o botao de rodizio ainda deixa fixar na mao');

r3=monta(11,2);
console.log('  5v5, 11 de linha + 2 goleiros: times de '+r3.tam.join('/')+' e '+r3.fora+' de fora');
ok(r3.pl.n===2&&r3.tam.every(x=>x===5),'11 de linha nao viram 3 times: 2 times cheios (4 de linha + goleiro)');
ok(r3.fora===3,'os 3 que sobram ficam de fora, nao viram time de 3');

r3=monta(10,2);
console.log('  5v5, 10 de linha + 2 goleiros: '+r3.pl.n+' times de '+r3.tam.join('/')+' e '+r3.fora+' de fora, rodizio='+r3.pl.rotating);
ok(r3.pl.n===2&&!r3.pl.rotating&&r3.tam.every(x=>x===5),'2 goleiros para 2 times: 4 de linha + goleiro fixo em cada = 5v5');
ok(r3.fora===2,'e 2 de fora — ninguem joga com um a menos');

r3=monta(8,2);
console.log('  5v5, 8 de linha + 2 goleiros: '+r3.pl.n+' times de '+r3.tam.join('/')+', rodizio='+r3.pl.rotating);
ok(!r3.pl.rotating&&r3.pl.per===5,'2 goleiros para 2 times: cada um fica fixo no seu time');
ok(r3.pl.n===2&&r3.tam.every(x=>x===5),'10 pessoas em 2 times de 5, goleiro incluso');

r3=monta(8,0);
console.log('  5v5 sem goleiro marcado, 8 presentes: times de '+r3.tam.join('/')+' (alvo por time = '+r3.pl.per+')');
ok(r3.pl.per===5,'sem rodizio, o alvo do time e 5');
ok(r3.tam.every(x=>x===4),'so quando nao da dois times cheios e que se joga com menos: 4v4, nunca 5x4');

r3=monta(13,0);
console.log('  5v5 sem goleiro, 13 presentes: times de '+r3.tam.join('/')+' e '+r3.fora+' de fora');
ok(r3.pl.n===2&&r3.tam.every(x=>x===5),'13 sem goleiro: 2 times de 5, e nao 5/5/3');
ok(r3.fora===3,'os outros 3 ficam de fora e entram trocando');

r3=monta(14,2,'unica');
console.log('  partida unica, 14 de linha + 2 goleiros: times de '+r3.tam.join('/')+', em quadra = '+r3.pl.per);
ok(r3.pl.n===2&&r3.tam.every(x=>x===8),'partida unica: todo mundo dividido em 2 times');
ok(r3.pl.per===5,'5 em quadra por time, o resto e reserva');
liga.cfg.matchMode='curtas';

{
  const lvGk={gkPool:[...gk2],gkFlip:0,teams:[{ids:[]},{ids:[]},{ids:[]}],lastWinner:null,lastGks:{},nextGks:null};
  liga.cfg.winnerStays=true;
  const g1=commitGks(liga,lvGk,[0,1]);
  console.log('  partida 1: '+g1.map(x=>nameOf(liga,x)).join(' x '));
  ok(g1[0]===gk2[0]&&g1[1]===gk2[1],'2 goleiros no rodizio: um para cada lado');
  lvGk.lastWinner=0;lvGk.lastGks={0:g1[0],1:g1[1]};             // time 0 venceu com g1[0] no gol
  const p2=planGks(liga,lvGk,[0,2]);
  ok(p2.gks[0]===g1[0]&&p2.fica[0],'o goleiro do time que venceu fica com ele');
  ok(p2.gks[1]===g1[1],'com 2 goleiros, o outro lado fica com o segundo');
  const lv3={gkPool:['gA','gB','gC'],gkFlip:0,teams:[{ids:[]},{ids:[]},{ids:[]}],lastWinner:null,lastGks:{},nextGks:null};
  const h1=commitGks(liga,lv3,[0,1]);                            // gA x gB; fila vira gC,gA,gB
  lv3.lastWinner=1;lv3.lastGks={0:h1[0],1:h1[1]};
  const h2=planGks(liga,lv3,[1,2]);
  ok(h2.gks[0]==='gB'&&h2.fica[0]&&h2.gks[1]==='gC','3 goleiros: o do vencedor fica, o lado que troca recebe quem esperava (gC)');
  lv3.lastStay=[1];lv3.lastWinner=null;                          // empate com 3 times: o 1 ficou
  ok(planGks(liga,lv3,[1,2]).gks[0]==='gB'&&planGks(liga,lv3,[1,2]).fica[0],'no empate, o goleiro fica com o time que ficou em quadra');
  lv3.lastWinner=1;
  lv3.nextGks={pair:[1,2],gks:['gB','gA']};
  ok(planGks(liga,lv3,[1,2]).gks[1]==='gA'&&planGks(liga,lv3,[1,2]).manual,'escolha manual na pre-partida vence a sugestao');
  ok(!planGks(liga,lv3,[2,1]).manual,'a escolha manual so vale para aquele confronto');
}
liga.cfg.format=7;
ok(planTeams(liga,[...linha.slice(0,12),...gk2]).n===2,'7v7 com 12 de linha da 2 times');
liga.cfg.format=5;

console.log('\n[4] rating: expectativa, simetria e zebra');
const A5=['p1','p2','p3','p4','p5'], B5=['p10','p11','p12','p13','p14'];
const part=stintPart({lineups:[A5,B5],gks:[null,null]});
ok(Object.keys(part).length===10&&Object.values(part).every(x=>x.w===1&&x.role==='L'),'10 jogadores de linha, todos com peso 1');
const r=computeElo(liga,part,0), dA=r.deltas['p1'], dB=r.deltas['p10'];
console.log('  medias '+Math.round(r.avg[0])+' vs '+Math.round(r.avg[1])+' | chance do A='+(r.exp[0]*100).toFixed(1)+'% | dA='+dA+' dB='+dB);
ok(dA>0&&dB<0,'vencedor sobe, perdedor desce');
ok(dA+dB===0,'movimento simetrico entre os times');
const rU=computeElo(liga,part,1);
ok(Math.abs(rU.deltas['p10'])>Math.abs(dA),'zebra rende mais que o favorito confirmar');
const rd=computeElo(liga,part,'draw');
ok(rd.deltas['p1']<0&&rd.deltas['p10']>0,'empate: favorito perde, azarao ganha');
ok(KMODE.curtas.semPalpite===64&&KMODE.curtas.comPalpite===32&&KMODE.curtas.piso===20&&KMODE.unica.piso===20,'K por incerteza (D-82/D-83): 64 sem palpite, 32 com, piso 20, nos dois modos');
const divisao=stepMin(1)-stepMin(0);
const vitLiq=divisao/(KMODE.curtas.piso/2);
console.log('  K assentado='+KMODE.curtas.piso+': subir uma divisao pede ~'+vitLiq.toFixed(1)+' vitorias liquidas');
ok(vitLiq>=6.5&&vitLiq<=7,'assentado (K=20) uma divisao pede ~7 vitorias liquidas');
{ /* K acompanha a incerteza: alto ao entrar, assenta em 3x a calibracao, e fica */
  const km=KMODE.curtas;
  ok(kFor(liga,km,{games:0,def:false})===64&&kFor(liga,km,{games:0,def:true})===32,'ao entrar: K 64 sem palpite, 32 com palpite');
  ok(kFor(liga,km,{games:15,def:false})===49&&kFor(liga,km,{games:15,def:true})===28,'com 15 partidas (patente aparece): 49 sem palpite, 28 com');
  ok(kFor(liga,km,{games:45,def:false})===20&&kFor(liga,km,{games:400,def:true})===20,'assenta em 20 depois de 45 partidas e nao decai mais');
  ok(streakK({form:['V','V','V','V','V','V']})===1,'sequencia nao acelera o K');
  liga.matches.length=0;rebuildAll(liga);
  liga.players.forEach(p=>{p.L.games=3*CAL_GAMES;p.L.elo=1500});
  const dv=computeElo(liga,stintPart({lineups:[A5,B5],gks:[null,null]}),0,'curtas').deltas['p1'];
  ok(dv===10,'vitoria em jogo parelho, assentado: +10 (K=20 x 0,5), deu '+dv);
  liga.players.forEach(p=>{p.L.games=0});
  const dv0=computeElo(liga,stintPart({lineups:[A5,B5],gks:[null,null]}),0,'curtas').deltas['p1'];
  ok(dv0===32,'a mesma vitoria ao entrar sem palpite: +32 (K=64 x 0,5), deu '+dv0);
  ok(RANK_MARGIN>KMODE.curtas.piso/2,'a margem de histerese e maior que meia vitoria parelha assentada — sem ioio V-D-V-D no corte');
  liga.matches.length=0;rebuildAll(liga);
}
{ /* utilitarios da ficha e dos rankings */
  const bk=liga.matches.slice();liga.matches.length=0;
  ok(hojeCom(liga,liga.players[3],'L',7)===7,'hojeCom: quem nunca jogou, hoje = entrada (D-86)');
  const pe=posEmpate([{v:9},{v:7},{v:7},{v:3}],x=>x.v);
  ok(pe.join(',')==='1,2,2,4','empate divide a posicao: 1,2,2,4 (D-89)');
  liga.matches.length=0;bk.forEach(m=>liga.matches.push(m));rebuildAll(liga);
}
console.log('\n[5b] opinioes sobre o nivel de entrada (D-95)');
{ const j1=juntaOpinioes([1500]);ok(j1.e===1500&&!j1.dv,'uma opiniao: vale ela');
  const j2=juntaOpinioes([stepMid(4),stepMid(7)]);ok(Math.round(j2.e)===Math.round((stepMid(4)+stepMid(7))/2)&&!j2.dv,'duas opinioes de patentes vizinhas: a media, sem divergencia');
  const j3=juntaOpinioes([stepMid(4),stepMid(4),stepMid(13)]);ok(Math.round(j3.e)===Math.round(stepMid(4))&&!j3.dv,'tres opinioes com uma destoando: fica a do meio, a destoante nao puxa');
  const j4=juntaOpinioes([stepMid(1),stepMid(7),stepMid(13)]);ok(Math.round(j4.e)===Math.round(stepMid(7))&&j4.dv,'bronze, ouro e lenda: entra no meio, marcado como divergente');
  const j5=juntaOpinioes([stepMid(4),stepMid(10)]);ok(j5.dv,'duas opinioes a duas patentes de distancia: divergente');
  const j6=juntaOpinioes([stepMid(4),stepMid(7),stepMid(7),stepMid(10)]);ok(Math.round(j6.e)===Math.round(stepMid(7))&&!j6.dv,'quatro opinioes: a media das duas do meio');
  const j7=juntaOpinioes([stepMid(1),stepMid(4),stepMid(7),stepMid(10),stepMid(13)]);ok(Math.round(j7.e)===Math.round(stepMid(7)),'cinco opinioes: a media das tres do meio (D-96)');
  const j8=juntaOpinioes([stepMid(4),stepMid(4),stepMid(7),stepMid(7),stepMid(13)]);ok(Math.round(j8.e)===Math.round((stepMid(4)+stepMid(7)+stepMid(7))/3)&&!j8.dv,'cinco com uma destoando: a destoante sai, as do meio pesam todas');
  const j9=juntaOpinioes([stepMid(1),stepMid(1),stepMid(7),stepMid(7),stepMid(7),stepMid(7),stepMid(7),stepMid(13),stepMid(13)]);ok(Math.round(j9.e)===Math.round(stepMid(7)),'nove opinioes: tira duas de cada ponta, ficam as cinco do meio (D-177)');
  const j10=juntaOpinioes([stepMid(1),stepMid(4),stepMid(7),stepMid(7),stepMid(7),stepMid(7),stepMid(10),stepMid(13)]);ok(Math.round(j10.e)===Math.round((stepMid(4)+stepMid(7)*4+stepMid(10))/6),'oito opinioes: ainda tira uma de cada ponta (D-177)');
  const j12=juntaOpinioes([stepMid(1),stepMid(1),stepMid(4),stepMid(7),stepMid(7),stepMid(7),stepMid(7),stepMid(7),stepMid(7),stepMid(10),stepMid(13),stepMid(13)]);ok(Math.round(j12.e)===Math.round((stepMid(4)+stepMid(7)*6+stepMid(10))/8),'doze opinioes: tira duas de cada ponta, ficam oito (D-177)');
  ok(juntaOpinioes([]).e===null,'sem opiniao: nada');
  const liga2={cfg:defCfg(),players:[],matches:[]};
  const a=mk('Autor',1500,0),b=mk('Alvo',1500,0);a.role='lancador';liga2.players.push(a,b);
  b.L.op=[{by:a.id,e:stepMid(10),ts:1}];consolida(liga2);
  ok(b.L.def&&Math.round(b.L.base)===Math.round(stepMid(10))&&b.L.rank===10,'opiniao de lancador vale, e quem nunca jogou entra direto no degrau');
  a.role='jogador';consolida(liga2);
  ok(!b.L.def&&b.L.base===liga2.cfg.startElo,'autor rebaixado a jogador: a opiniao deixa de valer');
  a.role='moderador';b.L.op.push({by:null,e:stepMid(4),ts:0});consolida(liga2);
  ok(b.L.def&&b.L.dv&&Math.round(b.L.base)===Math.round((stepMid(10)+stepMid(4))/2),'moderador + palpite antigo do cadastro divergindo: media, divergente');
  const km=KMODE.curtas;ok(kFor(liga2,km,{games:0,def:true,dv:true})===64&&kFor(liga2,km,{games:0,def:true,dv:false})===32,'entrada divergente entra com o K de quem esta sem palpite (64)');
  ok(anulaOpinioes(liga2,a.id)===1&&b.L.op.length===1,'anular as opinioes de alguem tira so as dele');
  consolida(liga2);const base1=b.L.base;b.L.op.push({by:null,e:null,ts:3});consolida(liga2);
  ok(b.L.base===base1&&b.L.def,'"nao sei" (e nulo) e resposta dada, mas fica fora da conta');
}
console.log('\n[6] calibracao');
liga.players.forEach(p=>{p.L.games=30;p.L.sessions=6});
const novato=mk('Novato',1500,0);liga.players.push(novato);
const partN=stintPart({lineups:[[novato.id,'p2','p3'],['p10','p11','p12']],gks:[null,null]});
const rn=computeElo(liga,partN,0);
ok(Math.abs(rn.deltas[novato.id])>Math.abs(rn.deltas['p2']),'novato anda mais rapido ('+rn.deltas[novato.id]+' vs '+rn.deltas['p2']+')');
const cal=mk('Cal',1500,0);
ok(calibrando(liga,cal,cal.L),'quem chega esta calibrando');
const CG=liga.cfg.calGames,CR=liga.cfg.calRachas;
ok(CG===15&&CR===3,'calibracao e fixa: 15 partidas no racha curto (~2 rachas), 3 rachas na partida unica');
cal.L.games=CG-1;cal.L.sessions=CR-1;
ok(calibrando(liga,cal,cal.L),(CG-1)+' partidas em '+(CR-1)+' rachas: ainda calibrando');
cal.L.games=CG;
ok(!calibrando(liga,cal,cal.L),CG+' partidas encerra a calibracao');
cal.L.games=6;cal.L.sessions=CR;
ok(calibrando(liga,cal,cal.L),'no racha curto, rachas nao encerram: so partidas');
liga.cfg.matchMode='unica';
ok(!calibrando(liga,cal,cal.L),'na partida unica, '+CR+' rachas encerram a calibracao mesmo com poucas partidas');
cal.L.games=CG;cal.L.sessions=CR-1;
ok(calibrando(liga,cal,cal.L),'na partida unica, partidas nao encerram: so rachas');
liga.cfg.matchMode='curtas';cal.L.games=CG;
/* a calibracao precisa corrigir um cadastro errado em uma ou duas noites */
const errado=mk('Errado',1500,0);liga.players.push(errado);
const par=['p2','p3','p10','p11','p12'].map(id=>P(liga,id));const eloAntes=par.map(x=>x.L.elo);par.forEach(x=>x.L.elo=1500);
let ganho=0;for(let i=0;i<12;i++){const r=computeElo(liga,stintPart({lineups:[[errado.id,'p2','p3'],['p10','p11','p12']],gks:[null,null]}),0,'curtas');ganho+=r.deltas[errado.id]}
par.forEach((x,i)=>x.L.elo=eloAntes[i]);liga.players.pop();
ok(ganho>=STEP*2,'12 vitorias parelhas em calibracao (K=64) sobem mais de duas divisoes ('+Math.round(ganho)+' pts)');
ok(calibrando(liga,cal,cal.G),'a patente de goleiro dele continua calibrando — sao trilhas separadas');
liga.players.forEach(p=>{['L','G'].forEach(k=>{p[k].games=0;p[k].sessions=0})});

console.log('\n[7] histerese: nao pode virar ioio');
const cut=stepMin(8);
const h=mk('Limite',Math.round(cut)-5,0);h.L.games=30;h.L.sessions=9;liga.players.push(h);h.L.rank=7;
h.L.elo=Math.round(cut)+10; updateRank(liga,h,h.L);
ok(h.L.rank===7,'passar o corte por pouco (menos que a margem) NAO promove');
h.L.elo=Math.round(cut)+30; updateRank(liga,h,h.L);
ok(h.L.rank===8,'passar o corte com folga promove');
ok(h.L.protect===liga.cfg.protectMatches,'quem sobe ganha protecao de '+liga.cfg.protectMatches+' partidas');
h.L.elo=Math.round(cut)-40;
let stayed=true;
for(let i=0;i<liga.cfg.protectMatches;i++){updateRank(liga,h,h.L);if(h.L.rank!==8)stayed=false;}
ok(stayed,'nao cai enquanto esta protegido');
updateRank(liga,h,h.L);
ok(h.L.rank===7,'depois da protecao, cai de verdade');
let flips=0,prev=h.L.rank;
for(let i=0;i<12;i++){h.L.elo=Math.round(cut)+(i%2?12:-12);updateRank(liga,h,h.L);if(h.L.rank!==prev){flips++;prev=h.L.rank}}
console.log('  oscilando +-12 pontos em volta do corte: '+flips+' mudanca(s) de patente');
ok(flips===0,'oscilacao dentro da margem nao mexe na patente');

console.log('\n[8] aplicar / recalcular / anular');
liga.matches.length=0;rebuildAll(liga);
const m1=lanca(A5,B5,0), m2=lanca(A5,B5,1), m3=lanca(A5,B5,0);
const snapOf=()=>liga.players.map(p=>p.L.elo+':'+p.L.rank+':'+p.L.games+':'+p.L.w+':'+p.G.elo+':'+p.G.games+':'+p.goals).join('|');
const snap=snapOf();
rebuildAll(liga);
ok(snap===snapOf(),'recalculo do zero bate com o incremental');
ok(P(liga,'p1').L.games===3&&P(liga,'p1').goals===3,'partidas e gols contabilizados');
m2.voided=true;rebuildAll(liga);
ok(P(liga,'p1').L.games===2,'partida anulada nao conta');
m2.voided=false;rebuildAll(liga);
ok(snap===snapOf(),'reativar devolve o estado exato');
liga.matches.length=0;rebuildAll(liga);
ok(liga.players.every(p=>p.L.elo===p.L.base&&p.L.rank===stepOf(p.L.base)),'sem partidas, todos voltam ao nivel de entrada');
ok(liga.players.every(p=>!p.sessions),'contagem de rachas tambem zera');

console.log('');console.log('[8b] contagem de rachas por jogador');
liga.matches.length=0;
['r1','r1','r1','r2'].forEach(sid=>lanca(A5,B5,0,{sid}));
rebuildAll(liga);
ok(P(liga,'p1').L.games===4&&P(liga,'p1').sessions===2,'4 partidas em 2 rachas contam como 2 rachas');
liga.matches.length=0;rebuildAll(liga);

console.log('');console.log('[8c] o formato e do racha, nao da liga');
const partM=stintPart({lineups:[A5,B5],gks:[null,null]});
const dCurta=computeElo(liga,partM,0,'curtas').deltas['p1'];
const dUnica=computeElo(liga,partM,0,'unica').deltas['p1'];
console.log('  mesma vitoria: racha curto move '+dCurta+', racha de partida unica move '+dUnica);
ok(dUnica===dCurta,'mesmo K nos dois modos: o que muda e o peso da unidade (1/n x fatia de tempo)');
const mCurta=lanca(A5,B5,0,{mode:'curtas',sid:'rA'}), mUnica=lanca(A5,B5,0,{mode:'unica',sid:'rB'});
rebuildAll(liga);
console.log('  historico misto: racha curto '+mCurta.deltas['p1']+' | racha longo '+mUnica.deltas['p1']);
ok(mCurta.deltas['p1']>0&&mUnica.deltas['p1']<0,'na partida unica o placar vale por margem: favorito de 88% ganhando so de 1-0 (0,73) PERDE pontos, enquanto no racha curto a vitoria e inteira e rende');
const congelado=JSON.stringify(mCurta.deltas);
liga.cfg.matchMode='unica';rebuildAll(liga);
ok(JSON.stringify(mCurta.deltas)===congelado,'mudar o padrao da liga nao mexe em partida ja jogada');
liga.cfg.matchMode='curtas';
liga.matches.length=0;rebuildAll(liga);

console.log('\n[9] goleiro tem patente propria');
const gk=P(liga,gk2[0]);
lanca([gk.id,'p2','p3'],['p10','p11','p12'],0,{gks:[gk.id,null]});
console.log('  patente de gol: '+(gk.G.elo-gk.G.base)+' | patente de linha: '+(gk.L.elo-gk.L.base));
ok(gk.G.elo>gk.G.base,'o goleiro ganha patente de goleiro quando o lado dele vence');
ok(gk.L.elo===gk.L.base&&gk.L.games===0,'a patente de linha dele nao se mexe');
ok(P(liga,'p2').L.elo>P(liga,'p2').L.base,'os de linha continuam pontuando na trilha de linha');
const dedo=P(liga,'p11');
lanca(['p2','p3','p4'],[dedo.id,'p12','p13'],0,{gks:[null,dedo.id]});
ok(dedo.G.games===1&&dedo.G.elo<dedo.G.base,'quem improvisa no gol mexe a patente de goleiro, nao a de linha');
ok(!P(liga,gk2[0]).gk===false,'o cadastro so diz quem costuma ir ao gol');
liga.matches.length=0;rebuildAll(liga);

console.log('\n[10] equilibrio primeiro, panelinha depois');
liga.cfg.avoidRepeat=true;
liga.matches.length=0;
/* 10 jogadores do mesmo nivel: com o equilibrio empatado, quem decide e a
   repeticao de duplas. Os 3 rachas anteriores foram sempre com os mesmos times. */
const iguais=[];for(let i=0;i<10;i++){const q=mk('Igual'+i,1500,0);liga.players.push(q);iguais.push(q.id)}
const velhoA=iguais.filter((_,i)=>i%2===0),velhoB=iguais.filter((_,i)=>i%2===1);
for(let i=0;i<3;i++)lanca(velhoA,velhoB,'draw',{sid:'rr'+i,goals:[]});
const pc=pairCounts(liga);
ok(pc[pairKey(velhoA[0],velhoA[1])]===3,'dupla que jogou junta em 3 rachas conta 3');
/* 30 montagens de cada lado: com o ruido de montagem, uma amostra pequena
   as vezes empata por acaso e o teste vira moeda.                        */
const conta=ids=>{let n=0;
  for(let t=0;t<30;t++)buildTeams(liga,ids,2).forEach(x=>{
    for(let i=0;i<x.ids.length;i++)for(let j=i+1;j<x.ids.length;j++)n+=(pc[pairKey(x.ids[i],x.ids[j])]||0)});
  return n};
const evitando=conta(iguais);
liga.cfg.avoidRepeat=false;const semEvitar=conta(iguais);liga.cfg.avoidRepeat=true;
console.log('  duplas repetidas em 30 montagens: '+evitando+' evitando, '+semEvitar+' sem evitar');
ok(evitando<semEvitar,'entre arranjos igualmente equilibrados, o app separa quem sempre joga junto');
let pior=0;
const dez=linha.slice(0,10);
for(let t=0;t<12;t++){
  const avgs=buildTeams(liga,dez,2).map(x=>teamAvg(liga,x));
  pior=Math.max(pior,Math.abs(avgs[0]-avgs[1]));
}
console.log('  com niveis diferentes, pior desequilibrio em 12 montagens: '+Math.round(pior));
ok(pior<=40,'e o equilibrio continua sendo a prioridade');
liga.matches.length=0;rebuildAll(liga);

console.log('\n[11] duelos, parcerias e numeros');
liga.matches.length=0;rebuildAll(liga);
lanca(A5,B5,0,{sid:'d1'});lanca(A5,B5,0,{sid:'d1'});lanca(A5,B5,1,{sid:'d2'});
let SL=statsLiga(liga,'sempre');
ok(SL.J['p1'].jogos===3&&SL.J['p1'].v===2&&SL.J['p1'].d===1,'3 partidas do p1: 2V 1D');
ok(SL.J['p1'].nR===2,'as 3 partidas aconteceram em 2 rachas');
ok(SL.DU['p1']['p10'].n===3&&SL.DU['p1']['p10'].v===2,'duelo p1 x p10: 3 confrontos, 2 vitorias do p1');
ok(SL.DU['p10']['p1'].v===1&&SL.DU['p10']['p1'].d===2,'do outro lado, o espelho exato');
ok(SL.PA['p1']['p2'].n===3&&SL.PA['p1']['p2'].v===2,'parceria p1+p2 conta os 3 jogos juntos');
ok(!SL.DU['p1']['p2'],'quem joga do seu lado nao vira duelo');
ok(!SL.PA['p1']['p10'],'quem joga contra nao vira parceria');
ok(!SL.DU['p1']['p1']&&!SL.PA['p1']['p1'],'ninguem duela nem faz dupla consigo mesmo');
const enc=encontros(liga,'p1','p10','sempre',false);
console.log('  historico do duelo: '+enc.map(x=>x.res+' '+x.placar.join('-')+' ('+x.fmt+')').join(' | '));
ok(enc.length===3,'o historico do duelo traz os 3 encontros');
ok(enc.every(x=>x.fmt==='5v5'),'cada encontro guarda o formato em que aconteceu');
ok(enc.filter(x=>x.res==='V').length===2,'e o resultado pelo lado de quem esta olhando');

liga.matches.length=0;rebuildAll(liga);
lanca(['p1','p2','p3'],['p10','p11'],0,{sid:'f1'});
const desigual=statsLiga(liga,'sempre');
ok(desigual.DU['p1']['p10'].n===1&&desigual.PA['p10']['p11'].n===1,'3 contra 2 conta igual: o que vale e quem estava em quadra');
const enc12=encontros(liga,'p1','p10','sempre',false);
ok(enc12.length===1&&enc12[0].fmt==='3v2','o formato do encontro sai do tamanho real dos lados');

liga.matches.length=0;rebuildAll(liga);
lanca(A5,B5,undefined,{dur:10*MIN,resultados:[0,1],
  events:[{at:5*MIN,type:'sub',side:0,out:'p1',in:'p6'}],fimA:['p6','p2','p3','p4','p5']});
const comSub=statsLiga(liga,'sempre');
ok(comSub.DU['p1']['p10'].n===1,'quem saiu duela na partida em que esteve em quadra');
ok(comSub.DU['p6']['p10'].n===1,'quem entrou tambem conta o duelo da partida');
ok(comSub.DU['p1']['p10'].v===comSub.DU['p6']['p10'].v,'e os dois levam o MESMO resultado: o da partida, nao o do trecho');
ok(!comSub.PA['p1']['p6'],'quem se substituiu nunca esteve em quadra junto');

/* goleiros que trocam de gol no meio da partida trocam tambem de escalacao */
liga.matches.length=0;rebuildAll(liga);
{
  const gA='p7',gB='p8';
  const ev={at:5*MIN,type:'gk',side:0,id:gB,gks:[gB,gA],mv:[{id:gB,de:1,para:0},{id:gA,de:0,para:1}]};
  const {stints}=partida(A5.concat(gA),B5.concat(gB),{dur:10*MIN,gks:[gA,gB],events:[ev],
    fimA:A5.concat(gB),fimB:B5.concat(gA)});
  ok(stints.length===2,'a troca de goleiro fecha o trecho');
  const dep=stints[1],part=stintPart(dep);
  ok(dep.lineups[0].includes(gB)&&!dep.lineups[0].includes(gA),'quem veio do outro gol entra na escalacao de ca');
  ok(dep.lineups[1].includes(gA)&&!dep.lineups[1].includes(gB),'e o goleiro antigo vai para o lado de la');
  ok(part[gB]&&part[gB].side===0&&part[gB].role==='G','no trecho novo ele conta como goleiro do lado novo');
  ok(part[gA]&&part[gA].side===1&&part[gA].role==='G','e o outro como goleiro do outro lado');
  /* evento gravado pela versao antiga (sem mv): quem defende um gol joga daquele lado */
  const ev2={at:5*MIN,type:'gk',side:0,id:gB,gks:[gB,gA]};
  const st2=partida(A5.concat(gA),B5.concat(gB),{dur:10*MIN,gks:[gA,gB],events:[ev2],
    fimA:A5.concat(gB),fimB:B5.concat(gA)}).stints;
  const p2=stintPart(st2[1]);
  ok(p2[gB].side===0&&p2[gA].side===1,'evento antigo sem mv tambem reconstroi cada goleiro no lado novo');
}

/* opcao "sem goleiros" dos numeros: o trecho no gol nao conta pelo time */
liga.matches.length=0;rebuildAll(liga);
lanca(A5.concat('p7'),B5.concat('p8'),0,{gks:['p7','p8']});
{
  const com=statsLiga(liga,'sempre'),sem=statsLiga(liga,'sempre',true);
  ok(com.J['p7'].jogos===1&&com.J['p7'].v===1,'com goleiros: o goleiro conta jogo e vitoria pelo lado');
  ok(!sem.J['p7']||!sem.J['p7'].jogos,'sem goleiros: quem so esteve no gol nao conta jogo nem V/E/D');
  ok(sem.J['p7']&&sem.J['p7'].minGk>0,'mas o tempo no gol continua contando');
  ok(sem.J['p8'].sofridos===com.J['p8'].sofridos,'e os gols sofridos tambem');
  ok(!sem.PA['p1']||!sem.PA['p1']['p7'],'sem goleiros: o goleiro sai das parcerias');
  ok(!sem.DU['p1']||!sem.DU['p1']['p8'],'e dos duelos');
  ok(sem.J['p1'].jogos===1&&sem.J['p1'].v===1,'os de linha seguem contando normalmente');
  ok((sem.J['p7'].pm||0)===0&&com.J['p7'].pm!==0,'sem goleiros: o +/- do goleiro nao anda');
}

liga.matches.length=0;rebuildAll(liga);
lanca(A5,B5,0,{sid:'novo'});
const velho=lanca(A5,B5,1,{sid:'velho'});
velho.ts=new Date(ANO_ATUAL()-1,5,1).getTime();
rebuildAll(liga);
ok(statsLiga(liga,'ano').J['p1'].jogos===1,'partida do ano passado fica fora do ano atual');
ok(statsLiga(liga,'sempre').J['p1'].jogos===2,'mas continua no total de sempre');
const anos=statsAnos(liga,'p1');
console.log('  ano a ano do p1: '+anos.map(a=>a.ano+' ('+a.jogos+'j '+a.v+'V)').join(' | '));
ok(anos.length===2&&anos[0].ano===ANO_ATUAL(),'ano a ano separa as temporadas, mais recente primeiro');
ok(anos[0].v===1&&anos[1].d===1,'cada ano com o seu retrospecto');
liga.matches.length=0;rebuildAll(liga);

console.log('\n[13] destaques do periodo: quem rendeu acima do esperado');
liga.matches.length=0;rebuildAll(liga);
const mFav=lanca(A5,B5,0,{goals:[]});                       // o favorito confirma
const soma=Object.keys(mFav.over).reduce((a,k)=>a+mFav.over[k],0);
console.log('  favorito vence: p1 rende '+mFav.over['p1'].toFixed(2)+' | soma da partida '+soma.toFixed(3));
ok(Math.abs(soma)<0.001,'o que um lado ganha acima do esperado o outro perde: a partida soma zero');
ok(mFav.over['p1']>0&&mFav.over['p1']<0.5,'favorito que confirma rende pouco');
liga.matches.length=0;rebuildAll(liga);
const mZeb=lanca(A5,B5,1,{goals:[]});                       // a zebra
console.log('  zebra vence: p10 rende '+mZeb.over['p10'].toFixed(2));
ok(mZeb.over['p10']>0.5,'ganhar de quem e mais forte rende muito');
ok(mZeb.over['p10']>mFav.over['p1'],'e rende mais do que confirmar favoritismo');

liga.matches.length=0;rebuildAll(liga);
for(let i=0;i<24;i++)lanca(A5,B5,1,{sid:'d'+(i%3),goals:[{pid:'p10',side:1},{pid:'p10',side:1}]});
const D=destaques(liga,5000);
console.log('  top do periodo: '+D.top.map(x=>P(liga,x.pid).name+' '+x.over.toFixed(1)).join(' | '));
ok(D.partidas===24&&D.nR===3,'conta partidas e rachas do periodo');
ok(D.top.length===3&&D.top.every(x=>B5.indexOf(x.pid)>=0),'quem venceu o time mais forte domina o top 3');
ok(D.artilheiro&&D.artilheiro.pid==='p10'&&D.artilheiro.gols===48,'artilheiro do periodo, quando os gols tem dono');

/* os melhores do racha: a escada, so entre quem apareceu no periodo */
ok(D.melhores.length===3,'tres melhores do racha');
ok(D.melhores.every(x=>[...A5,...B5].indexOf(x.pid)>=0),'so entra quem apareceu no periodo');
const degraus=D.melhores.map(x=>rt(P(liga,x.pid),x.val).rank);
console.log('  melhores: '+D.melhores.map(x=>P(liga,x.pid).name+' ('+rankLabel(liga,rt(P(liga,x.pid),x.val).rank)+')').join(' | '));
ok(degraus[0]>=degraus[1]&&degraus[1]>=degraus[2],'ordenados do maior degrau para o menor');
ok(D.melhores.every(x=>temPatente(liga,P(liga,x.pid),x.val)),'ninguem sem patente na valencia entra na lista');

/* piso dos destaques: 2 rachas OU 15 partidas (D-69) */
ok(aprDe(2,1,3)===78&&aprDe(0,3,3)===33&&aprDe(3,0,3)===100&&aprDe(0,0,0)===0,'aproveitamento em pontos: V=3, E=1 (D-69)');
liga.matches.length=0;rebuildAll(liga);
for(let i=0;i<14;i++)lanca(A5,B5,1,{sid:'so-um-racha',goals:[]});
ok(destaques(liga,5000).top.length===0,'um racha so, com menos de 15 partidas: ninguem vira destaque');
lanca(A5,B5,1,{sid:'so-um-racha',goals:[]});
ok(destaques(liga,5000).top.length>0,'15 partidas bastam, mesmo num racha so');
liga.matches.length=0;rebuildAll(liga);
for(let i=0;i<8;i++)lanca(A5,B5,1,{sid:'q'+(i%2),goals:[]});
ok(destaques(liga,5000).top.length>0,'2 rachas bastam, mesmo com poucas partidas');
const overAntes=JSON.stringify(liga.matches.map(m=>m.over));
rebuildAll(liga);
ok(JSON.stringify(liga.matches.map(m=>m.over))===overAntes,'recalculo do zero devolve o mesmo acima do esperado');

liga.matches.length=0;rebuildAll(liga);
for(let i=0;i<24;i++)lanca(A5,B5,0,{sid:'e'+(i%3),goals:[{pid:null,side:0},{pid:null,side:0}]});
ok(!destaques(liga,5000).artilheiro,'sem autor na maioria dos gols, nao inventa artilheiro');

liga.matches.length=0;rebuildAll(liga);
const gA=gk2[0],gB=gk2[1],lA=[...A5.slice(0,4),gA],lB=[...B5.slice(0,4),gB];
for(let i=0;i<10;i++)lanca(lA,lB,0,{sid:'g'+(i%3),gks:[gA,gB],score:[2,0],goals:[],   // 10 x 7 min > 1 h no gol
  events:[{at:1*MIN,type:'goal',side:0},{at:2*MIN,type:'goal',side:0}]});
const DG=destaques(liga,5000);
console.log('  goleiros: '+DG.gente.filter(x=>x.jogosG).map(x=>P(liga,x.pid).name+' '+x.sofridos+' em '+x.jogosG).join(' | '));
ok(DG.goleiro&&DG.goleiro.pid===gA,'menos vazado: o goleiro com menos gols sofridos por minuto no gol');
ok(DG.goleiro.sofridos===0&&DG.goleiro.jogosG===10&&DG.goleiro.minGk>=60*60000,'e a conta sai dos trechos em que ele estava no gol (tempo incluso)');
{ const l2=JSON.parse(JSON.stringify(liga));l2.matches=l2.matches.slice(0,3);
  ok(!destaques(l2,5000).goleiro,'com menos de 1 h no gol ninguem e apontado'); }

liga.matches.length=0;rebuildAll(liga);
ok(destaques(liga,30).partidas===0,'sem partida no periodo, o bloco nao inventa destaque');

console.log('\n[12] desempenho');
const t1=Date.now();
for(let i=0;i<400;i++)lanca(A5,B5,i%3===0?1:0);
rebuildAll(liga);
console.log('  '+liga.matches.length+' partidas recalculadas em '+(Date.now()-t1)+' ms');
ok(Date.now()-t1<2000,'recalculo integral abaixo de 2 s');
const t2=Date.now();const painel=statsLiga(liga,'sempre');
console.log('  painel de numeros (duelos e parcerias de todos) em '+(Date.now()-t2)+' ms');
ok(Date.now()-t2<300,'painel de numeros abaixo de 300 ms com '+liga.matches.length+' partidas');
ok(Object.keys(painel.DU).length>0,'e ele volta com duelos preenchidos');

console.log('\n[14] gol contra');
{
  const gA=P(liga,A5[0]).goals,gB=P(liga,B5[0]).goals;
  const jbAntes=(statsLiga(liga,'sempre').J[B5[0]]||{gols:0}).gols;
  lanca(A5,B5,0,{score:[2,0],goals:[{pid:A5[0],side:0},{pid:B5[0],side:0,own:true}]});
  ok(P(liga,A5[0]).goals===gA+1,'gol normal conta para o autor');
  ok(P(liga,B5[0]).goals===gB,'gol contra NAO conta como gol do autor');
  ok(P(liga,B5[0]).gc===1,'gol contra fica registrado a parte (gc)');
  rebuildAll(liga);
  ok(P(liga,B5[0]).gc===1&&P(liga,B5[0]).goals===gB,'e sobrevive ao recalculo');
  ok((statsLiga(liga,'sempre').J[B5[0]]||{gols:0}).gols===jbAntes,'artilharia do painel ignora o gol contra');
}

console.log('\n[15] dupla inseparavel');
{
  ok(JUNTOS_MIN===20,'o piso do aviso e 20 partidas (~3 rachas sempre juntos), proporcional a calibracao de 15');
  const x=mk('Cola1',stepMid(6),0),y=mk('Cola2',stepMid(6),0);liga.players.push(x,y);
  const outros=[];for(let i=0;i<8;i++){const q=mk('Out'+i,stepMid(6),0);liga.players.push(q);outros.push(q.id)}
  for(let i=0;i<22;i++)lanca([x.id,y.id,...outros.slice(0,3)],outros.slice(3,8),i%2,{sid:'s-cola'+Math.floor(i/8)});
  const j=inseparaveis(liga);
  ok(j.some(d=>(d.a===x.id&&d.b===y.id)||(d.a===y.id&&d.b===x.id)),'22 partidas sempre juntos (~3 rachas): a dupla e apontada');
  ok(x.L.elo===y.L.elo,'e de fato os dois tem o mesmo elo — o motivo do aviso');
  ok(!j.some(d=>d.a===outros[0]&&d.b===outros[1]&&d.pct<JUNTOS_PCT),'quem tambem jogou separado nao e apontado');
}

console.log('\n[16] improviso no gol e gol de goleiro (D-110)');
{
  const lin=mk('Linha',stepMid(7),0);lin.L.op=[{by:null,e:stepMid(7),ts:1}];lin.G.op=[];
  const gol=mk('Fixo',stepMid(7),1);gol.G.op=[{by:null,e:stepMid(7),ts:1}];gol.L.op=[];
  liga.players.push(lin,gol);liga.matches.length=0;rebuildAll(liga);
  ok(lin.G.base===entradaImproviso(liga.cfg.startElo)&&lin.G.base===stepMid(4),'linha sem opiniao de goleiro entra no gol uma patente abaixo (Bronze 2 = 1300)');
  ok(lin.L.base===stepMid(7),'e a linha dele segue na entrada dele');
  ok(gol.G.base===stepMid(7)&&gol.L.base===liga.cfg.startElo,'goleiro fixo: gol pela opiniao, linha no padrao');
  ok(!temPatente(liga,lin,'G')&&calibrando(liga,lin,lin.G)&&!lin.G.def,'improviso continua sem patente, calibrando e com K de quem nao tem palpite');
  const m={ts:Date.now(),stints:[{from:100,to:200,dur:100,w:1,counted:true,lineups:[['a','b'],['c','d']],gks:['a','c'],score:[2,0],result:0}],
    goals:[{pid:'a',side:0,own:false,t:150},{pid:'b',side:0,own:false,t:150}]};
  ok(roleNoGol(liga,m,m.goals[0])==='G'&&roleNoGol(liga,m,m.goals[1])==='L','gol do goleiro e gol de linha separados pela funcao no instante do gol');
  liga.players=liga.players.filter(p=>p!==lin&&p!==gol);rebuildAll(liga);
}

console.log('\n[17] Elo de largada de todos os titulares e Δ por papel (D-118)');
{
  liga.matches.length=0;rebuildAll(liga);
  const gA='p15',gB='p16';
  /* p15 começa no gol e sai aos 6 s (trecho descartado); p3 vai para o gol aos 4' e joga o resto lá */
  const evs=[{at:6000,type:'sub',side:0,out:gA,in:'p6',gks:['p6',gB]},
             {at:4*MIN,type:'gk',side:0,id:'p3',gks:['p3',gB],mv:[]}];
  const antesL=elo('p3','L'),antesG=elo('p3','G'),preGk=elo(gA,'G');
  const m=lanca(A5.concat(gA),B5.concat(gB),0,{dur:10*MIN,gks:[gA,gB],events:evs,resultados:[0,'draw',0],
    fimA:['p1','p2','p3','p4','p5','p6'],fimB:B5.concat(gB)});
  ok(m.stints.length===3&&!m.stints[0].counted,'o trecho de 6 s foi descartado');
  ok(m.pre[gA]===preGk,'o titular que saiu no trecho descartado tem o Elo de largada gravado (pela patente de goleiro, que era o papel dele)');
  ok(m.startLineups[0].concat(m.startLineups[1]).every(id=>typeof m.pre[id]==='number'),'todos os titulares tem Elo de largada: a chance no apito nao some');
  ok(m.papel['p3']&&m.papel['p3'].L&&m.papel['p3'].G,'quem fez linha e gol tem um Δ por papel');
  ok(m.papel['p3'].L.d+m.papel['p3'].G.d===m.deltas['p3'],'a soma dos papeis e o total da partida');
  ok(m.papel['p3'].L.pre===antesL&&m.papel['p3'].G.pre===antesG,'cada papel guarda o seu proprio "antes"');
  ok(Math.round(antesL+m.papel['p3'].L.d)===Math.round(elo('p3','L'))&&Math.round(antesG+m.papel['p3'].G.d)===Math.round(elo('p3','G')),'antes + Δ = depois, em cada patente');
  ok(!m.papel['p2'].G&&m.papel['p2'].L.d===m.deltas['p2'],'quem so jogou na linha tem um papel so');
}

console.log('\n[18] movimentos de nivel: inicio e fim do periodo, nao o nivel de hoje (D-155)');
{
  const liga={id:'y',name:'t',cfg:defCfg(),players:[],matches:[],sessions:[],live:null};
  const p=mk('Zé',1000,0);liga.players.push(p);p.L.def=true;p.L.games=5;p.L.rank=10;   // com patente
  /* agosto: Ouro 1 (9) → Ouro 2 (10) · setembro: Ouro 2 (10) → Ouro 1 (9) → Ouro 2 (10) · hoje: Ouro 2 */
  const ago=[{id:'a1',ts:Date.UTC(2026,7,1),moves:[{pid:p.id,role:'L',dir:1,from:9,rank:10}]}];
  const set=[{id:'s1',ts:Date.UTC(2026,8,1),moves:[{pid:p.id,role:'L',dir:-1,from:10,rank:9}]},
             {id:'s2',ts:Date.UTC(2026,8,8),moves:[{pid:p.id,role:'L',dir:1,from:9,rank:10}]}];
  const mA=movimentos(liga,ago),mS=movimentos(liga,set),mT=movimentos(liga,ago.concat(set));
  ok(mA.length===1&&mA[0].de===9&&mA[0].para===10&&mA[0].n===1,'agosto: saiu de Ouro 1 e chegou em Ouro 2');
  ok(mS.length===0,'setembro: caiu e voltou — começou e terminou em Ouro 2, não é movimento');
  ok(mT.length===1&&mT[0].de===9&&mT[0].para===10,'agosto+setembro: início de agosto → fim de setembro');
  const velho=[{id:'v1',ts:1,moves:[{pid:p.id,role:'L',dir:1,rank:7}]}];   // partida antiga, sem `from`
  ok(movimentos(liga,velho)[0].de===6,'movimento sem `from` (versão antiga) lê rank − dir');
}

console.log('\n[19] empate no ranking: primeiro o de maior patente (D-159)');
{
  const liga={id:'z',name:'t',cfg:defCfg(),players:[],matches:[],sessions:[],live:null};
  const a=mk('Alto',1500,0),b=mk('Baixo',1100,0),g=mk('Gol',1700,1);liga.players.push(a,b,g);
  [a,b].forEach(p=>{p.L.def=true;p.L.games=5});g.G.def=true;g.G.games=5;
  const J={};J[b.id]={pid:b.id,nR:2,jogos:4,v:2,e:0,d:2,gols:3,golsGk:0,min:60*60000,minGk:0,pm:0,over:0,best:0,seq:0,sofridos:0};
  J[a.id]={pid:a.id,nR:2,jogos:4,v:2,e:0,d:2,gols:3,golsGk:0,min:60*60000,minGk:0,pm:0,over:0,best:0,seq:0,sofridos:0};
  J[g.id]={pid:g.id,nR:2,jogos:4,v:2,e:0,d:2,gols:0,golsGk:3,min:60*60000,minGk:60*60000,pm:0,over:0,best:0,seq:0,sofridos:0};
  const R=listasRk(J,{},x=>x.min-x.minGk,1,liga);
  ok(R.pct[0].pid===g.id&&R.pct[1].pid===a.id&&R.pct[2].pid===b.id,'mesmo aproveitamento: Diamante no gol, depois Prata, depois Ferro');
  ok(patDe(liga,J[g.id])>patDe(liga,J[a.id]),'o goleiro vale pela patente de goleiro');
  ok(posEmpate(R.pct,x=>aprDe(x.v,x.e,x.jogos)).join(',')==='1,1,1','a posição continua dividida (D-89)');
}

console.log('\n[20] chamada: proxima data, abertura, corte e espera (D-165)');
{
  const liga={id:'c',name:'t',cfg:defCfg(),players:[],matches:[],sessions:[],live:null};
  ['A','B','C','D','E'].forEach(n=>liga.players.push(mk(n,1500,0)));
  const ids=liga.players.map(p=>p.id);
  ok(proximaChamada(liga)===null,'sem chamada ligada nao ha proxima');
  liga.cfg.chamada=Object.assign(chamadaDef(5),{on:true,dias:[{dow:4,hora:'19:00'}],linha:2,gol:1,abre:4});   // quinta 19h
  ok(chamadaDef(5).linha===12&&chamadaDef(7).linha===18&&chamadaDef(11).linha===20&&chamadaDef(5).gol===3,'vagas sugeridas pelo formato: 3 times de linha + 3 goleiros');
  ok(chamadaDef(5).dias.length===1,'padrao: uma vez por semana');
  const velha=chamadaNorm({on:true,dow:2,hora:'20:30',linha:10,gol:2},5);
  ok(velha.dias.length===1&&velha.dias[0].dow===2&&velha.dias[0].hora==='20:30'&&velha.dow===undefined&&velha.linha===10,'liga gravada com dow/hora vira dias:[{dow,hora}]');
  const ter=new Date(2026,8,15,10,0).getTime();          // terca 15/09/2026 10h
  let ch=proximaChamada(liga,ter);
  ok(ch&&ch.dia==='2026-09-17'&&ch.aberta&&!ch.hoje,'terca: proximo e quinta 17/09, e a lista (4 dias) ja abriu');
  ok(chamadaTitulo(ch)==='qui 17/09 · 19h','titulo curto: '+chamadaTitulo(ch));
  liga.cfg.chamada.abre=1;
  ok(!proximaChamada(liga,ter).aberta&&isoDia(proximaChamada(liga,ter).abre)==='2026-09-16','abre 1 dia antes: fechada na terca, abre quarta 0h');
  /* hora em que a lista abre (D-184): 2 dias antes as 20h = terca 20h */
  liga.cfg.chamada.abre=2;liga.cfg.chamada.abreHora='20:00';
  ok(!proximaChamada(liga,ter).aberta&&proximaChamada(liga,ter).abre===new Date(2026,8,15,20,0).getTime(),'2 dias antes as 20h: terca 10h ainda fechada, abre terca 20h');
  ok(proximaChamada(liga,new Date(2026,8,15,20,0).getTime()).aberta,'terca 20h em ponto: aberta');
  ok(chamadaNorm({abreHora:'25:99'},5).abreHora==='00:00'&&chamadaNorm({},5).abreHora==='00:00','hora de abrir invalida ou ausente vira 0h');
  liga.cfg.chamada.abre=4;liga.cfg.chamada.abreHora='00:00';
  ch=proximaChamada(liga,new Date(2026,8,17,18,0).getTime());
  ok(ch.dia==='2026-09-17'&&ch.hoje,'quinta 18h: e hoje');
  ch=proximaChamada(liga,new Date(2026,8,17,21,30).getTime());
  ok(ch.dia==='2026-09-17','quinta 21h30: ainda e o de hoje (ate 3 h depois da hora)');
  ch=proximaChamada(liga,new Date(2026,8,17,23,0).getTime());
  ok(ch.dia==='2026-09-24'&&!ch.hoje,'quinta 23h: ja e o da semana que vem');
  liga.cfg.chamada.pula=['2026-09-17'];
  ok(proximaChamada(liga,ter).dia==='2026-09-24','data cancelada e pulada');
  ok(chamadaCancelada(liga,ter)==='2026-09-17','a cancelada entre hoje e a proxima fica a vista para desfazer');
  ok(chamadaCancelada(liga,new Date(2026,8,18).getTime())===null,'passou: nao ha mais o que desfazer');
  liga.cfg.chamada.pula=[];
  /* duas vezes por semana: vale a mais perto (D-170) */
  liga.cfg.chamada.dias=[{dow:4,hora:'19:00'},{dow:6,hora:'10:00'}];
  ok(proximaChamada(liga,ter).dia==='2026-09-17','terca: quinta vem antes de sabado');
  ok(proximaChamada(liga,new Date(2026,8,18,9,0).getTime()).dia==='2026-09-19'&&proximaChamada(liga,new Date(2026,8,18,9,0).getTime()).hora==='10:00','sexta: o proximo e sabado 10h');
  ok(proximaChamada(liga,new Date(2026,8,19,14,0).getTime()).dia==='2026-09-24','sabado 14h (10h + 3 h ja passou): quinta que vem');
  liga.cfg.chamada.dias=[{dow:4,hora:'19:00'}];
  /* vagas so de uma data: quando da 4 na espera, abre mais um time */
  liga.cfg.chamada.vagas={'2026-09-17':{linha:5,gol:1}};
  ok(vagasDe(liga.cfg.chamada,'2026-09-17').linha===5&&vagasDe(liga.cfg.chamada,'2026-09-17').proprio&&vagasDe(liga.cfg.chamada,'2026-09-24').linha===2&&!vagasDe(liga.cfg.chamada,'2026-09-24').proprio,'vagas proprias valem so naquela data');
  liga.cfg.chamada.vagas={};
  /* listas: ordem de chegada pelo carimbo do servidor, corte no maximo */
  const dia='2026-09-17';
  ok(confirmar(liga,dia,ids[0],'L','a',100)&&confirmar(liga,dia,ids[1],'L','b',300)&&confirmar(liga,dia,ids[2],'L','c',200),'tres confirmam na linha');
  ok(!confirmar(liga,dia,ids[0],'L','a',999),'confirmar de novo no mesmo papel nao muda nada');
  liga.rsvps.find(r=>r.pid===ids[1]&&r.papel==='L').at=150;  // o servidor carimbou B antes de C
  let X=listaChamada(liga,dia);
  ok(X.L.dentro.map(r=>r.pid).join()===[ids[0],ids[1]].join()&&X.L.espera.map(r=>r.pid).join()===ids[2],'2 vagas: A e B dentro (pelo `at`), C na espera');
  ok(minhaChamada(liga,dia,ids[1]).pos===2&&minhaChamada(liga,dia,ids[2]).espera===1&&minhaChamada(liga,dia,ids[4])===null,'posicao: B e o 2o, C e o 1o da espera, E nao esta');
  const nAntes=liga.rsvps.length;
  desconfirmar(liga,dia,ids[0],'a',250);X=listaChamada(liga,dia);
  ok(X.L.dentro.length===2&&X.L.dentro[1].pid===ids[2]&&!X.L.espera.length,'A desiste: C sobe sozinho');
  ok(liga.rsvps.length===nAntes+1&&liga.rsvps[liga.rsvps.length-1].papel===null,'sair e um evento a mais, nao um apagamento (D-171)');
  ok(!desconfirmar(liga,dia,ids[0],'a',260),'sair de novo nao gera evento');
  ok(minhaChamada(liga,dia,ids[0])===null,'quem saiu nao esta em lista nenhuma');
  ok(listaChamada(liga,dia,120).L.dentro.length===1&&listaChamada(liga,dia,120).L.dentro[0].pid===ids[0],'a lista como estava num instante: so A tinha confirmado ate 120');
  confirmar(liga,dia,ids[3],'G','d',400);confirmar(liga,dia,ids[4],'G','e',500);
  X=listaChamada(liga,dia);
  ok(X.G.dentro.length===1&&X.G.espera[0].pid===ids[4],'gol tem a propria lista e a propria espera');
  ok(confirmar(liga,dia,ids[1],'G','b',600),'B troca da linha para o gol');
  const b=estadoChamada(liga,dia)[ids[1]];
  ok(b.papel==='G'&&b.at===undefined&&b.t===600,'trocar e evento novo sem carimbo: vai para o fim da outra lista');
  ok(eventosChamada(liga,dia).filter(r=>r.pid===ids[1]).length===2,'a historia de B guarda a linha e depois o gol');
  X=listaChamada(liga,dia);
  ok(X.G.espera.map(r=>r.pid).join()===[ids[4],ids[1]].join()&&X.L.dentro.length===1,'B e o ultimo da espera do gol, e a linha ficou so com C');
  liga.players[2].arq=1;
  ok(listaChamada(liga,dia).L.dentro.length===0,'arquivado some da lista');
  liga.players[2].arq=null;
  ok(listaChamada(liga,'2026-09-24').n===0,'outra data, outra lista');
  const txt=textoChamada(liga,{dia,hora:'19:00'},'L');
  ok(/^Racha qui 17\/09 · 19h\n\nGol \(1\/1\)\n1\. D\nEspera: E, B\n\nLinha \(1\/2\)\n1\. C\n\nConfirme no app: L$/.test(txt),'texto para o grupo (gol primeiro):\n'+txt);
  /* depois do racha: quem faltou e quem saiu em cima da hora (D-171) */
  const hora=new Date(2026,8,17,19,0).getTime();
  confirmar(liga,dia,ids[0],'L','a',hora-5*3600000);            // A volta 5 h antes (1 vaga? nao: 2 vagas — C e A dentro)
  desconfirmar(liga,dia,ids[3],'d',hora-40*60000);              // D (gol) sai 40 min antes
  const sess={chamada:dia,chamadaTs:hora,started:hora+10*60000,presentIds:[ids[2]]};
  const r=chamadaDoRacha(liga,sess);
  ok(r.faltou.join()===[ids[0],ids[4]].join(),'faltou: A (linha) e E (subiu no gol quando D saiu) estavam dentro no apito e nao vieram: '+r.faltou.map(i=>nameOf(liga,i)));
  ok(r.tarde.length===1&&r.tarde[0].pid===ids[3]&&r.tarde[0].min===40,'saiu em cima da hora: D, 40 min antes');
  ok(r.semAviso.join()===[ids[0],ids[4]].join(),'sem aviso = faltou e nao avisou');
  ok(chamadaDoRacha(liga,{presentIds:[]})===null,'racha sem chamada nao tem o que dizer');
  /* confirmado por outro x confirmou a si mesmo (D-178): `by` e a conta dona do perfil */
  liga.players[0].owner='a';liga.players[4].owner=null;
  ok(!porOutro(liga,estadoChamada(liga,dia)[ids[0]])&&porOutro(liga,estadoChamada(liga,dia)[ids[4]]),'A confirmou a si mesmo (by = dono); E foi confirmado por "e" sem ter conta');
  let r2=chamadaDoRacha(liga,sess);
  ok(r2.proprio.join()===ids[0]&&r2.porOutro.length===1&&r2.porOutro[0].pid===ids[4]&&r2.porOutro[0].by==='e','faltou em duas contas: A (proprio) e E (por outro, "e")');
  ok(minhaChamada(liga,dia,ids[4]).por==='e'&&minhaChamada(liga,dia,ids[0]).por===null,'minhaChamada diz quem confirmou, quando nao foi a pessoa');
  /* assumir: evento novo, meu, com `ref` = a hora que valia na fila — a vez nao muda */
  const dia2='2026-09-24';liga.players[1].owner='b';
  confirmar(liga,dia2,ids[0],'L','a',100);confirmar(liga,dia2,ids[1],'L','x',200);confirmar(liga,dia2,ids[2],'L','c',300);
  liga.rsvps.find(r=>r.dia===dia2&&r.pid===ids[1]).at=210;   // o servidor carimbou B
  ok(!assumir(liga,dia2,ids[0],'a',900),'quem confirmou a si mesmo nao tem o que assumir');
  ok(!assumir(liga,dia2,ids[4],'e',900),'quem nao esta na lista nao assume nada');
  ok(assumir(liga,dia2,ids[1],'b',900),'B assume a confirmacao que x fez por ele');
  const bb=estadoChamada(liga,dia2)[ids[1]];
  ok(bb.by==='b'&&bb.papel==='L'&&bb.ref===210&&bb.t===900&&bb.at===undefined,'o evento "confirmo" e de B, no mesmo papel, ref = at do evento assumido, sem carimbo');
  ok(listaChamada(liga,dia2).L.dentro.map(r=>r.pid).join()===[ids[0],ids[1]].join()&&listaChamada(liga,dia2).L.espera[0].pid===ids[2],'B continua o 2o: assumir nao manda para o fim da fila');
  ok(!assumir(liga,dia2,ids[1],'b',950)&&minhaChamada(liga,dia2,ids[1]).por===null,'assumido, nao e mais "por outro"');
  ok(listaChamada(liga,dia2,500).L.dentro.length===2,'a lista num instante antes do "confirmo" continua a mesma');
  /* endereco da quadra saiu (D-183): `local`/`geo` gravados antes somem na normalizacao */
  const cn=chamadaNorm(Object.assign({},liga.cfg.chamada,{local:'Rua X, 1',geo:{lat:1,lon:2}}),liga.cfg.format);
  ok(!('local' in cn)&&!('geo' in cn)&&typeof mapaUrl==='undefined','sem endereco nem coordenada na agenda; sem link de mapa');
}

console.log('\n[21] maior seca: minutos de linha seguidos sem gol (D-225)');
{
  const liga={id:'s',name:'t',cfg:defCfg(),players:[],matches:[],sessions:[],live:null};
  const MN=60000,H=3600000;
  /* cada partida: um trecho de `dur` min começando em `ini`; gols em minutos de jogo */
  const pt=(id,ini,dur,lin,gks,gols,score)=>({id,ts:ini+dur*MN,startedAt:ini,endedAt:ini+dur*MN,sessionId:'r'+id,voided:false,result:'draw',events:[],
    stints:[{from:ini,to:ini+dur*MN,dur:dur*MN,w:1,counted:true,lineups:lin,gks,score:score||[0,0],result:'draw'}],
    goals:gols.map(g=>({pid:g[0],side:g[1],own:!!g[3],t:ini+g[2]*MN}))});
  const T6=Date.UTC(2026,0,10,12),T7=Date.UTC(2027,0,10,12);
  liga.matches.push(
    pt('1',T6,60,[['a','b','g1'],['c','d','g2']],['g1','g2'],[['a',0,10]],[1,0]),          // a marca aos 10'
    pt('2',T6+2*H,60,[['a','b','g1'],['c','d','g2']],['g1','g2'],[]),                      // ninguém marca
    pt('3',T6+4*H,30,[['b','c','a'],['d','g2']],['a','g2'],[['a',0,5],['b',1,10,1]],[1,1]), // a no gol marca; b faz contra
    pt('4',T7,20,[['a','c','g1'],['d','g2']],['g1','g2'],[['a',0,5]],[1,0]),               // no ano seguinte, a marca aos 5'
    pt('5',T7+2*H,100,[['a','c','g1'],['d','g2']],['g1','g2'],[]));                        // e passa 100 min sem marcar
  const {J}=statsLiga(liga,'sempre',null);
  const mn=ms=>Math.round(ms/MN);
  ok(mn(J.a.secas[0].ms)===115&&J.a.secas[0].fim===T7+5*MN,'a: 50+60 de linha, o tempo no gol para o relógio (gol do gol não zera), 5 na seguinte = 115, encerrada pelo gol ('+J.a.secas.map(s=>mn(s.ms))+')');
  ok(mn(J.a.seca)===115&&J.a.secaAgora,'a: depois do gol, 15+100 = 115 de novo, aberta até hoje');
  ok(J.a.secas[0].ini===T6+60*MN&&J.a.secas[0].n===3,'a seca encerrada de a começou no racha 1 e passou por 3 rachas (o 3, no gol, não conta)');
  ok(J.b.secaIni===T6+60*MN&&Object.keys(J.b.secaRs).length===3&&J.b.secaUlt===T6+4*H+30*MN,'a aberta de b: do racha 1 ao 3, 3 rachas');
  ok(J.a.secaIni===T7+20*MN&&Object.keys(J.a.secaRs).length===2,'depois do gol, a seca nova de a começa no mesmo racha do gol');
  ok(mn(J.b.seca)===150&&J.b.secaAgora&&!J.b.secas.length,'b: nunca marcou; gol contra não zera = 150, em seca agora');
  ok(J.g1.secaMax===0&&J.g2.secaMax===0,'goleiro fixo não tem seca: só minuto de linha conta');
  ok(mn(J.c.seca)===270,'c: 60+60+30+20+100 sem gol = 270');
  const R=listasRk(J,{},x=>x.min-x.minGk,1,liga);
  ok(R.seca.map(x=>x.pid).join()==='c,d,b,a,a','cada seca é uma linha, a mesma pessoa pode voltar ('+R.seca.map(x=>x.pid+':'+mn(x.ms)).join()+')');
  ok(R.seca.map(x=>x.agora?1:0).join('')==='11110','empate no minuto: a que segue até hoje vem antes da encerrada');
  ok(R.seca[4].ini===T6+60*MN&&R.seca[4].n===3&&R.seca[4].fim===T7+5*MN,'a linha da seca encerrada leva início, fim e quantos rachas');
  /* período passado: a seca aberta no fim de 2026 só é "agora" se não houve gol depois */
  const J6=statsLiga(liga,2026,null).J,R6=listasRk(J6,{},x=>x.min-x.minGk,1,liga);
  ok(R6.seca.map(x=>x.pid+':'+mn(x.ms)).join()==='b:150,c:150,d:150,a:110','em 2026 a seca é cortada no fim do período ('+R6.seca.map(x=>x.pid+':'+mn(x.ms)).join()+')');
  ok(!R6.seca.find(x=>x.pid==='a').agora&&R6.seca.find(x=>x.pid==='b').agora,'a marcou em 2027: a seca dele de 2026 não é de agora; b segue sem marcar');
  const sohLinha=statsLiga(liga,'sempre','G').J;
  ok(!sohLinha.a||sohLinha.a.secaMax===0,'na leitura do gol não há seca');
}

console.log('\n[22] cansaço na expectativa: minutos seguidos em quadra (D-227)');
{
  const liga={id:'k',name:'t',cfg:defCfg(),players:[],matches:[],sessions:[],live:null};
  const ids=['a','b','c','d','e','f','g','h','i'];ids.forEach(n=>{const p=mk(n,1500,0);p.id=n;liga.players.push(p)});
  const MN=60000,T0=Date.UTC(2026,5,6,12);
  /* trechos: [[lineupA,lineupB,dur min],...] em sequência a partir de `ini` */
  const pt=(id,ini,trs,result)=>{let t=ini;const stints=trs.map(([A,B,d])=>{const st={from:t,to:t+d*MN,dur:d*MN,w:1,counted:true,lineups:[A,B],gks:[null,null],score:[0,0],result:result};t+=d*MN;return st});
    return {id,ts:t,startedAt:ini,endedAt:t,sessionId:'r',voided:false,result,events:[],goals:[],stints,lineups:[trs[0][0],trs[0][1]],startLineups:[trs[0][0],trs[0][1]],gks:[null,null]}};
  const m1=pt('1',T0,[[['a','b','c'],['d','e','f'],7]],0);
  const m2=pt('2',T0+8*MN,[[['a','b','c'],['g','h','i'],4],[['a','b','d'],['g','h','i'],3]],0);   // c sai aos 4', d entra
  liga.matches.push(m1,m2);
  const seg=seguidosNoRacha(liga,'r',T0+60*MN),mn=x=>Math.round((x||0)/MN);
  ok(mn(seg.a)===14&&mn(seg.b)===14,'quem ficou nas duas soma: 7+7 = 14');
  ok(mn(seg.c)===0,'quem saiu antes do fim descansou: zera');
  ok(mn(seg.d)===3&&mn(seg.e)===0&&mn(seg.f)===0,'quem ficou de fora zera; quem entrou no fim soma só o que jogou desde o descanso');
  ok(mn(seg.g)===7,'quem entrou na segunda tem 7');
  const c=cansacoLados(liga,'r',T0+60*MN,[['a','b','c'],['g','h','i']],[null,null]);
  ok(Math.abs(c[0]-CANS_ELO_MIN*28/3)<0.11&&Math.abs(c[1]-CANS_ELO_MIN*7)<0.11,'o lado desconta a média dos minutos seguidos × coeficiente ('+c+')');
  ok(cansacoLados(liga,'r',T0+60*MN,[['a','b'],['e','f']],[null,null])[0]===+(CANS_ELO_MIN*CANS_TETO).toFixed(1),'teto de '+CANS_TETO+' min');
  ok(cansacoLados(liga,null,T0+60*MN,[['a'],['e']],[null,null]).join()==='0,0','partida avulsa (sem racha) não tem cansaço');
  const part=stintPart({lineups:[['a','b'],['e','f']],gks:[null,null]});
  const sem=computeElo(liga,part,1,'curtas',1),com=computeElo(liga,part,1,'curtas',1,[40,0]);
  ok(com.exp[0]<sem.exp[0]&&com.deltas.a>sem.deltas.a,'o lado cansado que perde: chance menor, perde menos pontos');
  const venc=computeElo(liga,part,0,'curtas',1,[40,0]),vSem=computeElo(liga,part,0,'curtas',1);
  ok(venc.deltas.a>vSem.deltas.a,'o lado cansado que vence ganha mais');
  const m3=pt('3',T0+20*MN,[[['a','b','g'],['e','f','c'],7]],1);liga.matches.push(m3);rebuildAll(liga);
  ok(m3.cans[0]>m3.cans[1]&&m1.cans.join()==='0,0','o motor grava o cansaço de largada na partida (a primeira do racha não tem)');
}

console.log('\n[23] estilo de jogo: votos e ao menos um de cada por time (D-230)');
{ const lg={id:'e',name:'e',cfg:defCfg(),players:[],matches:[],sessions:[],live:null};S.ligas=[lg];S.active='e';
  const q=[];for(let i=0;i<10;i++){const x=mk('E'+i,1500+(i%5)*20,0);lg.players.push(x);q.push(x)}
  const [a,b,c,d]=q;
  ok(estiloDe(lg,a).v===null,'sem voto: sem estilo');
  a.est=[{by:a.id,v:'F',ts:1}];ok(estiloDe(lg,a).v==='F','só o próprio voto: vale ele');
  a.est.push({by:b.id,v:'A',ts:2});ok(estiloDe(lg,a).v==='F','próprio (peso 2) × um contra: 2/3 ≥ 60% → frente');
  a.est.push({by:c.id,v:'A',ts:3});ok(estiloDe(lg,a).v==='D','próprio × dois contra: empate → misto');
  a.est.push({by:d.id,v:'A',ts:4});ok(estiloDe(lg,a).v==='A','próprio × três contra (3 de 5 = 60%): os outros prevalecem');
  a.est.push({by:q[4].id,v:'A',ts:5});q[4].arq=Date.now();ok(estiloDe(lg,a).n===4,'voto de quem saiu da liga não conta');delete q[4].arq;
  /* montagem: 2 de frente e 2 de atrás em 10 → cada time de 5 tem um de cada (o mesmo nível em todos: dá sem perder equilíbrio) */
  q.forEach(x=>{delete x.est;x.L.elo=1500});
  q[0].est=[{by:q[0].id,v:'F',ts:1}];q[1].est=[{by:q[1].id,v:'F',ts:1}];q[2].est=[{by:q[2].id,v:'A',ts:1}];q[3].est=[{by:q[3].id,v:'A',ts:1}];
  let bons=0;for(let k=0;k<40;k++){const t=buildTeams(lg,q.map(x=>x.id),2);
    if(t.every(x=>{const e=x.ids.map(id=>estiloDe(lg,P(lg,id)).v);return e.includes('F')&&e.includes('A')}))bons++}
  ok(bons===40,'times de mesmo nível: sempre um de frente e um de atrás em cada ('+bons+'/40)');
  /* "os dois" cobre o que falta */
  q[1].est=[{by:q[1].id,v:'D',ts:1}];q[3].est=[{by:q[3].id,v:'D',ts:1}];
  let cob=0;for(let k=0;k<40;k++){const t=buildTeams(lg,q.map(x=>x.id),2);
    if(t.every(x=>{const e=x.ids.map(id=>estiloDe(lg,P(lg,id)).v);return (e.includes('F')||e.includes('D'))&&(e.includes('A')||e.includes('D'))&&e.filter(v=>v).length>=2}))cob++}
  ok(cob===40,'quem joga "nos dois" completa o time ('+cob+'/40)');
  /* o equilíbrio manda: o estilo só desempata, dentro da margem invisível (REPEAT_TOL) */
  q.forEach(x=>delete x.est);const els=[1810,1720,1660,1600,1560,1530,1490,1450,1400,1350];q.forEach((x,i)=>x.L.elo=els[i]);
  q[0].est=[{by:q[0].id,v:'F',ts:1}];q[5].est=[{by:q[5].id,v:'F',ts:1}];q[1].est=[{by:q[1].id,v:'A',ts:1}];q[6].est=[{by:q[6].id,v:'A',ts:1}];
  let pior=0;for(let k=0;k<30;k++){const t=buildTeams(lg,q.map(x=>x.id),2),av=t.map(x=>teamAvg(lg,x));pior=Math.max(pior,Math.abs(av[0]-av[1]))}
  q.forEach(x=>delete x.est);let piorSem=0;for(let k=0;k<30;k++){const t=buildTeams(lg,q.map(x=>x.id),2),av=t.map(x=>teamAvg(lg,x));piorSem=Math.max(piorSem,Math.abs(av[0]-av[1]))}
  ok(pior<=piorSem+REPEAT_TOL,'o estilo nunca custa mais que a margem de desempate ('+REPEAT_TOL+'): pior '+Math.round(pior)+' com estilo, '+Math.round(piorSem)+' sem');
  /* ordem dos desempates (D-232): dupla repetida vem antes da posição. f1 e f2 (frente) já jogaram
     com a1 e a2 (atrás) em vários rachas, e nunca entre si: separar as duplas pede f1+f2 juntos,
     a posição pede um de frente em cada. Ganha a dupla. */
  q.forEach(x=>{delete x.est;delete x.mov;x.L.elo=1500});
  const [f1,f2,a1,a2]=q.map(x=>x.id);[f1,f2].forEach(id=>P(lg,id).est=[{by:id,v:'F',ts:1}]);[a1,a2].forEach(id=>P(lg,id).est=[{by:id,v:'A',ts:1}]);
  lg.cfg.avoidRepeat=true;
  lg.matches=[0,1,2,3].map(i=>({id:'h'+i,sessionId:'hs'+i,lineups:i%2?[[f1,a2],[f2,a1]]:[[f1,a1],[f2,a2]]}));
  let dupla=0;for(let k=0;k<30;k++){const t=buildTeams(lg,q.map(x=>x.id),2);if(t.some(x=>x.ids.includes(f1)&&x.ids.includes(f2)))dupla++}
  ok(dupla===30,'dupla repetida desempata antes da posição ('+dupla+'/30)');
  lg.cfg.avoidRepeat=false;
  let pos=0;for(let k=0;k<30;k++){const t=buildTeams(lg,q.map(x=>x.id),2);if(!t.some(x=>x.ids.includes(f1)&&x.ids.includes(f2)))pos++}
  ok(pos===30,'sem evitar repetição, a posição decide ('+pos+'/30)');
  lg.matches=[];q.forEach(x=>delete x.est);
  /* movimentação: os "mais parados" se espalham — nunca um time com 3 dos 4 */
  q.forEach(x=>{delete x.est;x.L.elo=1500});
  [0,1,2,3].forEach(i=>q[i].mov=[{by:q[i].id,v:'P',ts:1}]);
  ok(estiloDe(lg,q[0],'mov').v==='P'&&estiloDe(lg,q[0],'est').v===null,'movimentação é um critério à parte da posição');
  let esp=0;for(let k=0;k<40;k++){const t=buildTeams(lg,q.map(x=>x.id),2);
    if(t.every(x=>x.ids.filter(id=>estiloDe(lg,P(lg,id),'mov').v==='P').length===2))esp++}
  ok(esp===40,'quatro "mais parados" em dois times: dois em cada ('+esp+'/40)');
  q.forEach(x=>delete x.mov);
  /* sem ninguém com estilo: montagem igual à de sempre (a regra nem entra) */
  q.forEach(x=>delete x.est);const t0=buildTeams(lg,q.map(x=>x.id),2);ok(t0.length===2&&t0[0].ids.length===5,'sem votos a montagem segue normal');
  S.ligas=[liga];S.active=liga.id;
}

console.log(fails?'\n*** '+fails+' FALHA(S) ***':'\nTODOS OS TESTES PASSARAM');
process.exit(fails?1:0);
"""

io.open(os.path.join(OUT, 'core.js'), 'w', encoding='utf-8').write(core + harness)

if subprocess.run(['node', '--check', os.path.join(OUT, 'full.js')]).returncode != 0:
    print('ERRO DE SINTAXE em index.html')
    sys.exit(1)
print('sintaxe do index.html: ok')
sys.exit(subprocess.run(['node', os.path.join(OUT, 'core.js')]).returncode)
