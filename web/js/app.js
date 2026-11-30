'use strict';
/* Converte o JSON do pipeline (data/processed/AAAA.json) nos dados de desenho:
   "Outros (N artistas)" vira a altura do pódio; os demais artistas viram andares (#1 no topo). */
function prep(J){const eo=a=>a.name.startsWith('Outros'),gs=J.genres,mx=Math.max(...gs.flatMap(g=>g.artists.filter(a=>!eo(a)).map(a=>a.minutes))),
alt=m=>Math.round(8+28*Math.sqrt(m/mx)),rest=g=>g.artists.filter(eo).reduce((s,a)=>s+a.minutes,0),mr=Math.max(...gs.map(rest))||1;
return{year:J.year,genres:gs.map(g=>{const ar=g.artists.filter(a=>!eo(a)).sort((a,b)=>a.minutes-b.minutes),ot=g.artists.find(eo),
fl=ar.map(a=>[a.name,a.minutes,alt(a.minutes),a.plays,(a.top_tracks||[]).slice(0,3).map(t=>[t.name,t.plays])]);
return{id:g.id,nome:g.name,gm:g.minutes,hp:Math.round(16+30*Math.sqrt(rest(g)/mr)),seed:[...g.id].reduce((s,c)=>s+c.charCodeAt(0),0),
o:ot?[ot.name,ot.minutes,ot.plays]:null,floors:fl,total:fl.reduce((s,f)=>s+f[2]+14,0)}})}}
const YEAR=(y=>/^\d{4}$/.test(y)?y:'2026')(new URLSearchParams(location.search).get('ano')||'2026');
fetch('../data/processed/'+YEAR+'.json').then(r=>{if(!r.ok)throw new Error('HTTP '+r.status);return r.json()}).then(J=>init(prep(J))).catch(e=>{
document.getElementById('ui').insertAdjacentHTML('beforeend','<p>Não foi possível carregar os dados ('+e.message+'). Rode <code>python -m http.server</code> na raiz do projeto e abra /web/.</p>')});

