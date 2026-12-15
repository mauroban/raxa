# -*- coding: utf-8 -*-
"""
Teste da camada de backend do Raxa: contas, RLS, trava otimista e tempo real.

Roda o index.html inteiro em um DOM falso, com um Supabase falso em memoria que
imita o schema de supabase/schema.sql (create_league, join_league, league_delta/save_parts
com compare-and-swap, RLS por associacao). Assim da para exercitar login,
criacao de liga, sincronizacao, conflito entre dois aparelhos e realtime sem
depender da rede.

Uso:  python scripts/sync.py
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
    this.value='';this.classList={add(){},remove(){},toggle(){},contains(){return false}};}
  set innerHTML(v){this._html=String(v)}
  get innerHTML(){return this._html}
  querySelector(){return null} querySelectorAll(){return []} closest(){return null}
  focus(){} click(){} appendChild(){} addEventListener(){} insertAdjacentHTML(){}
}
const els={};
['#app','#bar','#sheet','#scrim','#toast'].forEach(s=>els[s]=new El(s));
global.document={
  querySelector:s=>els[s]||null,
  querySelectorAll:()=>[],
  addEventListener:()=>{},
  createElement:()=>new El('tmp'),
  body:new El('body'),
  activeElement:{tagName:'BODY'},
  visibilityState:'visible',
};
global.window={addEventListener(){}};
global.navigator={onLine:true};
const store={};
global.localStorage={getItem:k=>(k in store?store[k]:null),setItem:(k,v)=>store[k]=String(v),
                     removeItem:k=>{delete store[k]}};
global.confirm=()=>true;
global.prompt=()=>'Mauro';
global.alert=()=>{};

/* -------- Supabase falso: um Postgres de mentira, com RLS de mentira -------- */
const DB={users:[],profiles:[],leagues:[],members:[],requests:[],players:[],matches:[],sessions:[],rsvps:[],live:{},log:[]};
function delta(lid,since){
  const l=DB.leagues.find(x=>x.id===lid);
  const rows=t=>DB[t].filter(r=>r.league_id===lid&&r.v>since&&(since>0||!r.deleted)).map(r=>({id:r.id,data:jclone(r.data),deleted:r.deleted}));
  const lv=DB.live[lid];
  return {id:lid,version:l.version,name:l.name,code:l.code,cfg:jclone(l.cfg),owner:l.owner_id===UID(),players:rows('players'),matches:rows('matches'),
    sessions:rows('sessions'),rsvps:rows('rsvps'),live:lv&&lv.v>since?{data:jclone(lv.data)}:null,log:DB.log.filter(r=>r.league_id===lid&&r.v>since).map(r=>jclone(r.data))};
}
function applyParts(lid,parts,nv){
  ['players','matches','sessions','rsvps'].forEach(t=>(parts[t]||[]).forEach(r=>{
    const i=DB[t].findIndex(x=>x.league_id===lid&&x.id===r.id);
    if(r.deleted){if(i>=0){DB[t][i].deleted=true;DB[t][i].v=nv}return}
    const row={league_id:lid,id:r.id,data:jclone(r.data),v:nv,deleted:false};
    /* rsvp sem `at` ganha a hora do servidor (a vez na fila, D-165) */
    if(t==='rsvps'&&row.data.at===undefined)row.data.at=SRV_NOW();
    /* jogador sem est/mov (app antigo): o banco preserva os votos que tinha (D-237) */
    if(t==='players'&&i>=0)['est','mov'].forEach(k=>{if(!(k in row.data)&&(k in DB[t][i].data))row.data[k]=jclone(DB[t][i].data[k])});
    if(i>=0)DB[t][i]=row;else DB[t].push(row)}));
  if(parts.live)DB.live[lid]={data:parts.live.clear?null:jclone(parts.live.data),v:nv};
  (parts.log||[]).forEach(e=>DB.log.push({league_id:lid,data:jclone(e),v:nv}));
  const l=DB.leagues.find(x=>x.id===lid);
  if(parts.name)l.name=parts.name;if(parts.cfg)l.cfg=jclone(parts.cfg);
}
let UID=()=>null;                           // quem esta logado (o fakeClient preenche)
let SRV_CLOCK=0;const SRV_NOW=()=>1e12+(++SRV_CLOCK)*1000;   // relogio do servidor de mentira: so anda para frente
let RT=[];                                  // assinantes de realtime
const REDE={caida:false,pendura:0};         // simula sinal caido / pedido pendurado
const uuid=(n=>()=>'uuid-'+(++n))(0);
const jclone=o=>JSON.parse(JSON.stringify(o));
let CODEN=0;

function emit(ev,row){ RT.forEach(fn=>fn({eventType:ev,new:row?{id:row.id}:null,old:row?{id:row.id}:null})) }
function emitM(ev,row){ RT.forEach(fn=>fn({eventType:ev,new:ev==='INSERT'?row:null,old:ev==='DELETE'?row:null})) }

function fakeClient(){
  let session=null;
  const uidNow=()=>session&&session.user.id;UID=uidNow;
  const isMember=lid=>!!(uidNow()&&DB.members.some(m=>m.league_id===lid&&m.user_id===uidNow()));

  const rpcs={
    create_league({p_name,p_data}){
      if(!uidNow())return{data:null,error:{message:'nao autenticado'}};
      const d=p_data||{};
      const row={id:uuid(),name:(p_name||'').trim()||'Meu racha',code:'COD'+(++CODEN),owner_id:uidNow(),cfg:jclone(d.cfg||{}),version:2};
      DB.leagues.push(row);
      applyParts(row.id,{players:(d.players||[]).map(p=>({id:p.id,data:p})),matches:(d.matches||[]).map(m=>({id:m.id,data:m})),
        sessions:(d.sessions||[]).map(x=>({id:x.id,data:x})),live:{data:d.live||null},log:d.log||[]},2);
      DB.members.push({league_id:row.id,user_id:uidNow()});
      emit('INSERT',row);
      return{data:jclone(row),error:null};
    },
    join_league({p_code}){
      if(!uidNow())return{data:null,error:{message:'nao autenticado'}};
      const row=DB.leagues.find(l=>l.code===String(p_code).trim().toUpperCase());
      if(!row)return{data:null,error:{message:'codigo nao encontrado'}};
      if(DB.members.some(m=>m.league_id===row.id&&m.user_id===uidNow()))
        return{data:{status:'member',league:jclone(row)},error:null};
      if(!DB.requests.some(r=>r.league_id===row.id&&r.user_id===uidNow()))
        DB.requests.push({league_id:row.id,user_id:uidNow(),requested_at:new Date().toISOString()});
      return{data:{status:'pending',id:row.id,name:row.name},error:null};
    },
    rotate_code({p_id}){
      const l=DB.leagues.find(x=>x.id===p_id);
      if(!l||l.owner_id!==uidNow())return{data:null,error:{message:'so o admin troca o codigo'}};
      l.code='COD'+(++CODEN);emit('UPDATE',l);return{data:l.code,error:null};
    },
    my_requests(){
      return{data:DB.requests.filter(r=>r.user_id===uidNow()).map(r=>({league_id:r.league_id,name:DB.leagues.find(l=>l.id===r.league_id).name,requested_at:r.requested_at})),error:null};
    },
    cancel_request({p_id}){DB.requests=DB.requests.filter(r=>!(r.league_id===p_id&&r.user_id===uidNow()));return{data:null,error:null}},
    league_accounts({p_id}){
      const l=DB.leagues.find(x=>x.id===p_id);if(!l||l.owner_id!==uidNow())return{data:[],error:null};
      const un=u=>(DB.profiles.find(p=>p.id===u)||{}).username||'?';
      return{data:DB.requests.filter(r=>r.league_id===p_id).map(r=>({user_id:r.user_id,username:un(r.user_id),joined_at:r.requested_at,is_owner:false,pending:true}))
        .concat(DB.members.filter(m=>m.league_id===p_id).map(m=>({user_id:m.user_id,username:un(m.user_id),joined_at:new Date().toISOString(),is_owner:m.user_id===l.owner_id,pending:false}))),error:null};
    },
    approve_request({p_id,p_user}){
      const l=DB.leagues.find(x=>x.id===p_id);if(!l||l.owner_id!==uidNow())return{data:null,error:{message:'so o admin aprova entrada'}};
      if(!DB.requests.some(r=>r.league_id===p_id&&r.user_id===p_user))return{data:null,error:{message:'pedido nao encontrado'}};
      DB.requests=DB.requests.filter(r=>!(r.league_id===p_id&&r.user_id===p_user));
      const row={league_id:p_id,user_id:p_user};DB.members.push(row);emitM('INSERT',row);
      return{data:null,error:null};
    },
    reject_request({p_id,p_user}){DB.requests=DB.requests.filter(r=>!(r.league_id===p_id&&r.user_id===p_user));return{data:null,error:null}},
    remove_member({p_id,p_user}){
      const row={league_id:p_id,user_id:p_user};
      DB.members=DB.members.filter(m=>!(m.league_id===p_id&&m.user_id===p_user));emitM('DELETE',row);
      return{data:null,error:null};
    },
    league_delta({p_id,p_since}){
      if(!uidNow())return{data:null,error:{message:'nao autenticado'}};
      if(!isMember(p_id))return{data:null,error:{message:'nao e membro desta liga'}};
      return{data:delta(p_id,p_since||0),error:null};
    },
    save_parts({p_id,p_version,p_parts}){
      if(!uidNow())return{data:null,error:{message:'nao autenticado'}};
      if(!isMember(p_id))return{data:null,error:{message:'nao e membro desta liga'}};
      const row=DB.leagues.find(l=>l.id===p_id);
      if(!row)return{data:null,error:{message:'liga nao existe'}};
      if(row.version!==p_version)
        return{data:{ok:false,version:row.version,delta:delta(p_id,p_version)},error:null};
      row.version++;
      applyParts(p_id,p_parts||{},row.version);
      emit('UPDATE',row);
      const rsvps=DB.rsvps.filter(r=>r.league_id===p_id&&r.v===row.version).map(r=>({id:r.id,data:jclone(r.data),deleted:r.deleted}));
      return{data:{ok:true,version:row.version,name:row.name,code:row.code,rsvps},error:null};
    },
    league_size({p_id}){return{data:{players:DB.players.filter(p=>p.league_id===p_id&&!p.deleted).length,matches:DB.matches.filter(m=>m.league_id===p_id&&!m.deleted).length,sessions:0,log:DB.log.filter(x=>x.league_id===p_id).length,bytes:1234},error:null}},
    leave_league({p_id}){
      DB.members=DB.members.filter(m=>!(m.league_id===p_id&&m.user_id===uidNow()));
      return{data:null,error:null};
    }
  };

  class Q{
    constructor(t){this.t=t;this.op='select';this.f={}}
    abortSignal(){return this}
    select(){this.op='select';return this}
    delete(){this.op='delete';return this}
    eq(k,v){this.f[k]=v;return this}
    order(){return this}
    maybeSingle(){this.single=true;return this.run()}
    then(res,rej){return this.run().then(res,rej)}
    async run(){
      if(REDE.caida)return{data:null,error:{message:'TypeError: Failed to fetch',code:''}};
      let rows=DB[this.t==='leagues'?'leagues':this.t==='profiles'?'profiles':'members'];
      rows=rows.filter(r=>Object.keys(this.f).every(k=>r[k]===this.f[k]));
      if(this.t==='leagues')rows=rows.filter(r=>isMember(r.id));            // RLS
      if(this.op==='delete'){
        const alvo=rows.filter(r=>r.owner_id===uidNow()&&!DB.members.some(m=>m.league_id===r.id&&m.user_id!==uidNow()));   // so o dono, e so sem outros membros
        alvo.forEach(r=>{DB.leagues=DB.leagues.filter(x=>x.id!==r.id);emit('DELETE',r)});
        return{data:null,error:null};
      }
      const out=jclone(rows);
      return{data:this.single?(out[0]||null):out,error:null};
    }
  }

  return{
    auth:{
      async getSession(){return{data:{session},error:null}},
      async signUp({email,password,options}){
        if(DB.users.some(u=>u.email===email))return{data:{session:null},error:{message:'User already registered'}};
        if(String(password).length<6)return{data:{session:null},error:{message:'Password should be at least 6 characters.'}};
        const u={id:uuid(),email,password};
        DB.users.push(u);
        DB.profiles.push({id:u.id,username:(options&&options.data&&options.data.username)||email.split('@')[0]});
        session={user:{id:u.id,email:u.email}};
        return{data:{session},error:null};
      },
      async signInWithPassword({email,password}){
        const u=DB.users.find(x=>x.email===email&&x.password===password);
        if(!u)return{data:{session:null},error:{message:'Invalid login credentials'}};
        session={user:{id:u.id,email:u.email}};
        return{data:{session},error:null};
      },
      async signOut(){session=null;return{error:null}}
    },
    from:t=>new Q(t),
    async rpc(name,args){
      if(REDE.caida)return{data:null,error:{message:'TypeError: Failed to fetch',code:''}};
      if(REDE.pendura)await new Promise(r=>setTimeout(r,REDE.pendura));   // pedido que nao responde
      const f=rpcs[name];
      if(!f)return{data:null,error:{message:'rpc '+name+' nao existe'}};
      return f(args||{});
    },
    channel(){const self={on(_e,_f,cb){RT.push(cb);return self},subscribe(){return self}};return self},
    removeChannel(){RT=[]}
  };
}
global.window.supabase={createClient:()=>fakeClient()};
global.window.RAXA_CFG={url:'http://fake.supabase.co',anonKey:'anon'};
"""

