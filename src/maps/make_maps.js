// Generates inline SVG maps from Natural Earth (world-atlas, public domain). Usage: node make_maps.js <world-atlas dir> <topojson-client.js>
const fs=require('fs'),path=require('path');
const [,,WA,TC]=process.argv;const topo=require(TC);const OUT=__dirname;
const load=f=>{const t=JSON.parse(fs.readFileSync(path.join(WA,f)));return topo.feature(t,t.objects.land)};
function proj(b,W){const k=Math.cos((b.s+b.n)/2*Math.PI/180);const sx=W/((b.e-b.w)*k);const H=Math.round((b.n-b.s)*sx);
 return {W,H,p:(lon,lat)=>[+((lon-b.w)*k*sx).toFixed(1),+((b.n-lat)*sx).toFixed(1)]}}
function landPath(fc,b,P,minArea){let d='';const pad=1;
 for(const f of fc.features){const polys=f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates;
  for(const poly of polys){const ring=poly[0];let w=1e9,e=-1e9,s=1e9,n=-1e9;for(const [x,y] of ring){w=Math.min(w,x);e=Math.max(e,x);s=Math.min(s,y);n=Math.max(n,y)}
   if(e<b.w-pad||w>b.e+pad||n<b.s-pad||s>b.n+pad)continue;
   for(const r of poly){let last=null,seg='';const [X0,Y0]=P(b.w-.05,b.n+.05),[X1,Y1]=P(b.e+.05,b.s-.05);for(const [x,y] of r){let q=P(x,y);q=[Math.min(Math.max(q[0],X0),X1),Math.min(Math.max(q[1],Y0),Y1)];if(last&&Math.abs(q[0]-last[0])<0.6&&Math.abs(q[1]-last[1])<0.6)continue;seg+=(seg?'L':'M')+q[0]+' '+q[1];last=q}d+=seg+'Z'}}}
 return d}
function grat(b,P,step){let d='';for(let x=Math.ceil(b.w/step)*step;x<=b.e;x+=step){const a=P(x,b.n),c=P(x,b.s);d+=`M${a[0]} ${a[1]}L${c[0]} ${c[1]}`}
 for(let y=Math.ceil(b.s/step)*step;y<=b.n;y+=step){const a=P(b.w,y),c=P(b.e,y);d+=`M${a[0]} ${a[1]}L${c[0]} ${c[1]}`}return d}
const line=(P,pts)=>pts.map((q,i)=>{const [x,y]=P(q[1],q[0]);return (i?'L':'M')+x+' '+y}).join('');
const curve=(P,pts)=>{const q=pts.map(a=>P(a[1],a[0]));let d=`M${q[0][0]} ${q[0][1]}`;for(let i=1;i<q.length;i++){const a=q[i-1],c=q[i];const mx=(a[0]+c[0])/2,my=(a[1]+c[1])/2;d+=`Q${a[0]} ${a[1]} ${mx} ${my}`}const l=q[q.length-1];return d+`L${l[0]} ${l[1]}`};
function lab(P,lat,lon,t,dx,dy,cls,anchor){const [x,y]=P(lon,lat);return `<text x="${(x+dx).toFixed(1)}" y="${(y+dy).toFixed(1)}"${cls?` class="${cls}"`:''}${anchor?` text-anchor="${anchor}"`:''}>${t}</text>`}
function dot(P,lat,lon,r,cls){const [x,y]=P(lon,lat);return `<circle cx="${x}" cy="${y}" r="${r}"${cls?` class="${cls}"`:''}/>`}