function init(D){
const ST={indie:[[['cobogo','#f0d9a6'],['vidro','#bfdcdc'],['madeira','#e9b99a'],['fita','#e6d8b8']],'#e9a58c','#e6dcc2','plano','#e4d3ae'],
rock:[[['corrugado','#c3cbd6'],['grade','#d9c0b3'],['tijolo','#cfa99c'],['fita','#bfc9cf']],'#e07f6e','#cfcac2','chamine'],
asia:[[['colunas','#efd0c4'],['cobogo','#f3e6c8'],['madeira','#eeb0a6'],['grade','#f0d9b8']],'#e9857a','#f0e2cc','pagoda','#e8998d'],
metal:[[['corrugado','#bfbbd3'],['fita','#c6d8d4'],['gotico','#d3cde0'],['gotico','#bfc7d9']],'#e8978c','#dcd6c8','coroa'],
mpb:[[['cobogo','#f0d9a6'],['fita','#f2c4a3'],['colunas','#cfe2c7'],['madeira','#bcdbe0']],'#e98f6f','#efe3c8','caixa'],
pop:[[['vidro','#f4c1d3'],['grade','#c9d8f1'],['cobogo','#f7e3a8'],['fita','#cdeadf']],'#f08fb0','#f3d7e2','escalonado'],
dreampop:[[['arqueada','#d8cdea'],['arqueada','#cfe6dc'],['arqueada','#f2d5d9'],['colunas','#e4dcf0']],'#b9a6dc','#e6e0f0','bulbo'],
folk:[[['madeira','#e6d2b0'],['tijolo','#d9c3a0'],['madeira','#cde0c4'],['grade','#e9c9bd']],'#c97f6b','#e0d3b8','gable'],
rock_brasil:[[['concreto','#d4d0c8'],['concreto','#c8cdd0'],['grade','#d9cfc4'],['cobogo','#cfcac2']],'#e8978c','#c9c5bd','escalonado'],
emo:[[['madeira','#cdbfd6'],['tijolo','#c9a9b5'],['arqueada','#b9bdd4'],['colunas','#d9c9d6']],'#a87fa3','#d3c9d6','mansarda'],
eletronica:[[['vidro','#bfe0e8'],['fita','#cfc8ee'],['vidro','#c3ecd9'],['cobogo','#dad3f2']],'#e7a0e6','#d6dde8','radome'],
classica_trilhas:[[['colunas','#efe8d8'],['colunas','#e3dcec'],['grade','#dfe8e4'],['fita','#f1e0d6']],'#c9b27c','#ece6d6','cupula'],
jazz_soul:[[['colunas','#a9b8d6'],['vidro','#9fcfcf'],['colunas','#d9b5c0'],['grade','#c9b8a0']],'#d9b45e','#d3d6e4','escalonado'],
outros:[[['grade','#d8d4cc'],['fita','#cfd3d4'],['grade','#ddd0c4'],['fita','#d4cfc9']],'#b9b3a8','#d6d1c8','plano']};
const PD={indie:'vitrine',rock:'docas',asia:'pilotis',metal:'ogivas',mpb:'pilotis',pop:'vitrine',dreampop:'arcadas',folk:'pilotis',rock_brasil:'docas',emo:'arcadas',eletronica:'vitrine',classica_trilhas:'arcadas',jazz_soul:'vitrine',outros:'docas'};
document.querySelector('#ui h1').textContent='Cidade da Música · '+YEAR;
const LN='#3d4748',LM=new THREE.LineBasicMaterial({color:LN}),K=.83,L=100,pick=[];
const rnd=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const sh=(h,k)=>'#'+[1,3,5].map(i=>Math.min(255,Math.round(parseInt(h.substr(i,2),16)*k)).toString(16).padStart(2,'0')).join('');
const lam=c=>new THREE.MeshLambertMaterial({color:c});
function M(geo,mat,x,y,z,p,ud){const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,30),LM));if(ud){m.userData=ud;pick.push(m)}p.add(m);return m}
const B=(w,h,d,c,x,y,z,p,ud)=>M(new THREE.BoxGeometry(w,h,d),Array.isArray(c)?c:lam(c),x,y+h/2,z,p,ud);
const C=(rt,rb,h,c,x,y,z,p,sg=20)=>M(new THREE.CylinderGeometry(rt,rb,h,sg),lam(c),x,y+h/2,z,p);
const S=(r,c,x,y,z,p,sx=1,sy=1,sz=1)=>{const m=M(new THREE.SphereGeometry(r,16,12),lam(c),x,y,z,p);m.scale.set(sx,sy,sz);return m};
const TC={};
function tex(t,c,acc,rep){const k=t+c+rep;if(TC[k])return TC[k];const W=128,H=64,cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d'),dk='#8397a2',lt='#f6f0dd',gl='#e4f0f1';
g.fillStyle=c;g.fillRect(0,0,W,H);const win=(x,y,w,h,l)=>{g.fillStyle=l?lt:dk;g.fillRect(x,y,w,h);g.strokeStyle=LN;g.lineWidth=1;g.strokeRect(x,y,w,h)};
if(t=='grade'||t=='tijolo'||t=='madeira'){if(t!='grade'){g.fillStyle=sh(c,.86);for(let y=4;y<H;y+=5)g.fillRect(0,y,W,1)}[16,56,96].forEach((x,i)=>win(x,14,24,36,(i+c.length)%3==0))}
else if(t=='fita'){g.fillStyle=dk;g.fillRect(6,18,116,28);for(let i=0;i<8;i++)if(i%4){g.fillStyle=gl;g.fillRect(8+i*14,21,12,22)}}
else if(t=='vidro'){g.fillStyle=gl;g.fillRect(6,6,116,52);g.fillStyle=sh(c,.7);for(let i=1;i<4;i++)g.fillRect(6+i*29,6,2,52);g.fillRect(6,31,116,2)}
else if(t=='cobogo'){g.fillStyle=sh(c,.9);g.fillRect(10,6,108,52);for(let r=0;r<6;r++)for(let q=0;q<6;q++){g.fillStyle=(r+q)%5?sh(c,.7):lt;g.fillRect(14+q*17,9+r*8,12,6)}}
else if(t=='colunas'){win(18,8,34,48,0);win(76,8,34,48,1);g.fillStyle=sh(c,1.07);[0,58,120].forEach(x=>g.fillRect(x,0,8,H))}
else if(t=='corrugado'){g.fillStyle=sh(c,.9);for(let x=4;x<W;x+=8)g.fillRect(x,0,2,H);g.fillStyle=acc;g.fillRect(26,14,10,36);g.fillRect(80,14,10,36)}
else if(t=='concreto'){g.fillStyle=sh(c,.84);g.fillRect(0,31,W,2);for(let x=32;x<W;x+=32)g.fillRect(x,0,2,H);g.fillStyle=acc;g.fillRect(70,8,6,48)}
else[[18,50],[74,106]].forEach(([a,b],i)=>{g.beginPath();g.moveTo(a,56);g.lineTo(a,26);if(t=='gotico'){g.quadraticCurveTo(a,12,(a+b)/2,6);g.quadraticCurveTo(b,12,b,26)}else g.arc((a+b)/2,26,(b-a)/2,Math.PI,0);g.lineTo(b,56);g.closePath();g.fillStyle=i?lt:dk;g.fill();g.strokeStyle=LN;g.stroke()});
const T=new THREE.CanvasTexture(cv);T.wrapT=THREE.RepeatWrapping;T.repeat.set(1,rep);T.anisotropy=4;return TC[k]=T}
function ptex(k,pod,acc){const W=128,H=64,cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d'),dk='#8397a2';g.fillStyle=pod;g.fillRect(0,0,W,H);g.strokeStyle=LN;g.lineWidth=1;
if(k=='docas')[[12,44],[72,104]].forEach(([a,b])=>{g.fillStyle=dk;g.fillRect(a,24,b-a,40);g.strokeRect(a,24,b-a,40);g.fillStyle=acc;g.fillRect(a,16,b-a,8);g.strokeRect(a,16,b-a,8)});
else if(k=='vitrine'){g.fillStyle='#e4f0f1';g.fillRect(6,28,116,34);g.fillStyle=sh(pod,.7);for(let i=1;i<6;i++)g.fillRect(6+i*19,28,2,34);g.fillStyle=acc;g.fillRect(4,12,120,16);g.fillStyle='rgba(255,255,255,.55)';for(let i=0;i<10;i+=2)g.fillRect(4+i*12,12,12,16);g.strokeRect(4,12,120,16)}
else if(k=='pilotis'){g.fillStyle=dk;g.fillRect(4,14,120,48);g.strokeRect(4,14,120,48);g.fillStyle=sh(pod,1.05);[12,44,76,108].forEach(x=>{g.fillRect(x,10,7,54);g.strokeRect(x,10,7,54)})}
else[[8,40],[48,80],[88,120]].forEach(([a,b])=>{g.beginPath();g.moveTo(a,64);g.lineTo(a,34);if(k=='ogivas'){g.quadraticCurveTo(a,22,(a+b)/2,10);g.quadraticCurveTo(b,22,b,34)}else g.arc((a+b)/2,34,(b-a)/2,Math.PI,0);g.lineTo(b,64);g.closePath();g.fillStyle=dk;g.fill();g.stroke()});
const T=new THREE.CanvasTexture(cv);T.anisotropy=4;return new THREE.MeshLambertMaterial({map:T})}
function topper(t,cp,acc,pod,g,y,w){const c0=cp[0][1],c1=cp[1][1],c2=cp[2][1],mast=(x,z,y0,h)=>{C(.6,.6,h,'#a8b0b6',x,y0,z,g,6);S(1.6,acc,x,y0+h,z,g)};
if(t=='coroa')[[0,0,26],[-.3,-.2,16],[.3,.2,16],[-.3,.25,12],[.3,-.25,12]].forEach(([a,b,h])=>M(new THREE.ConeGeometry(3.5,h*K*1.6,4),lam(c0),a*w,y+h*K*.8,b*w,g));
else if(t=='gable'){const m=M(new THREE.CylinderGeometry(w*.62,w*.62,w*.98,3),lam(acc),0,y+w*.17,0,g);m.rotation.x=-Math.PI/2;m.scale.z=.55;B(5,12*K,5,sh(c0,.9),w*.2,y+3,w*.15,g)}
else if(t=='cupula'){M(new THREE.SphereGeometry(w*.42,20,10,0,Math.PI*2,0,Math.PI/2),lam(c0),0,y,0,g);S(2,acc,0,y+w*.42+2,0,g)}
else if(t=='caixa'){C(w*.3,w*.3,16*K,c2,0,y,0,g);C(w*.31,w*.31,2.5,acc,0,y+6,0,g)}
else if(t=='escalonado'){B(.8*w,10*K,.8*w,c1,0,y,0,g);B(.55*w,9*K,.55*w,sh(c1,.96),0,y+10*K,0,g);mast(0,0,y+19*K,25*K)}
else if(t=='palmeira'){C(1.4,2,26*K,'#d9bfa0',0,y,0,g,8);for(let i=0;i<6;i++){const a=i*1.05,m=S(7,'#8fc9a0',Math.cos(a)*7,y+26*K,Math.sin(a)*7,g,2.2,.25,.8);m.rotation.y=-a}}
else if(t=='radome'){B(.35*w,5,.35*w,c0,0,y,0,g);S(w*.36,'#d7ecf8',0,y+5+w*.3,0,g);mast(0,0,y+5+w*.6,18*K)}
else if(t=='chamine'){B(.4*w,8*K,.4*w,c0,-.25*w,y,.2*w,g);C(w*.14,w*.16,42*K,sh(c0,.95),.12*w,y,-.05*w,g);C(w*.165,w*.165,3,acc,.12*w,y+30*K,-.05*w,g);S(5,'#ece9f0',.12*w+4,y+48*K,-.05*w,g);S(6.5,'#f3f1f6',.12*w+10,y+56*K,-.05*w,g)}
else if(t=='pagoda'){let yy=y;for(let i=0;i<3;i++){const bw=w*(.62-.15*i);B(bw,9*K,bw,c0,0,yy,0,g);yy+=9*K;B(bw+14,3,bw+14,acc,0,yy,0,g);yy+=3}mast(0,0,yy,18*K)}
else if(t=='bulbo'){B(.6*w,8*K,.6*w,c0,0,y,0,g);S(w*.28,acc,0,y+8*K+w*.34,0,g,1,1.3,1);M(new THREE.ConeGeometry(3,10,8),lam(acc),0,y+8*K+w*.74,0,g)}
else if(t=='mansarda'){M(new THREE.CylinderGeometry(w*.39,w*.72,14*K,4),lam(c2),0,y+7*K,0,g).rotation.y=Math.PI/4;B(5,12*K,5,sh(c2,.9),w*.2,y+3,w*.15,g)}
else{B(w+9,3,w+9,sh(pod,.97),0,y,0,g);B(.4*w,10*K,.4*w,c0,.2*w,y+3,0,g);mast(-.25*w,.2*w,y+3,20*K)}}
function build(G,s,g){const[cp,acc,pod,tp,bei]=s,w=55,r=rnd(G.seed),ph=G.hp*K;let y=ph,last=-1;const pm=ptex(PD[G.id]||'docas',pod,acc),pt=lam(sh(pod,1.05));B(66,ph,66,[pm,pm,pt,pt,pm,pm],0,0,0,g,G.o?{a:G.o[0],m:G.o[1],p:G.o[2],t:[],g:G.nome,gm:G.gm,r:0,mats:[pm,pt]}:0);
G.floors.forEach(([a,m,hp,pl,tr],ix)=>{let k;do k=Math.floor(r()*cp.length);while(k==last&&cp.length>1);last=k;const[t,c]=cp[k],h=hp*K,f=new THREE.MeshLambertMaterial({map:tex(t,c,acc,Math.max(1,Math.round(hp/24)))}),top=lam(sh(c,1.08));
B(w,6*K,w,sh(pod,.92),0,y,0,g);y+=6*K;B(w,h,w,[f,f,top,top,f,f],0,y,0,g,{a,m,p:pl,t:tr,g:G.nome,gm:G.gm,r:G.floors.length-ix,mats:[f,top]});y+=h;const bw=bei?w+9:w+1.5;B(bw,8*K,bw,bei||sh(pod,.97),0,y,0,g);y+=8*K});topper(tp,cp,acc,pod,g,y,w)}
const VER=[['#a6c9b3','#c6dfc2'],['#b9d3a8','#d3e6c0'],['#9fc4b0','#bcdcc6'],['#c0d9a6','#dbeabf']];
function trees(g,r){[[-37,18],[37,-14],[8,40]].forEach(([x,z])=>{const k=.75+r()*.55,v=VER[Math.floor(r()*4)];C(.9*k,1.2*k,7*k,'#cdb9a0',x+(r()-.5)*7,0,z+(r()-.5)*5,g,8);const px=x+(r()-.5)*7,pz=z+(r()-.5)*5;S(7.5*k,v[0],px,10*k,pz,g);if(r()<.55)S(4.8*k,v[0],px+(r()<.5?-5:5)*k,12*k,pz,g)})}
const rd=new THREE.WebGLRenderer({antialias:true});rd.setPixelRatio(Math.min(devicePixelRatio,2));rd.shadowMap.enabled=true;rd.shadowMap.type=THREE.PCFSoftShadowMap;document.body.appendChild(rd.domElement);
const bgc=()=>rd.setClearColor(getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()||'#f4efe3');bgc();matchMedia('(prefers-color-scheme:dark)').addEventListener('change',bgc);
const sc=new THREE.Scene(),cam=new THREE.OrthographicCamera(-1,1,1,-1,-3000,6000),home=new THREE.Vector3(620,620,620),tg=new THREE.Vector3(0,90,0);
function fit(){const a=innerWidth/innerHeight,f=520;cam.left=-f*a;cam.right=f*a;cam.top=f;cam.bottom=-f;cam.updateProjectionMatrix();rd.setSize(innerWidth,innerHeight)}
sc.add(new THREE.AmbientLight(0xffffff,.78));const sun=new THREE.DirectionalLight(0xffffff,.55);sun.position.set(-320,560,260);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-700,right:700,top:700,bottom:-700,near:1,far:1600});sc.add(sun);