teste = r"""
/* -------- teste -------- */
let fails=0;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function ok(label,cond,extra){
  if(cond)console.log('  ok: '+label);
  else{fails++;console.log('  FALHOU: '+label+(extra?' -> '+extra:''))}
}
async function step(label,fn){
  try{await fn()}
  catch(e){fails++;console.log('  QUEBROU em "'+label+'": '+e.message+'\n    '+String(e.stack).split('\n')[1])}
}
const srv=id=>DB.leagues.find(l=>l.id===id);
document.body.appendChild=el=>{if(el.id)els['#'+el.id]=el};   // o aviso "salvando / sem conexão" fica achavel
const val=(el,v)=>{els[el]=Object.assign(els[el]||new El(el),{value:v});return els[el]};

(async()=>{

console.log('\n[sync] conta');
await step('boot sem sessao cai na tela de entrar',async()=>{
  await boot();
  ok('tela de login desenhada',/Criar conta/.test(els['#app'].innerHTML));
  ok('nada de liga carregada',S.ligas.length===0);
});

await step('senha curta e recusada',async()=>{
  authMode='criar';val('#au','mauro');val('#ap','123');
  await A.doSignup();
  ok('recusou senha de 3 caracteres',DB.users.length===0&&/6 caracteres/.test(els['#app'].innerHTML));
});

await step('criar conta entra direto',async()=>{
  authMode='criar';val('#au','mauro');val('#ap','segredo1');
  await A.doSignup();
  ok('usuario criado',DB.users.length===1);
  ok('perfil criado com o username',DB.profiles[0].username==='mauro');
  ok('sem e-mail de verdade',/@raxa\.app$/.test(DB.users[0].email));
  ok('ME preenchido',ME&&ME.username==='mauro');
  ok('S.me.name e a conta',S.me.name==='mauro');
});

console.log('\n[sync] liga vai para o banco');
let ligaId=null;
await step('criar liga de exemplo',async()=>{
  await A.demo();
  await sleep(50);
  ligaId=S.active;
  ok('liga existe no servidor',!!srv(ligaId));
  ok('id do servidor virou o id local',/^uuid-/.test(ligaId));
  const nP=DB.players.filter(p=>p.league_id===ligaId&&!p.deleted).length;
  ok('19 jogadores gravados, um por linha',nP===19,nP+' jogadores');
  ok('a linha do jogador guarda so fatos (sem elo/rank/forma)',(()=>{const d=DB.players.find(p=>p.league_id===ligaId).data;return d.L&&d.L.elo===undefined&&d.L.rank===undefined&&d.goals===undefined})());
  ok('dono e quem criou',srv(ligaId).owner_id===ME.id);
  ok('virou membro',DB.members.length===1);
  ok('ganhou codigo de convite',!!srv(ligaId).code);
});

await step('mexer no racha sobe para o servidor',async()=>{
  const v0=srv(ligaId).version;
  A.startRacha();
  L().players.slice(0,10).forEach(p=>A.pres({dataset:{id:p.id}}));
  render();
  await sleep(700);                                   // deixa o debounce rodar
  ok('versao subiu',srv(ligaId).version>v0,'v'+v0+' -> v'+srv(ligaId).version);
  ok('presenca chegou no banco, na linha do live',DB.live[ligaId].data.presentIds.length===10,
     JSON.stringify((DB.live[ligaId].data||{}).presentIds||[]).slice(0,40));
});

await step('save() sem mudanca nao gasta gravacao',async()=>{
  const v0=srv(ligaId).version;
  A.tab({dataset:{v:'ranking'}});                     // so troca de aba
  await sleep(700);
  ok('trocar de aba nao gravou',srv(ligaId).version===v0,'versao foi para '+srv(ligaId).version);
});

console.log('\n[sync] segundo aparelho');
const codigo=srv(ligaId).code;
await step('outra conta entra pelo codigo',async()=>{
  await A.logout();
  ok('deslogou',ME===null&&S.ligas.length===0);
  authMode='criar';val('#au','luis');val('#ap','segredo2');
  await A.doSignup();
  ok('luis entrou',ME.username==='luis');
  ok('luis nao ve a liga dos outros',S.ligas.length===0,S.ligas.length+' ligas');
  val('#jc',codigo);
  await A.doJoin();
  ok('o codigo gera um PEDIDO, nao entrada',S.active===null&&S.ligas.length===0&&PEND.length===1,'ligas='+S.ligas.length+' pend='+PEND.length);
  ok('no servidor, luis nao e membro',!DB.members.some(m=>m.league_id===ligaId&&m.user_id===ME.id));
});

await step('o admin ve o pedido e aprova',async()=>{
  const luisId=ME.id;
  await A.logout();
  val('#au','mauro');val('#ap','segredo1');authMode='entrar';
  await A.doLogin();
  A.openLiga({dataset:{id:ligaId}});
  A.tab({dataset:{v:'ranking'}});
  await loadAccounts(ligaId);
  ok('o card Pendencias mostra o pedido',/pediu para entrar/.test(els['#app'].innerHTML));
  /* a folha do pedido: escolhe o perfil e o cargo, e aprova num toque so (D-217) */
  const livre=L().players.find(p=>!p.owner&&!p.arq);
  A.accSheet({dataset:{u:luisId}});
  ok('folha do pedido abre com Lancador marcado e "Ele escolhe"',/Ele escolhe/.test(els['#sheet'].innerHTML)&&AP&&AP.role==='lancador'&&AP.pid===null);
  A.accSheet({dataset:{u:luisId,pid:livre.id}});A.accSheet({dataset:{u:luisId,r:'moderador'}});
  ok('o botao diz quem vai ser',els['#sheet'].innerHTML.includes('Aprovar · '+livre.name));
  await A.accApprove({dataset:{u:luisId}});
  ok('aprovado ja vinculado ao perfil escolhido',P(L(),livre.id).owner==='luis');
  ok('e com o cargo escolhido',P(L(),livre.id).role==='moderador',P(L(),livre.id).role);
  ok('luis virou membro no servidor',DB.members.some(m=>m.league_id===ligaId&&m.user_id===luisId));
  ok('o pedido sumiu',!DB.requests.length);
  await A.logout();
  val('#au','luis');val('#ap','segredo2');
  await A.doLogin();
  ok('luis agora ve a liga',S.ligas.length===1&&PEND.length===0,'ligas='+S.ligas.length+' pend='+PEND.length);
  A.openLiga({dataset:{id:ligaId}});
  ok('recebeu os 19 jogadores',L().players.length===19,L().players.length+'');
  ok('recebeu a presenca do racha',L().live&&L().live.presentIds.length===10);
});

await step('o que o luis grava, o mauro le',async()=>{
  const alguem=L().players[10].id;
  A.pres({dataset:{id:alguem}});
  await sleep(700);
  ok('11 presentes no servidor',DB.live[ligaId].data.presentIds.length===11);
  await A.logout();
  val('#au','mauro');val('#ap','segredo1');authMode='entrar';
  await A.doLogin();
  ok('mauro voltou',ME.username==='mauro');
  ok('mauro ve a liga',S.ligas.length===1);
  ok('depois de trocar de conta, cai na lista de ligas',S.active===null);
  A.openLiga({dataset:{id:ligaId}});
  ok('mauro ve os 11 presentes',L().live.presentIds.length===11,
     (L().live?L().live.presentIds.length:'sem live')+'');
});

console.log('\n[sync] conflito entre dois aparelhos');
await step('gravacao velha nao atropela a nova',async()=>{
  /* alguem gravou no servidor enquanto este aparelho estava mexendo */
  const row=srv(ligaId);
  row.cfg=JSON.parse(JSON.stringify(row.cfg));
  row.cfg.stintMin=9;                                 // mudanca de outro aparelho
  row.name='Racha renomeado';
  row.version++;
  const vServ=row.version;
  const alvoAntes=L().cfg.targetGoals;
  L().cfg.targetGoals=alvoAntes+3;                    // mudanca local, em cima do estado ja velho
  save();
  await sleep(700);
  ok('o servidor nao foi atropelado',srv(ligaId).cfg.stintMin===9,
     'stintMin='+srv(ligaId).cfg.stintMin);
  ok('a tela se realinhou com o servidor',L().cfg.stintMin===9,'stintMin='+L().cfg.stintMin);
  ok('e pegou o nome novo',L().name==='Racha renomeado',L().name);
  ok('a alteracao local em cima do estado velho foi descartada',L().cfg.targetGoals===alvoAntes,
     'targetGoals='+L().cfg.targetGoals);
  ok('a versao local acompanhou',VER[ligaId]===srv(ligaId).version,'local v'+VER[ligaId]+' servidor v'+srv(ligaId).version);
});

await step('apelido editado aqui sobrevive a opiniao gravada la no mesmo jogador (D-176)',async()=>{
  /* a linha do jogador chegava inteira do servidor por cima da edicao pendente: o apelido "se perdia" */
  const xid=L().players[3].id;
  A.pSheet({dataset:{id:xid}});PD.name='Zé Apelido';PD.bio='o do gol de placa';A.pdSave();
  const row=srv(ligaId),pr=DB.players.find(p=>p.league_id===ligaId&&p.id===xid);
  const d=JSON.parse(JSON.stringify(pr.data));d.L.op.push({by:'outro',e:1600,ts:1});   // outro aparelho deu opiniao, com o nome velho
  row.version++;pr.data=d;pr.v=row.version;emit('UPDATE',row);
  await sleep(1500);
  const srvP=DB.players.find(p=>p.id===xid).data,locP=P(L(),xid);
  ok('o servidor ficou com o apelido e a descricao daqui',srvP.name==='Zé Apelido'&&srvP.bio==='o do gol de placa',srvP.name+' / '+srvP.bio);
  ok('e com a opiniao de la',srvP.L.op.some(o=>o.by==='outro'),JSON.stringify(srvP.L.op));
  ok('a tela mostra o mesmo',locP.name==='Zé Apelido'&&locP.L.op.some(o=>o.by==='outro'));
  ok('nada ficou pendente',dirty.size===0&&VER[ligaId]===srv(ligaId).version);
});
await step('opiniao dada aqui sobrevive ao apelido mudado la (D-176)',async()=>{
  if(!euId(L())){L().players[0].owner=S.me.name;save();await sleep(700)}
  const xid=L().players[4].id,eu=euId(L());
  A.opSet({dataset:{pid:xid,r:'L',s:'3'}});                                          // opiniao local, ainda nao gravada
  const row=srv(ligaId),pr=DB.players.find(p=>p.league_id===ligaId&&p.id===xid);
  const d=JSON.parse(JSON.stringify(pr.data));d.name='Renomeado Lá';row.version++;pr.data=d;pr.v=row.version;emit('UPDATE',row);
  await sleep(1500);
  const srvP=DB.players.find(p=>p.id===xid).data,locP=P(L(),xid);
  ok('o servidor tem o nome de la e a opiniao daqui',srvP.name==='Renomeado Lá'&&srvP.L.op.some(o=>o.by===eu),srvP.name+' '+JSON.stringify(srvP.L.op));
  ok('a tela idem',locP.name==='Renomeado Lá'&&locP.L.op.some(o=>o.by===eu));
});

await step('voto de estilo daqui e de la no mesmo jogador: os dois ficam (D-230)',async()=>{
  const xid=L().players[5].id,eu=euId(L());
  A.estSet({dataset:{pid:xid,k:'est',v:'F',ctx:'stats'}});                            // voto local, ainda nao gravado
  const row=srv(ligaId),pr=DB.players.find(p=>p.league_id===ligaId&&p.id===xid);
  const d=JSON.parse(JSON.stringify(pr.data));d.est=(d.est||[]).concat([{by:'outro',v:'A',ts:1}]);row.version++;pr.data=d;pr.v=row.version;emit('UPDATE',row);
  await sleep(1500);
  const srvP=DB.players.find(p=>p.id===xid).data,locP=P(L(),xid);
  ok('o servidor tem os dois votos',(srvP.est||[]).some(o=>o.by===eu&&o.v==='F')&&(srvP.est||[]).some(o=>o.by==='outro'),JSON.stringify(srvP.est));
  ok('a tela idem',(locP.est||[]).length===2);
  A.estSet({dataset:{pid:xid,k:'est',v:'F',ctx:'stats'}});await sleep(1500);          // tirar o seu nao tira o do outro
  const s2=DB.players.find(p=>p.id===xid).data;
  ok('tirar o seu voto deixa o do outro',(s2.est||[]).length===1&&s2.est[0].by==='outro',JSON.stringify(s2.est));
});

await step('app antigo grava o jogador sem est/mov: o banco guarda os votos (D-237)',async()=>{
  const xid=L().players[6].id,eu=euId(L());
  A.estSet({dataset:{pid:xid,k:'mov',v:'C',ctx:'stats'}});await sleep(1500);
  ok('o voto subiu',(DB.players.find(p=>p.id===xid).data.mov||[]).some(o=>o.by===eu));
  /* o app de antes dos votos manda a linha sem os campos */
  const row=srv(ligaId),velho=JSON.parse(JSON.stringify(DB.players.find(p=>p.id===xid).data));delete velho.est;delete velho.mov;velho.name='Mudado no app velho';
  row.version++;applyParts(ligaId,{players:[{id:xid,data:velho}]},row.version);emit('UPDATE',row);await sleep(1500);
  const s1=DB.players.find(p=>p.id===xid).data;
  ok('o nome mudou e o voto ficou',s1.name==='Mudado no app velho'&&(s1.mov||[]).some(o=>o.by===eu),JSON.stringify(s1.mov));
  A.estSet({dataset:{pid:xid,k:'mov',v:'C',ctx:'stats'}});await sleep(1500);
  const s2=DB.players.find(p=>p.id===xid).data;
  ok('tirar o voto sobe [] e o banco tira',Array.isArray(s2.mov)&&!s2.mov.length,JSON.stringify(s2.mov));
});
await step('voto que sumiu do banco volta pelo log e sobe de novo (D-237)',async()=>{
  const xid=L().players[7].id,eu=euId(L());
  A.estSet({dataset:{pid:xid,k:'est',v:'A',ctx:'stats'}});await sleep(1500);
  /* o estrago de antes da correcao: a linha no banco perdeu o voto (o log nao) */
  const row=srv(ligaId),pr=DB.players.find(p=>p.league_id===ligaId&&p.id===xid);
  const d=JSON.parse(JSON.stringify(pr.data));delete d.est;row.version++;pr.data=d;pr.v=row.version;emit('UPDATE',row);
  await sleep(2500);
  ok('a tela tem o voto',(P(L(),xid).est||[]).some(o=>o.by===eu&&o.v==='A'),JSON.stringify(P(L(),xid).est));
  ok('o banco tem o voto de novo',(DB.players.find(p=>p.id===xid).data.est||[]).some(o=>o.by===eu&&o.v==='A'),JSON.stringify(DB.players.find(p=>p.id===xid).data.est));
});

console.log('\n[sync] tempo real');
await step('mudanca de fora chega sem recarregar',async()=>{
  const row=srv(ligaId);
  row.cfg=JSON.parse(JSON.stringify(row.cfg));
  row.cfg.targetMin=99;
  row.version++;
  emit('UPDATE',row);
  await sleep(300);
  ok('a tela pegou a mudanca',L().cfg.targetMin===99,'targetMin='+L().cfg.targetMin);
});

await step('o eco da propria gravacao nao redesenha a toa',async()=>{
  L().cfg.targetMin=8;
  save();
  await sleep(700);
  ok('o valor local sobreviveu',L().cfg.targetMin===8,'targetMin='+L().cfg.targetMin);
  ok('e chegou no servidor',srv(ligaId).cfg.targetMin===8);
});

console.log('\n[sync] gravacao incremental');
await step('um gol so grava o live, nao a liga inteira',async()=>{
  const chamadas=[];const rpc0=sb.rpc.bind(sb);
  sb.rpc=(n,a)=>{chamadas.push([n,a]);return rpc0(n,a)};
  A.toTimes();await sleep(700);A.startJogo();await sleep(700);chamadas.length=0;
  A.startMatch();await sleep(700);
  const salvas=chamadas.filter(c=>c[0]==='save_parts');
  ok('gravou via save_parts',salvas.length>=1);
  const parts=salvas[0][1].p_parts;
  ok('so a parte live foi',!!parts.live&&!parts.players&&!parts.matches&&!parts.cfg,Object.keys(parts).join(','));
  sb.rpc=rpc0;
});
await step('a partida encerrada vira uma linha nova em matches',async()=>{
  const n0=DB.matches.filter(m=>m.league_id===ligaId).length;
  A.goal({dataset:{s:'0'}});A.finish({dataset:{}});await sleep(700);
  const rows=DB.matches.filter(m=>m.league_id===ligaId);
  ok('uma partida a mais no banco',rows.length===n0+1,rows.length+'');
  const d=rows[rows.length-1].data;
  ok('a linha da partida guarda os fatos (eventos, gols com hora)',Array.isArray(d.events)&&Array.isArray(d.goals)&&d.goals[0].t>0);
  ok('e nao guarda o derivado (deltas/moves)',d.deltas===undefined&&d.moves===undefined);
  ok('o jogador que subiu de nivel continua so com fatos na linha dele',DB.players.filter(p=>p.league_id===ligaId).every(p=>p.data.L.elo===undefined));
});
await step('o outro aparelho recebe so o delta',async()=>{
  const d=delta(ligaId,VER[ligaId]-1);
  ok('delta desde a versao anterior tem 1 partida e o live',d.matches.length===1&&!!d.live,'matches='+d.matches.length);
  ok('e nao manda os 19 jogadores de novo',d.players.length===0,'players='+d.players.length);
});

console.log('\n[sync] dois celulares na mesma partida');
await step('o gol dos dois aparelhos se somam em vez de um apagar o outro',async()=>{
  A.startMatch();await sleep(700);
  const c=L().live.cur;
  ok('a partida subiu para o servidor',!!(DB.live[ligaId].data.cur&&DB.live[ligaId].data.cur.startedAt===c.startedAt));
  /* o outro celular marca um gol do lado 1 e grava primeiro */
  const row=srv(ligaId);
  const lv=jclone(DB.live[ligaId].data);
  const tOutro=Date.now()-200;
  lv.cur.events.push({t:tOutro,type:'goal',side:1,pid:null});lv.cur.score=[0,1];
  row.version++;DB.live[ligaId]={data:lv,v:row.version};
  /* este celular, com a tela velha, marca um gol do lado 0 */
  A.goal({dataset:{s:'0'}});
  await sleep(700);
  const cur=L().live.cur;
  ok('a tela ficou com os dois gols',cur&&cur.score[0]===1&&cur.score[1]===1,cur?cur.score.join('-'):'sem partida');
  ok('os dois eventos estao na partida',cur&&cur.events.filter(e=>e.type==='goal').length===2);
  await sleep(700);
  const serv=DB.live[ligaId].data.cur;
  ok('e o servidor recebeu a soma',serv&&serv.score[0]===1&&serv.score[1]===1,serv?serv.score.join('-'):'sem partida');
  A.endMatch();await sleep(700);
});
await step('partida encerrada no outro aparelho manda: o gol atrasado daqui nao a reabre',async()=>{
  A.startMatch();await sleep(700);
  const row=srv(ligaId);
  const lv=jclone(DB.live[ligaId].data);lv.cur=null;lv.matchIds=lv.matchIds.slice();
  row.version++;DB.live[ligaId]={data:lv,v:row.version};
  A.goal({dataset:{s:'0'}});
  await sleep(700);
  ok('a tela seguiu o outro aparelho (sem partida)',!L().live.cur);
  ok('o servidor continua sem partida',!DB.live[ligaId].data.cur);
});

console.log('\n[sync] confirmacao de presenca: o servidor carimba a vez na fila (D-165)');
await step('vou: a linha sobe sem `at`, volta carimbada, e a de outro aparelho entra na ordem do servidor',async()=>{
  const l=L();l.cfg.chamada=Object.assign(chamadaDef(l.cfg.format),{on:true,dias:[{dow:new Date().getDay(),hora:'23:59'}],linha:1,gol:1,abre:4});
  l.players[0].owner=S.me.name;l.players[0].role='admin';S.ui.tab='racha';
  const ch=proximaChamada(l);
  ok('a chamada de hoje esta aberta',!!ch&&ch.aberta&&ch.hoje);
  A.vou({dataset:{p:'L'}});
  ok('local: sem carimbo antes de gravar',l.rsvps.length===1&&l.rsvps[0].at===undefined);
  await sleep(900);
  const row=DB.rsvps.find(r=>r.league_id===ligaId);
  ok('servidor: a linha existe e tem `at` do servidor',!!row&&typeof row.data.at==='number');
  ok('o aparelho recebeu o carimbo de volta',l.rsvps[0].at===row.data.at);
  ok('sem nada pendente depois',dirty.size===0);
  /* outro aparelho confirmou ANTES (carimbo menor): mesmo chegando depois aqui, e ele quem fica dentro */
  const outro=l.players[1],srvRow=srv(ligaId);srvRow.version++;
  DB.rsvps.push({league_id:ligaId,id:rsvpId(ch.dia,outro.id,1),data:{id:rsvpId(ch.dia,outro.id,1),dia:ch.dia,pid:outro.id,papel:'L',by:'luis',t:1,at:row.data.at-5000},v:srvRow.version,deleted:false});
  emit('UPDATE',srvRow);await sleep(900);
  const X=listaChamada(l,ch.dia);
  ok('a confirmacao do outro chegou pelo realtime',l.rsvps.length===2);
  ok('1 vaga: o outro (carimbo menor) esta dentro, eu na espera',X.L.dentro[0]&&X.L.dentro[0].pid===outro.id&&X.L.espera[0]&&X.L.espera[0].pid===l.players[0].id);
  ok('o card diz que sou o 1o da espera',/1º da espera/.test(chamadaCard(l)));   // (a aba Racha esta com o racha ao vivo de antes)
  A.naoVou();await sleep(900);
  const saiu=DB.rsvps.filter(r=>r.league_id===ligaId&&r.data.pid===l.players[0].id&&r.data.papel===null);
  ok('desistir e uma linha nova no servidor, carimbada — nada apagado',saiu.length===1&&typeof saiu[0].data.at==='number'&&!saiu[0].deleted&&DB.rsvps.filter(r=>r.league_id===ligaId).every(r=>!r.deleted));
  l.cfg.chamada.on=false;l.players[0].owner=null;await sleep(900);   // devolve o estado dos passos seguintes (ninguem vinculado)
});

console.log('\n[sync] recarregar a pagina');
await step('boot com sessao viva restaura tudo',async()=>{
  const antes=JSON.stringify(L().players.map(p=>p.name));
  S=defState();ME=null;
  await boot();
  ok('voltou logado, sem pedir senha',!!ME&&ME.username==='mauro');
  ok('a liga voltou',S.ligas.length===1);
  ok('os jogadores voltaram iguais',JSON.stringify(L().players.map(p=>p.name))===antes);
  ok('a ultima liga aberta foi lembrada',S.active===ligaId);
});

console.log('\n[sync] na quadra: sinal caindo');
await step('sem rede, o gol fica no aparelho e sobe quando o sinal volta',async()=>{
  A.openLiga({dataset:{id:ligaId}});
  A.startMatch();await sleep(700);
  const v0=srv(ligaId).version;
  REDE.caida=true;
  A.goal({dataset:{s:'0'}});
  await sleep(700);
  ok('o servidor nao recebeu (sem rede)',srv(ligaId).version===v0);
  ok('a liga continua suja',dirty.has(ligaId));
  ok('o aviso diz que ficou guardado no aparelho',/guardado no aparelho/.test(document.querySelector('#sync').textContent));
  const copia=JSON.parse(localStorage.getItem('raxa_liga_'+ME.id));
  ok('a copia no aparelho tem o gol',copia&&copia.ligas[0].live.cur.score[0]===1,copia?JSON.stringify(copia.ligas[0].live.cur.score):'sem copia');
  ok('e sabe que a liga esta pendente',copia&&copia.dirty.includes(ligaId));
  REDE.caida=false;
  tentativas=0;clearTimeout(syncT);await flush();
  ok('com rede, o gol subiu',DB.live[ligaId].data.cur.score[0]===1);
  ok('a liga ficou limpa',!dirty.has(ligaId));
});

await step('pedido pendurado nao trava o sincronizador para sempre',async()=>{
  const RPC0=RPC_MS_TESTE;                       // prazo curto so no teste
  REDE.pendura=2000;
  A.goal({dataset:{s:'1'}});
  await sleep(600);                             // passa o debounce: o pedido esta em voo
  ok('gravacao em voo',syncing);
  await sleep(RPC0+300);
  ok('o prazo soltou o sincronizador',!syncing);
  ok('e marcou como sem rede',netErr);
  REDE.pendura=0;
  tentativas=0;clearTimeout(syncT);await flush();
  ok('depois grava normalmente',DB.live[ligaId].data.cur.score[1]===1,JSON.stringify(DB.live[ligaId].data.cur.score));
  await sleep(1500);                            // o pedido pendurado termina (chega velho e nao atropela)
  ok('a resposta atrasada nao atropelou nada',DB.live[ligaId].data.cur.score.join('-')==='1-1',JSON.stringify(DB.live[ligaId].data.cur.score));
});

await step('a aba morreu no meio do racha: reabrir sem sinal mostra a copia e continua lancando',async()=>{
  A.goal({dataset:{s:'0'}});                    // gol que ainda nao subiu quando a aba morre
  cacheAgora();
  const placar=L().live.cur.score.slice();
  const v0=srv(ligaId).version;
  S=defState();ME=null;dirty.clear();
  REDE.caida=true;
  await boot();
  ok('abriu sem rede, com a liga da copia',!!ME&&S.ligas.length===1,'ligas='+S.ligas.length);
  ok('a partida esta na tela com o placar de antes',L()&&L().live&&L().live.cur&&L().live.cur.score.join('-')===placar.join('-'),L()&&L().live&&L().live.cur?L().live.cur.score.join('-'):'sem partida');
  ok('o gol pendente continua pendente',dirty.has(ligaId));
  A.goal({dataset:{s:'1'}});                    // continua lancando sem rede
  await sleep(700);
  ok('o servidor ainda nao viu nada',srv(ligaId).version===v0);
  REDE.caida=false;
  recarregaEm=0;await recarrega();
  await sleep(200);
  ok('a rede voltou: a lista veio do servidor',carregado);
  ok('e os dois gols subiram',DB.live[ligaId].data.cur.score.join('-')===L().live.cur.score.join('-')&&DB.live[ligaId].data.cur.score[1]===2,JSON.stringify(DB.live[ligaId].data.cur.score));
  ok('a versao local acompanhou',VER[ligaId]===srv(ligaId).version);
});

await step('reabrir com rede traz so o delta desde a copia',async()=>{
  const chamadas=[];const rpc0=sb.rpc.bind(sb);
  sb.rpc=(n,a)=>{chamadas.push([n,a]);return rpc0(n,a)};
  S=defState();ME=null;
  await boot();
  const d=chamadas.find(c=>c[0]==='league_delta');
  ok('pediu o delta desde a versao conhecida, nao do zero',d&&d[1].p_since>0,d?'p_since='+d[1].p_since:'sem league_delta');
  ok('a liga esta inteira',L()&&L().players.length===19);
  sb.rpc=rpc0;
  A.endMatch();await sleep(700);
});

await step('partida comecada aqui sem rede nao some quando o outro celular so marcou presenca',async()=>{
  REDE.caida=true;
  A.startMatch();A.goal({dataset:{s:'0'}});
  await sleep(700);
  const meuApito=L().live.cur.startedAt;
  /* enquanto isso o outro celular, com rede, marcou um presente a mais */
  const row=srv(ligaId);
  const lv=jclone(DB.live[ligaId].data);
  const novo=L().players.find(p=>!lv.presentIds.includes(p.id));
  lv.presentIds.push(novo.id);
  row.version++;DB.live[ligaId]={data:lv,v:row.version};
  REDE.caida=false;
  tentativas=0;clearTimeout(syncT);await flush();
  ok('a partida daqui continuou na tela',!!(L().live.cur&&L().live.cur.startedAt===meuApito));
  ok('com o gol',L().live.cur.score[0]===1);
  ok('e com a presenca marcada la',L().live.presentIds.includes(novo.id));
  ok('o servidor ficou com a partida',!!(DB.live[ligaId].data.cur&&DB.live[ligaId].data.cur.startedAt===meuApito));
});

await step('gol atrasado numa partida que o outro celular ja encerrou: avisa o que se perdeu',async()=>{
  const toasts=[];const toast0=toast;toast=(m,o)=>{toasts.push(m);return toast0(m,o)};
  const row=srv(ligaId);
  const lv=jclone(DB.live[ligaId].data);lv.cur=null;
  row.version++;DB.live[ligaId]={data:lv,v:row.version};
  A.goal({dataset:{s:'0'}});
  await sleep(700);
  ok('a tela seguiu o outro aparelho',!L().live.cur);
  ok('o aviso diz que o gol nao entrou',toasts.some(m=>/gol lançado aqui não entrou/.test(m)),toasts.join(' | '));
  toast=toast0;
});

await step('os dois celulares marcam o mesmo gol: soma e avisa',async()=>{
  const toasts=[];const toast0=toast;toast=(m,o)=>{toasts.push(m);return toast0(m,o)};
  A.startMatch();await sleep(700);
  const row=srv(ligaId);
  const lv=jclone(DB.live[ligaId].data);
  lv.cur.events.push({t:Date.now()-1500,type:'goal',side:0,pid:null});lv.cur.score=[1,0];
  row.version++;DB.live[ligaId]={data:lv,v:row.version};
  A.goal({dataset:{s:'0'}});
  await sleep(700);
  ok('contou um gol so (o mesmo lance visto de dois lugares)',L().live.cur.score[0]===1,L().live.cur.score.join('-'));
  ok('e avisou que contou um so',toasts.some(m=>/contei um só/.test(m)),toasts.join(' | '));
  await sleep(700);
  ok('o servidor ficou com um gol',DB.live[ligaId].data.cur.score[0]===1,JSON.stringify(DB.live[ligaId].data.cur.score));
  toast=toast0;
  A.endMatch();await sleep(700);
});

await step('a mesma troca nos dois celulares e uma so',async()=>{
  A.startMatch();await sleep(700);
  const c=L().live.cur,out=c.lineups[0].find(id=>id!==c.gks[0]),fora=benchList(L(),L().live);
  ok('tem banco para testar',fora.length>0);if(!fora.length)return;
  const inn=fora[0].id;
  const row=srv(ligaId);const lv=jclone(DB.live[ligaId].data);
  lv.cur.events.push({t:Date.now()-2000,type:'sub',side:0,out,in:inn,gks:[...lv.cur.gks]});
  lv.cur.lineups[0][lv.cur.lineups[0].indexOf(out)]=inn;
  row.version++;DB.live[ligaId]={data:lv,v:row.version};
  A.doSub({dataset:{s:'0',out,id:inn}});
  await sleep(700);
  const cur=L().live.cur;
  ok('um evento de troca so',cur.events.filter(e=>e.type==='sub').length===1,cur.events.filter(e=>e.type==='sub').length+'');
  ok('quem entrou esta uma vez em quadra, quem saiu nao esta',cur.lineups[0].filter(x=>x===inn).length===1&&!cur.lineups[0].includes(out));
  ok('ninguem duplicado',new Set([...cur.lineups[0],...cur.lineups[1]]).size===cur.lineups[0].length+cur.lineups[1].length);
  A.endMatch();await sleep(700);
});

await step('sem sinal ha mais de 20 s: so leitura ate a conexao voltar',async()=>{
  A.startMatch();await sleep(700);
  const placar=L().live.cur.score.slice();
  REDE.caida=true;
  A.goal({dataset:{s:'0'}});await sleep(700);      // dentro do prazo: entra e fica guardado
  ok('dentro do prazo o gol entra',L().live.cur.score[0]===placar[0]+1);
  ok('mas ainda nao trava',!travado());
  ULTIMO_OK=Date.now()-PRAZO_SEM_SINAL-1000;        // passaram 20 s sem nenhum contato bom
  ok('a trava engatou',travado());
  const toasts=[];const toast0=toast;toast=(m,o)=>{toasts.push(m);return toast0(m,o)};
  goalTapAt=0;dispara({dataset:{a:'goal',s:'0'}});
  ok('o toque no placar nao entra',L().live.cur.score[0]===placar[0]+1,L().live.cur.score.join('-'));
  ok('e diz por que',toasts.some(m=>/só leitura/.test(m)),toasts.join(' | '));
  const nPres=L().live.presentIds.length;
  onDrop(L().live.presentIds[0],{dataset:{dropZone:'leave'}});
  ok('o arraste tambem nao passa',L().live.presentIds.length===nPres,L().live.presentIds.length+'');
  pulso();
  ok('o aviso embaixo diz so leitura',/só leitura/.test(document.querySelector('#sync').textContent),document.querySelector('#sync').textContent);
  cacheAgora();
  ok('a copia guarda o ultimo contato bom',JSON.parse(localStorage.getItem('raxa_liga_'+ME.id)).ok===ULTIMO_OK);
  toast=toast0;
  REDE.caida=false;tentativas=0;clearTimeout(syncT);await flush();
  ok('a rede voltou: destravou',!travado());
  ok('e o gol guardado subiu',DB.live[ligaId].data.cur.score[0]===placar[0]+1);
  goalTapAt=0;dispara({dataset:{a:'goal',s:'0'}});
  ok('o toque volta a valer',L().live.cur.score[0]===placar[0]+2,L().live.cur.score.join('-'));
  await sleep(700);
  A.endMatch();await sleep(700);
});

await step('a batida de rede confere a liga quando o realtime ficou mudo',async()=>{
  const row=srv(ligaId);
  row.cfg=JSON.parse(JSON.stringify(row.cfg));row.cfg.targetMin=77;row.version++;
  CONTATO[ligaId]=0;BATIDA_EM[ligaId]=0;          // faz tempo que o servidor nao fala
  pulso();
  await sleep(300);
  ok('a mudanca chegou sem aviso do realtime',L().cfg.targetMin===77,'targetMin='+L().cfg.targetMin);
});

console.log('\n[sync] sair da liga e apagar');
await step('trocar o codigo de convite: o antigo deixa de valer, o novo aparece nos ajustes (D-130)',async()=>{
  const id=S.active;if(!id)throw new Error('sem liga ativa');
  const antes=CODE[id];global.confirm=()=>true;
  await A.newCode();
  if(!CODE[id]||CODE[id]===antes)throw new Error('o codigo nao mudou: '+CODE[id]);
  const r=await sb.rpc('join_league',{p_code:antes});
  if(!r.error)throw new Error('o codigo antigo ainda entra');
  S.ui.tab='cfg';render();
  if(document.querySelector('#app').innerHTML.indexOf(CODE[id])<0)throw new Error('o codigo novo nao aparece nos ajustes');
});

await step('o dono nao apaga enquanto ha outro membro',async()=>{
  S.active=ligaId;
  ok('o app sabe que mauro e o dono',DONO[ligaId]===true);
  S.ui.tab='cfg';render();
  ok('o dono ve "Apagar liga"',/data-a="delLiga"/.test(els['#app'].innerHTML));
  prompt=()=>srv(ligaId).name;
  await A.delLiga();
  ok('a liga continua de pe',!!srv(ligaId));
  ok('e continua na tela',S.ligas.length===1);
  /* o banco tambem recusa, mesmo pulando o app */
  await sb.from('leagues').delete().eq('id',ligaId);
  ok('o DELETE direto no banco tambem nao apaga',!!srv(ligaId));
});

await step('o dono continua admin mesmo rebaixado ou desvinculado (D-206)',async()=>{
  S.active=ligaId;const l=L();
  ok('mauro e admin',souAdmin(l));
  const meu=l.players.find(p=>p.owner==='mauro');
  ok('mauro tem perfil vinculado',!!meu);
  meu.role='jogador';
  ok('rebaixado no cadastro, o dono segue admin',souAdmin(l));
  meu.owner=null;
  ok('desvinculado, o dono segue admin',souAdmin(l));
  meu.owner='mauro';meu.role='admin';
});

await step('o criador que se vincula por "Sou eu" vira admin no cadastro (D-207)',async()=>{
  S.active=ligaId;const l=L();
  const meu=l.players.find(p=>p.owner==='mauro');
  meu.owner=null;meu.role='jogador';
  A.euSouOk({dataset:{id:meu.id}});
  ok('vinculou',meu.owner==='mauro');
  ok('e o cadastro dele diz admin',meu.role==='admin');
  ok('o log registra o vinculo',l.log.some(e=>e.a==='link'&&e.pid===meu.id&&e.self));
  await flush();
  const srvP=DB.players.find(p=>p.league_id===ligaId&&p.id===meu.id);
  ok('o servidor recebeu o papel admin',srvP&&srvP.data.role==='admin');
});

await step('quem nao e dono so sai',async()=>{
  await A.logout();
  val('#au','luis');val('#ap','segredo2');authMode='entrar';
  await A.doLogin();
  S.active=ligaId;
  ok('luis nao e dono',DONO[ligaId]===false);
  S.ui.tab='cfg';render();
  ok('luis ve "Sair da liga", nao "Apagar"',/data-a="leaveLiga"/.test(els['#app'].innerHTML)&&!/data-a="delLiga"/.test(els['#app'].innerHTML));
  await A.leaveLiga();
  ok('a liga continua de pe',!!srv(ligaId));
  ok('mas o luis saiu',!DB.members.some(m=>m.user_id===ME.id&&m.league_id===ligaId));
  ok('e sumiu da tela dele',S.ligas.length===0);
});

await step('link de convite: ?c=CODIGO vira pedido de entrada depois de entrar (D-132)',async()=>{
  ok('a URL e lida com o codigo em maiusculas',leConvite('?c=abc123')==='ABC123'&&leConvite('#c=XyZ789')==='XYZ789'&&leConvite('?x=1')===null);
  const code=srv(ligaId).code;                     // luis esta logado e ja saiu da liga
  localStorage.setItem('raxa_convite',code);
  const r=await usaConvite();
  ok('o pedido de entrada foi sozinho',r==='pendente'&&DB.requests.some(q=>q.league_id===ligaId&&q.user_id===ME.id));
  ok('aparece em "aguardando aprovacao"',PEND.some(x=>x.league_id===ligaId));
  ok('o convite e consumido',!localStorage.getItem('raxa_convite'));
  localStorage.setItem('raxa_convite','NAOEXI');
  const r2=await usaConvite();
  ok('codigo que nao existe e descartado',r2==='invalido'&&!localStorage.getItem('raxa_convite'));
  await sb.rpc('cancel_request',{p_id:ligaId});PEND=[];
});

await step('o dono apaga de verdade — so com o nome certo',async()=>{
  await A.logout();
  val('#au','mauro');val('#ap','segredo1');authMode='entrar';
  await A.doLogin();
  S.active=ligaId;
  prompt=()=>'outro nome';
  await A.delLiga();
  ok('nome errado nao apaga',!!srv(ligaId)&&S.ligas.length===1);
  prompt=()=>srv(ligaId).name;
  await A.delLiga();
  ok('sumiu do banco',!srv(ligaId));
  ok('sumiu da tela',S.ligas.length===0);
});

console.log(fails?'\n*** '+fails+' FALHA(S) ***':'\nSYNC OK: backend, contas e sincronizacao');
process.exit(fails?1:0);
})();
"""

out = os.path.join(SP, 'sync.js')
js = js.replace('const RPC_MS=12000;', 'const RPC_MS=800;const RPC_MS_TESTE=800;')
io.open(out, 'w', encoding='utf-8').write(stub + js + teste)
sys.exit(subprocess.run(['node', out]).returncode)
