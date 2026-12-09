# -*- coding: utf-8 -*-
"""
Mede o cansaço nas partidas REAIS e diz quanto o motor deveria descontar (D-227).

Lê um ou mais exports de liga (Ajustes -> Exportar, o .json), refaz o histórico
com o motor do index.html e compara o resultado de cada partida com a chance que
o nível dava SEM cansaço (o Elo de largada gravado em m.pre). Mede:

  - minutos SEGUIDOS em quadra, média de quem começa na linha de cada lado — é o
    que o motor usa (seguidosNoRacha). Quem sai RECUPERA R minutos de fôlego por
    minuto fora (1 min fora depois de 2 gols rápidos não zera). O script testa
    vários R ("zera" incluído) e fica com o que melhor explica os resultados;
  - minutos TOTAIS no racha — ainda fora do motor;
  - os dois juntos, para separar um do outro quando houver dados;
  - o viés que o cansaço deixa em cada pessoa (quem fica mais em quadra).

Uso:  python scripts/cansaco.py liga1.json [liga2.json ...]

Para atualizar o motor, as linhas "→" do fim dizem os valores:
  CANS_REC     = o R que melhor explica os dados;
  CANS_ELO_MIN = só o que é CERTO: entre as formas de descanso que os dados não
                 distinguem da melhor (z até 0,5 abaixo dela), o MENOR limite
                 inferior do efeito (|efeito| − 2σ, nunca abaixo de 0). Assim a
                 forma escolhida, se estiver errada, não exagera a correção. Com
                 mais partidas a margem encolhe e ele sobe sozinho em direção ao
                 medido; se o efeito sumir, vai a zero (D-227).
Os minutos totais só entram quando o efeito deles, medido junto com os
seguidos, ficar significativo. Mudou algo? Rodar também
`python scripts/converge.py bom 60 80 <cansaço por partida> 0,0.5,1` e registrar
em docs/tecnico/estudos.md + nova D-NN.
"""
import io, os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'scripts', '.tmp')
os.path.isdir(OUT) or os.makedirs(OUT)
if len(sys.argv) < 2:
    print(__doc__); sys.exit(1)
html = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
js = html.split('<script>')[1].split('</script>')[0]
core = js.split('/* @@FIM-DO-MOTOR@@')[0].replace('const save=()=>{saveUI();markDirty(S.active)}', 'const save=()=>{}')
assert 'function seguidosNoRacha(' in core and 'CANS_ELO_MIN' in core and 'CANS_REC' in core, \
    'o cansaço do motor mudou de nome em index.html; ajuste cansaco.py'