const st=L*1.55,cells=[];B(4*st,2,4*st,'#807b8c',0,-3.5,0,sc);
{const sp=19,n=Math.floor((4*st-12)/sp),mk=lam('#f1ecdf'),ix=new THREE.InstancedMesh(new THREE.BoxGeometry(2,.2,10),mk,3*n),iz=new THREE.InstancedMesh(new THREE.BoxGeometry(10,.2,2),mk,3*n),m4=new THREE.Matrix4();let c=0;
for(let k=-1;k<=1;k++)for(let q=0;q<n;q++){const p=-2*st+11+q*sp;m4.setPosition(k*st,-1.4,p);ix.setMatrixAt(c,m4);m4.setPosition(p,-1.4,k*st);iz.setMatrixAt(c,m4);c++}
ix.receiveShadow=iz.receiveShadow=true;sc.add(ix,iz)}

const AN={clouds:[],cars:[],ppl:[]};let anim=!matchMedia('(prefers-reduced-motion: reduce)').matches,T=0,tl=performance.now();
for(let i=0;i<8;i++){const g=new THREE.Group(),r=rnd(i*31+9),w=2*st+80;[[0,0,1],[-9,-1,.75],[9,-1,.8],[3,3,.7]].forEach(([x,y,k])=>S(9*k,'#fbf8f0',x,y,0,g,1.25,.8,1));
g.position.set((r()*2-1)*w,430+r()*90,(r()*2-1)*2*st);g.userData={x0:g.position.x,v:5+r()*6};sc.add(g);AN.clouds.push(g)}
const CC=['#f2a99c','#a9c9e8','#f0d78c','#b8dcc2','#d8b8e8','#f4e2c6'];
function car(c,g){B(14,4,7,c,0,1.4,0,g);B(7,3.4,6,'#dbeaf0',-1.5,5.4,0,g);[[-4.5,-3.6],[-4.5,3.6],[4.5,-3.6],[4.5,3.6]].forEach(([x,z])=>{C(1.6,1.6,1.4,'#59616b',x,.9,z,g,10).rotation.x=Math.PI/2})}
for(let a=0;a<2;a++)for(let k=-1;k<=1;k++)for(const d of[-1,1]){const g=new THREE.Group(),r=rnd(a*50+(k+1)*9+d+7);car(CC[Math.floor(r()*6)],g);
g.position.y=-1.5;g.rotation.y=a==0?(d>0?-Math.PI/2:Math.PI/2):(d>0?0:Math.PI);g.userData={axis:a,k,dir:d,s0:r()*4*st,v:22+r()*12};sc.add(g);AN.cars.push(g)}
function people(g,r){for(let i=0;i<2;i++){const p=new THREE.Group(),c=['#e9857a','#8fb8d9','#f0c46d','#a9d3b8','#c9a9e0'][Math.floor(r()*5)];
C(.9,1,3.2,c,0,0,0,p,8);S(.85,['#f0cdb0','#d9a88a','#b98062'][Math.floor(r()*3)],0,4.1,0,p);p.scale.setScalar(1.5);p.userData={s0:r()*368,v:5+r()*3,dir:i?1:-1};g.add(p);AN.ppl.push(p)}}
function tick(){const n=performance.now(),dt=Math.min(.1,(n-tl)/1000);tl=n;if(!anim)return;T+=dt;const w=2*st+80,len=4*st-16;
AN.clouds.forEach(c=>{const u=c.userData;c.position.x=((u.x0+T*u.v+w)%(2*w))-w});
AN.cars.forEach(c=>{const u=c.userData,p=-2*st+8+(((u.s0+u.dir*u.v*T)%len)+len)%len;if(u.axis==0)c.position.set(u.k*st-6*u.dir,-1.5,p);else c.position.set(p,-1.5,u.k*st+6*u.dir)});
AN.ppl.forEach(p=>{const u=p.userData,q=(((u.s0+u.dir*u.v*T)%368)+368)%368;let x,z;if(q<92){x=q-46;z=-46}else if(q<184){x=46;z=q-138}else if(q<276){x=230-q;z=46}else{x=-46;z=322-q}p.position.set(x,Math.abs(Math.sin(T*9+u.s0))*.35,z)})}
{const ui=document.getElementById('ui'),b=document.createElement('button'),lb=()=>b.textContent=anim?'Pausar animação':'Retomar animação';b.style.marginLeft='6px';lb();b.onclick=()=>{anim=!anim;lb()};ui.appendChild(b)}
for(let i=0;i<4;i++)for(let j=0;j<4;j++)if(!((i==0&&j==3)||(i==3&&j==0)))cells.push([i,j]);cells.sort((a,b)=>a[0]+a[1]-b[0]-b[1]||a[0]-b[0]);
const gs=[...D.genres].sort((a,b)=>b.total-a.total),r0=rnd(7);
[...cells,[0,3],[3,0]].forEach(([i,j],n)=>{const g=new THREE.Group();g.position.set((i-1.5)*st,.5,(j-1.5)*st);sc.add(g);
const sl=B(L,2,L,'#e8e3d6',0,-2,0,g);B(L*.85,.5,L*.85,'#d4dcb3',0,-.5,0,g);const G=gs[n];if(G)build(G,ST[G.id]||ST.outros,g);trees(g,rnd(n*17+5));people(g,rnd(n*13+3))});
const ct=new THREE.Vector3();const oc=new THREE.OrbitControls(cam,rd.domElement);oc.enableDamping=true;oc.minZoom=.5;oc.maxZoom=4;oc.maxPolarAngle=Math.PI/2.05;
function reset(){cam.position.copy(home);cam.zoom=1;oc.target.copy(tg);cam.updateProjectionMatrix();oc.update()}reset();fit();addEventListener('resize',fit);document.getElementById('rs').onclick=reset;
const ray=new THREE.Raycaster(),mv=new THREE.Vector2(),tip=document.getElementById('tip');
rd.domElement.addEventListener('pointermove',e=>{mv.set(e.clientX/innerWidth*2-1,-e.clientY/innerHeight*2+1);ray.setFromCamera(mv,cam);const h=ray.intersectObjects(pick,false)[0];
if(h){const u=h.object.userData;tip.style.display='block';tip.style.left=e.clientX+14+'px';tip.style.top=e.clientY+14+'px';tip.innerHTML='<b>'+u.a+'</b><br>'+Math.round(u.m).toLocaleString('pt-BR')+' min · '+u.g}else tip.style.display='none'});
const pn=document.getElementById('pn'),esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),fmt=m=>Math.floor(m/60)?Math.floor(m/60)+' h '+Math.round(m%60)+' min':Math.round(m)+' min';
let cur=null,focus=null,dn=null;
function sel(m){if(cur)cur.userData.mats.forEach(x=>x.emissive.setHex(0));cur=m;if(!m){pn.style.display='none';return}m.userData.mats.forEach(x=>x.emissive.setHex(0x6a5a2a));const u=m.userData,pc=Math.round(u.m/u.gm*100);
pn.style.display='block';pn.innerHTML='<button class="x" id="cx" aria-label="Fechar">×</button><small>'+esc(u.g)+'</small><h2>'+esc(u.a)+'</h2><div>'+fmt(u.m)+' · '+u.p.toLocaleString('pt-BR')+' reproduções</div><div class="bar"><i style="width:'+pc+'%"></i></div><small>'+pc+'% do gênero · '+(u.r?'#'+u.r+' do gênero':'base do prédio')+'</small>'+(u.t&&u.t.length?'<ol>'+u.t.map(t=>'<li>'+esc(t[0])+' <small>('+t[1]+'×)</small></li>').join('')+'</ol>':'');
document.getElementById('cx').onclick=()=>sel(null);focus=m.getWorldPosition(new THREE.Vector3())}
rd.domElement.addEventListener('pointerdown',e=>dn=[e.clientX,e.clientY]);
rd.domElement.addEventListener('pointerup',e=>{if(!dn||Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>5)return;mv.set(e.clientX/innerWidth*2-1,-e.clientY/innerHeight*2+1);ray.setFromCamera(mv,cam);const k=ray.intersectObjects(pick,false)[0];sel(k?k.object:null)});
(function loop(){requestAnimationFrame(loop);tick();if(focus){const d=focus.clone().sub(oc.target).multiplyScalar(.1);oc.target.add(d);cam.position.add(d);if(d.length()<.05)focus=null}oc.update();rd.render(sc,cam)})();

}