// ---------- Athos map ----------
{const b={w:23.86,e:24.43,s:40.12,n:40.38};const {W,H,p}=proj(b,900);const L={features:[{geometry:{type:'MultiPolygon',coordinates:JSON.parse(fs.readFileSync(path.join(OUT,'athos_coast.json')))}}]};
 const R=[ // [lat,lon,name,dx,dy,anchor,russian?]
  [40.23694,24.20194,'Свято-Пантелеимонов монастырь',-12,4,'end',1],
  [40.2295,24.2235,'Старый Руссик',12,14,'start',1],
  [40.2480,24.2185,'Ксилургу',-12,0,'end',1],
  [40.2585,24.2515,'Андреевский скит (Серай)',12,-6,'start',1],
  [40.2770,24.2585,'Ильинский скит',-10,-8,'end',1]];
 const O=[[40.3400,24.1209,'Хиландар',-9,4,'end'],[40.316667,24.216667,'Ватопед',10,-6,'start'],[40.30583,24.16028,'Зограф',-10,4,'end'],
  [40.2835722,24.26655,'Пантократор',10,-4,'start'],[40.2127,24.2214,'Дафни',10,10,'start'],[40.2535,24.2440,'Карея',8,16,'start'],
  [40.1720,24.3830,'Великая Лавра',-10,-8,'end'],[40.32639,23.98111,'Уранополис',-8,-10,'middle']];
 let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Карта Святой Горы Афон с русскими обителями"><path class="grat" d="${grat(b,p,.1)}"/><path class="land" d="${landPath(L,b,p)}"/>`;
 const [px,py]=p(24.32722,40.15833);s+=`<path class="peak" d="M${px-11} ${py+9}L${px} ${py-11}L${px+11} ${py+9}Z"/>`+lab(p,40.15833,24.32722,'гора Афон, 2033 м',14,16,'sm');
 s+=lab(p,40.17,24.02,'Сингитский залив',0,0,'sea','middle')+lab(p,40.36,24.36,'Эгейское море',0,0,'sea','middle');
 for(const o of O)s+=dot(p,o[0],o[1],3.5,'town')+lab(p,o[0],o[1],o[2],o[3],o[4],'',o[5]);
 for(const r of R)s+=dot(p,r[0],r[1],7,'ru')+lab(p,r[0],r[1],r[2],r[3],r[4],'ru',r[5]);
 s+='</svg>';fs.writeFileSync(path.join(OUT,'athos.svg'),s);console.log('athos',W,H,s.length)}

// ---------- Route map ----------
const C={spb:[59.94,30.31],msk:[55.75,37.62],kyiv:[50.45,30.52],ode:[46.48,30.73],cpl:[41.01,28.98],sal:[40.64,22.94],ath:[40.237,24.202],na:[43.088,40.82]};
const medieval=[C.kyiv,[48.2,33.6],[46.6,32.3],[45.6,30.6],[43.6,28.9],[41.25,29.1],C.cpl,[40.45,26.9],[40.2,26.35],[40.05,25.4],C.ath];
const steam=[C.msk,[52.6,34.6],[49.0,31.6],C.ode,[44.6,30.4],[42.4,29.5],[41.25,29.1],C.cpl,[40.45,26.9],[40.2,26.35],[40.05,25.4],C.ath];
function routeMap(file,Wpx,dark){const b=dark?{w:18.5,e:44,s:39.4,n:56.6}:{w:20.5,e:43.5,s:37.6,n:61.2};const {W,H,p}=proj(b,Wpx);const L=load('land-50m.json');
 let s=`<svg ${dark?'class="map" ':'class="r" '}viewBox="0 0 ${W} ${H}" role="img" aria-label="Карта путей из России на Афон"><path class="grat" d="${grat(b,p,5)}"/><path class="land" d="${landPath(L,b,p)}"/>`;
 s+=`<path class="route2" d="${curve(p,medieval)}"/><path class="route" d="${curve(p,steam)}"/>`;
 if(!dark){s+=`<path class="route2" d="${line(p,[C.msk,C.spb])}"/><path class="route2" d="${curve(p,[C.ath,[40.05,25.4],[40.2,26.35],[40.45,26.9],C.cpl,[41.25,29.1],[41.9,33],[42.4,37.5],C.na])}"/>`}
 s+=lab(p,43.4,34.3,'Чёрное море',0,0,'sea','middle')+lab(p,39.2,24.6,'Эгейское',0,0,'sea','middle');
 const pts=dark?[[C.msk,'Москва',10,4,'start'],[C.kyiv,'Киев',-10,4,'end'],[C.ode,'Одесса',10,4,'start'],[C.cpl,'Константинополь',10,16,'start'],[C.ath,'Афон',-12,6,'end']]
  :[[C.msk,'Москва',-12,6,'end'],[C.spb,'Санкт-Петербург',12,6,'start'],[C.kyiv,'Киев',-12,6,'end'],[C.ode,'Одесса',12,6,'start'],[C.cpl,'Константинополь',10,26,'start'],[C.sal,'Салоники',-10,4,'end'],[C.ath,'Афон',-6,-14,'middle'],[C.na,'Новый Афон',-12,-12,'end']];
 for(const q of pts){const big=q[0]===C.ath;s+=dot(p,q[0][0],q[0][1],big?(dark?8:11):(dark?5.5:8),big?(dark?'big':'ru'):'')+lab(p,q[0][0],q[0][1],q[1],q[2],q[3],big&&!dark?'ru':'',q[4])}
 if(dark){s+=lab(p,48.6,33.9,'XI–XV вв.',0,0,'yr','start')+lab(p,51.6,35.8,'XIX в.',0,0,'yr','start')}
 s+='</svg>';fs.writeFileSync(path.join(OUT,file),s);console.log(file,W,H,s.length)}
routeMap('route.svg',900,false);routeMap('hero.svg',640,true);