med = r"""
const fs=require('fs');
const PT_ELO=1600/Math.log(10)/100;          // 1 ponto de % de vitória perto de 50% ≈ 6,95 Elo
const RECS=[1,2,3,5,-0.25,-0.5,-1,-2,-4,Infinity];   // >0 linear, <0 meia-vida, Infinity zera
const recTxt=r=>r===Infinity?'zera':r<0?'meia-vida '+(-r)+' min':r+' min/min';
const ligas=process.argv.slice(2).map(f=>{const l=JSON.parse(fs.readFileSync(f,'utf8'));S.ligas=[l];S.active=l.id;rebuildAll(l);return l});
/* uma linha por partida: resultado − chance sem cansaço, diferença de minutos seguidos (com R) e totais */
function medir(rec){
  const rows=[],quem={};
  ligas.forEach(liga=>{S.ligas=[liga];S.active=liga.id;
    const por={};liga.matches.forEach(m=>{if(!m.voided&&m.sessionId)(por[m.sessionId]||(por[m.sessionId]=[])).push(m)});
    Object.values(por).forEach(ms=>{const tot={};
      ms.sort((a,b)=>a.ts-b.ts).forEach(m=>{
        const sts=matchStints(liga,m).filter(s=>s.counted);if(!sts.length||!m.pre)return;
        const ini=m.startLineups||m.lineups,gks=(sts[0].gks)||m.gks||[];
        const lin=s=>(ini[s]||[]).filter(i=>i!==gks[s]);
        const seg=seguidosNoRacha(liga,m.sessionId,m.startedAt||m.ts,m,rec);
        const media=(o,s)=>Math.min(s===-1?0:1e9,lin(s).reduce((a,i)=>a+(o[i]||0),0)/Math.max(1,lin(s).length)/60000);
        const capG=s=>Math.min(CANS_TETO,media(seg,s));
        const av=[0,1].map(s=>{const xs=(ini[s]||[]).map(i=>m.pre[i]).filter(x=>typeof x==='number');return xs.length===(ini[s]||[]).length&&xs.length?xs.reduce((a,b)=>a+b,0)/xs.length:null});
        if(av[0]!==null&&av[1]!==null){
          const e=1/(1+Math.pow(10,(av[1]-av[0])/400)),r=m.result==='draw'?.5:m.result===0?1:0;
          const dG=capG(0)-capG(1),dT=media(tot,0)-media(tot,1);
          rows.push({y:r-e,e,r,dG,dT});
          [0,1].forEach(s=>lin(s).forEach(i=>{const k=liga.name+'|'+i,q=quem[k]||(quem[k]={liga:liga.name,nm:nameOf(liga,i),n:0,d:0});q.n++;q.d+=s===0?dG:-dG}));
        }
        sts.forEach(st=>{const p=stintPart(st);for(const id in p)if(p[id].role==='L')tot[id]=(tot[id]||0)+(st.dur||0)});
      });});
  });
  return {rows,quem};
}
function reg(rows,ks){const n=rows.length,k=ks.length;
  const A=ks.map(a=>ks.map(b=>rows.reduce((s,x)=>s+x[a]*x[b],0))),bv=ks.map(a=>rows.reduce((s,x)=>s+x[a]*x.y,0));
  const inv=k===1?[[1/A[0][0]]]:(()=>{const d=A[0][0]*A[1][1]-A[0][1]*A[1][0];return[[A[1][1]/d,-A[0][1]/d],[-A[1][0]/d,A[0][0]/d]]})();
  const b=inv.map(r=>r.reduce((s,v,j)=>s+v*bv[j],0));
  const s2=rows.reduce((s,x)=>s+(x.y-ks.reduce((t,a,j)=>t+b[j]*x[a],0))**2,0)/(n-k);
  return ks.map((a,j)=>({b:b[j]*100,e2:2*Math.sqrt(s2*inv[j][j])*100,z:b[j]/Math.sqrt(s2*inv[j][j])}))}
const fmt=x=>`${x.b.toFixed(2)} pt/min (±${x.e2.toFixed(2)}) = ${(x.b*PT_ELO).toFixed(1)} Elo/min`;

console.log('recuperação fora de quadra → efeito dos minutos seguidos (teto '+CANS_TETO+' min) · z = força da evidência');
const res=RECS.map(rec=>{const {rows,quem}=medir(rec),g=reg(rows,['dG'])[0];
  console.log('  '+recTxt(rec).padEnd(10),fmt(g).padEnd(50),'z='+(-g.z).toFixed(2)+(rec===CANS_REC?'  ← motor hoje':''));
  return {rec,rows,quem,g}});
const best=res.reduce((a,b)=>-b.g.z>-a.g.z?b:a);
const {rows,quem,g}=best;
console.log('\nmelhor recuperação: '+recTxt(best.rec)+' · '+rows.length+' partidas');
const j=reg(rows,['dG','dT']),sT=reg(rows,['dT'])[0];
console.log('só minutos totais     ',fmt(sT));
console.log('os dois juntos        seguidos',fmt(j[0]),' | totais',fmt(j[1]));
const flip=x=>({...x,y:-x.y,dG:-x.dG,e:1-x.e,r:1-x.r});
const sg=rows.map(x=>x.dG>=0?x:flip(x));
for(const [a,b] of [[0,1],[1,4],[4,8],[8,99]]){const xs=sg.filter(x=>x.dG>=a&&x.dG<b);if(!xs.length)continue;
  const ra=xs.reduce((s,x)=>s+x.r,0)/xs.length,ea=xs.reduce((s,x)=>s+x.e,0)/xs.length;
  console.log(`  lado com ${a}-${b} min seguidos a mais`.padEnd(40),'n='+String(xs.length).padStart(3),'venceu',Math.round(ra*100)+'%','esperado',Math.round(ea*100)+'%')}
const porLiga={};Object.values(quem).filter(q=>q.n>=30).forEach(q=>(porLiga[q.liga]||(porLiga[q.liga]=[])).push({nm:q.nm,c:q.d/q.n}));
for(const l in porLiga){const v=porLiga[l].sort((a,b)=>b.c-a.c);
  console.log(`${l}: ${v.length} pessoas com 30+ partidas · mais cansaço que o adversário, em média: ${v[0].nm} (${v[0].c.toFixed(1)} min) · menos: ${v[v.length-1].nm} (${v[v.length-1].c.toFixed(1)} min)`)}
const med=-g.b*PT_ELO;
const plaus=res.filter(r=>-r.g.z>=-g.z-0.5),lim=r=>Math.max(0,(-r.g.b-r.g.e2)*PT_ELO);
const pior=plaus.reduce((a,b)=>lim(b)<lim(a)?b:a),certo=lim(pior);
console.log(`\nformas que os dados não distinguem da melhor (z ≥ ${(-g.z-0.5).toFixed(2)}): ${plaus.map(r=>recTxt(r.rec)).join(', ')}`);
console.log(`medido (melhor forma): ${med.toFixed(1)} Elo por minuto seguido · certo (menor limite inferior, 2σ, em ${recTxt(pior.rec)}): ${certo.toFixed(1)} · motor hoje: CANS_ELO_MIN = ${CANS_ELO_MIN}, CANS_REC = ${CANS_REC}`);
console.log('→ usar CANS_REC = '+best.rec);
console.log(certo?`→ usar CANS_ELO_MIN = ${certo.toFixed(1)}`:'→ o efeito não é certo nestes dados: CANS_ELO_MIN = 0');
console.log(Math.abs(j[1].b)>j[1].e2?'→ os minutos TOTAIS ficaram significativos junto com os seguidos: hora de pô-los no motor':'→ minutos totais: ainda sem efeito separável, ficam fora');
"""
f = os.path.join(OUT, 'cansaco.js')
io.open(f, 'w', encoding='utf-8').write(core + '\n' + med)
r = subprocess.run(['node', f] + [os.path.abspath(a) for a in sys.argv[1:]], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout)
if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
