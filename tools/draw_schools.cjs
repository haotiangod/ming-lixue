/* Original vector illustration & EU4 texture writer. Node + sharp 0.35.
 * Run node tools/draw_schools.cjs [preview directory]. No game art as input. */
const fs=require('node:fs'), path=require('node:path'), sharp=require('sharp');
const root=path.resolve(__dirname,'..');
const out=process.argv[2] ? path.resolve(process.argv[2]) : null;
const src=(module,asset)=>path.join(root,'src',module,'gfx',asset);
function save(p,b){ fs.mkdirSync(path.dirname(p),{recursive:true}); fs.writeFileSync(p,b) }
const schools=['lixue','xinxue','jingxue'];
let state=123456, n=4;
const R=(a=0,b=1)=>a+(b-a)*((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
const I=x=>Math.round(x*100)/100;
const many=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('');
const P=(d,c='none',s='none',w=.5,o=1)=>`<path d="${d}" fill="${c}" stroke="${s}" stroke-width="${w}" opacity="${o}"/>`;
const E=(x,y,r,h,c,o=1,s='none',w=.5)=>`<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${h}" fill="${c}" opacity="${o}" stroke="${s}" stroke-width="${w}"/>`;
const B=(x,y,w,h,c,o=1,r=0)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}" opacity="${o}"/>`;
const G=(x,y,a,k,z=0,op=1,sy=k)=>`<g transform="translate(${x} ${y}) rotate(${z}) scale(${k} ${sy})" opacity="${op}">${a}</g>`;
const L=(x,y,a,b,c,w=.6,o=1)=>P(`M${x} ${y}L${a} ${b}`,'none',c,w,o);
const u=k=>'url(#'+k+')';
const grad=(id,cs,rad=false,horiz=false)=>{
 const t=rad?'radialGradient':'linearGradient';
 return `<${t} id="${id}" ${rad?'cx=".37" cy=".29"':horiz?'x2="1" y2="0"':'x2="0" y2="1"'}>`+cs.map((c,i)=>`<stop offset="${i/(cs.length-1)}" stop-color="${c}"/>`).join('')+`</${t}>`
};
const ink='#1b2527', ochre='#b57944', ivory='#ffe5b1', gold='#e5b369', bark='#45342b', rice='#e4c68e', dark='#131d21';
const layers=[
 ['#a4b7b2','#f0dbad','#f9e4b9','#a8ada0','#738f89','#446765','#254746','#a4b2a1','#667d70','#37433c','#446b65','#c3995a','#cbb87a'],
 ['#9e7771','#f5b980','#ffdc98','#d49a76','#ab7160','#805246','#513532','#d9a072','#905749','#582925','#9e3e26','#dc7135','#ffba58'],
 ['#536e7f','#b9c6bb','#f1d7a2','#8b9e9b','#5e7d82','#385c66','#203e4b','#a5b6aa','#516f75','#172e35','#385048','#91945b','#dfbd6d']
];
const defs=pal=>grad('sky',pal.slice(0,3))+grad('lake',[pal[7],pal[2],pal[7],pal[8]])+
 grad('gilt',['#fffbd1','#edd58b','#804325','#fbc769','#885424','#f6db91'],false,true)+
 grad('wood',['#b67a45','#704226','#391f1b'])+grad('paper',['#ffe4ac','#d4ab6d','#a97645'])+
 grad('paper2',['#c99b64','#ffe7b5','#f3d295','#c69d63','#754322'],false,true)+
 grad('eave',['#496469','#1a3037','#111b21'])+grad('red',['#ea6540','#a62e1f','#561619'])+
 grad('brass',['#ffeaaa','#edb259','#b5782e','#5d321e'],true)+grad('mirror',['#fff3c5','#e2d6a5','#a1875a','#7c5f39','#493220'],true)+
 grad('glint',['#ffffdf','#a4c0b1','#517770','#174047'],true)+grad('seal',['#af4428','#6b1712','#441413'])+
 grad('cloth',['#5e7b7b','#2b4653','#142836'])+grad('fire',['#ffffd0','#ffcc5b','#bc4620'],true)+
 grad('edge',['#f7ce71','#ae7336','#744426','#211b19'])+grad('black',['#364344','#101819','#060c10'],true);
function svg(w,h,d,p=layers[0]){return `<svg xmlns="http://www.w3.org/2000/svg" width="${w*n}" height="${h*n}" viewBox="0 0 ${w} ${h}" stroke-linecap="round" stroke-linejoin="round"><defs>${defs(p)}</defs>${d}</svg>`}
function ridge(x,y,w,h,c,pale,detail=1){
 const count=Math.ceil(w/2.5),pts=[];
 let wind=R(-.18,.18), freq=R(11,21),phase=R(-3,2),z0=R(.16,.33);
 for(let j=0;j<=count;j++){
  let t=j/count,z=Math.sin(t*Math.PI);
  let height=Math.max(0,z*(.54+z0*Math.sin(t*freq+phase)+.087*Math.sin(35*t-.4)+.056*Math.sin(t*78)+R(-.075,.075))+.28*Math.pow(z,5));
  pts.push([I(x+t*w+height*wind*h),I(y-height*h)]);
 }
 let d='M'+pts.map(pt=>pt.join(' ')).join('L')+ 'Q'+I(x+w/2)+' '+I(y+R(-1,4))+' '+x+' '+y+'Z';
 let r=P(d,c,c,.42);
 for(let i=2;i<count-1;i++){
  let [a,b]=pts[i],l=(y-b)*R(.14,.85),q=R(-.36,.21);
  if(R()<.44) r+=P(`M${a} ${b} q${q*l} ${l*.64} ${q*l-l*.27} ${l}l${l*.09} ${-l*.35}Z`,pale,'none',0,R(.08,.38));
  if(R()<.7) r+=P(`M${a} ${b} q${q*l} ${l*.52} ${q*l-l*.32} ${l}`,'none',ink,R(.23,.7),R(.06,.24));
  if(detail && R()<.66) r+=many(3,()=>E(a+R(-2,2),b-R(-.1,1),R(.35,1.7),R(.3,1),c,.76));
 }
 return r;
}
function grove(x,y,wide,size,p){
 let r='';
 for(let i=0;i<wide/2;i++){
  let tx=x+R(0,wide),ty=y+R(-2,2),s=R(.3,1)*size;
  r+=L(tx,ty,tx+s*.15,ty-s,p[9],.6)+E(tx+s*.13,ty-s,s*.5,s*.63,p[9]);
  for(let z=0;z<5;z++)r+=E(tx+s*.10+R(-.47,.47)*s,ty-s*R(.87,1.55),s*R(.11,.38),s*.19,p[R()>.3?10:11],.71)
 }
 return r;
}
function lake(p,sunx){
 let r=B(0,72,512,62,u('lake'));
 for(let i=0;i<430;i++){
  let y=R(73,132),x=R(0,512),l=R(.8,19);
  r+=P(`M${x} ${y} l${l} ${R(-.55,.55)} l-${l*.6} 0.45Z`,R()>.55?p[6]:ivory,'none',0,R(.13,.47));
 }
 for(let i=0;i<80;i++){
  let y=R(75,122),x=sunx+R(-1,1)*R(4,30);
  r+=L(x,y,x+R(2,17),y,ivory,R(.4,1),R(.25,.74));
 }
 return r;
}
function roof(w,h,flat=0) {
 let m=w/2,t=w*.25;
 let edge=`M${-m} ${-h*.22}Q${-m*.72} 3 0 0Q${m*.72} 3 ${m} ${-h*.22}`;
 let r=P(edge+`Q${t*1.15} ${-h*.58} ${t*(1-flat)} ${-h}H${-t*(1-flat)}Q${-t*1.15} ${-h*.58} ${-m} ${-h*.22}Z`,u('eave'),ink,1.2);
 for(let j=0;j<Math.round(w/2);j++){
  let a=(j/Math.round(w/2)*2-1),y=-Math.pow(Math.abs(a),4)*h*.22+.55;
  r+=P(`M${a*t*(1-flat)} ${-h+.4} Q${a*m*.7} ${-h*.19} ${a*m} ${y}`,'none','#bcc1a2',.47,R(.38,.8));
  r+=E(a*m,y,.61,.6,ink,1,ochre,.25);
 }
 r+=P(edge,'none',ink,2)+P(edge,'none',gold,.64);
 for(let i of [-1,1]){
  let a=t*(1-flat)*i;
  r+=P(`M0 ${-h}H${a}q${i*3} 0 ${i*4} -3l${-i} 5Q${a*.8} ${-h+1} 0 ${-h+1}Z`,ink,ink,.6)+G(i*m,-h*.22,P('M0 0 q3 -1 3 -5 q-2 3 -5 3 l-1 3Z',ink)+L(0,-.5,2,-3,gold,.45),i,0,1,1)
 }
 return r;
}
function hall(x,y,k){
 let r=E(0,1,59,4,ink,.5)+B(-40,-27,80,25,'#d0ab7e')+B(-34,-25,68,23,'#754337');
 r+=B(-26,-21,52,20,ink)+many(13,i=>B(-24.4+i*4,-19,3.1,11,i%4===2?'#eeae61':'#ae6e41'));
 r+=many(3,i=>B(-26,-18+i*4,52,.8,bark));
 r+=B(-12,-21,24,20,'#241c1a')+B(-8,-15,16,13,u('red'))+L(0,-15,0,-.5,bark,.75);
 for(let a of [-37,-28,-13,13,28,37])r+=B(a-1.6,-28,3.3,27,'#672c22')+B(a-1.4,-27,.8,25,'#d46638')+B(a-2,-3,4,3,'#a99270');
 r+=B(-42,-26,84,4,'#534430')+B(-42,-23,84,1,'#cf9650')+G(0,-27,roof(100,16),1);
 r+=B(-7,-28,14,6,ink,1,.4)+B(-6,-27,12,.5,gold)+many(4,i=>B(-5+i*2.8,-25.9,1.5,2.2,gold,.9));
 r+=B(-44,-2,88,3,'#988567')+B(-45,-2,90,.8,rice)+many(5,i=>B(-10-i*.9,.7+i*1.3,20+i*1.8,1.2,i%2?rice:'#827660'));
 return G(x,y,r,k);
}
function tower(x,y,k) {
 let r=B(-9,-20,18,20,'#88533d');
 for(let j=0;j<6;j++){let w=22-j*2,h=11,i=-j*h; r+=B(-w/2,i-h,w,h,j%2?'#be895c':'#cc9c69')+B(-w*.37,i-h,w*.74,h*.9,bark)+B(-w*.05,i-h,w*.13,h,ink)+G(0,i-h+1,roof(w*1.8,5,.75),1)}
 return G(x,y,r+L(0,-69,0,-84,ink,1.4)+many(4,i=>E(0,-71-i*2.5,2-i*.35,.88,bark)),k)
}
function scholar(x,y,k,col,side=1,pose=0){
 let r=E(.3,.3,5.1,.9,ink,.45)+B(-2.8,-2,2.9,2,dark)+B(1.3,-2,3.2,2,dark);
 r+=P('M-2 -16Q-4 -15 -4 -12L-5 -2Q-3 -1 4 -2L2 -13L1 -16Z',col,ink,.56);
 r+=P('M-2.6 -15L-1 -11L-2.8 -2L-4.5 -3Z',ink,'none',0,.42)+P('M-1 -16L1 -12L2 -15M0 -11L.7 -3','none',ivory,.68,.82);
 r+=P('M-3 -11L2 -10.7','none',bark,1);
 r+=E(-.5,-18,2.3,2.9,'#c08855',1,bark,.44)+P('M-3 -18Q-4 -20 -3 -22L-3 -24L.5 -24L1 -21Q3 -21 2 -19L-1 -19L-1 -17Z',dark);
 if(pose)r+=P('M-1 -15Q1 -15 3 -13L7 -15L7 -10Q2 -8 -1 -9Z',col,ink,.44)+L(7,-14,9,-15,rice,.87);
 else r+=P('M-2 -15Q0 -16 1 -13L4 -12L3 -7L-1 -8Z',col,bark,.4)+L(3,-12,4,-12,rice,.83);
 return G(x,y,r,k*side,0,1,k);
}

function arch(x,y,k){
 let r=P('M-94 2Q-75 -3 -58 -12Q-4 -42 48 -18Q64 -10 96 2L96 11L53 12Q42 -11 29 11L23 11A25 24 0 0 0 -27 11H-34Q-44 -10 -56 11H-93Z','#9c7555',bark,1.8);
 r+=P('M-94 1Q-75 -3 -58 -12Q-4 -42 48 -18Q64 -10 96 2','none',ivory,3.8);
 r+=P('M-29 9A27 26 0 0 1 25 9','none',rice,3);
 r+=many(19,i=>G(-2,10,L(23,0,29,0,bark,.75),1,-180+10*i));
 r+=many(30,i=>{let a=-90+6*i,b=-25+Math.pow(Math.abs(a)*.012,1.55)*24;return B(a,b-5,1.1,6,rice)+L(a,b-5.9,a,b-4,ivory,1.8)});
 r+=P('M-91 -4Q0 -56 90 -4','none','#e8c999',1.35);
 r+=scholar(-15,-26,.71,'#f6d5a3',1,1)+scholar(-3,-26,.62,'#244e51',-1)+scholar(21,-23,.55,'#af3928',-1);
 return G(x,y,r,k);
}
function boat(x,y,k,c,sail=true) {
 let r=E(1,4,28,1.4,'#2c3333',.3)+P('M-26 -3Q-1 2 27 -3L21 3H-19Z',dark,bark,.8)+L(-20,1,20,1,rice,.66);
 r+=P('M-12 -1Q-12 -9 -7 -9H7Q11 -8 11 -1Z',c,bark,.6)+P('M-12 -2Q-12 -8 -7 -8Q-4 -7 -4 -1Z',ink)+L(3,-8,5,-1,ochre,.7);
 r+=scholar(15,-2,.45,'#704030',-1,1)+L(12,-7,26,3,ink,.65);
 if(sail) r+=L(-5,0,-5,-40,ink,1)+P('M-5 -36L12 -29 Q19 -20 15 -9L-5 -9Z',ivory,bark,.5)+many(5,i=>L(-5,-35+i*6,13+i*.54,-29+i*4.83,ochre,.55))+P('M-5 -40L-17 -39L-6 -36Z','#ae3624');
 return G(x,y,r,k);
}
function tree(x,y,k,p,angle=0,red=false){
 function twig(x,y,a,len,thick,depth) {
  const nx=x+len*Math.cos(a),ny=y+len*Math.sin(a);
  let r=P(`M${x} ${y} Q${(x+nx)/2+R(-4,4)} ${(y+ny)/2+R(-3,3)} ${nx} ${ny}`,'none',p[9],thick);
  if(depth>1)r+=L(x+1,y,nx+1,ny,p[11],thick*.14,.74);
  if(depth>0) {
   for(let j of [-1,1])r+=twig(nx,ny,a+R(.21,.87)*j,len*R(.56,.87),thick*.53,depth-1);
   if(depth>1)r+=twig(nx,ny,a+R(-.2,.2),len*.6,thick*.45,depth-1);
  }else{
   const cx=nx+R(-5,5),cy=ny+R(-2,2);
   r+=E(cx,cy,R(5,10),R(1.8,4),p[9],.85);
   for(let j=0;j<20;j++){
    let a=R(0,6.28),t=R(.2,1),dx=Math.cos(a)*t,dy=Math.sin(a)*t,l=R(2,5);
    let col=p[dy<-.45?(R()<.36?12:11):R()<.8?10:9];
    if(red)r+=G(cx+dx*8,cy+dy*6,P('M0 0Q1 -4 -2 -5Q-4 -2 0 0Z',col,'none',0,.9),R(.35,1.3),R(-120,120));
    else r+=P(`M${cx+dx*7} ${cy+dy*3} l${dx*l} ${-l}l${-dx*l+1.7} ${l}Z`,col,'none',0,R(.56,.96));
   }
  }
  return r;
 }
 return G(x,y,twig(0,0,-1.5,35,10,4),k,angle);
}
function bamboo(x,y,k,rot){
 let d='';
 for (let j=0;j<4;j++){
  let ay=-j*26,ax=j*(j-1)*1.4;
  d+=L(ax,ay,ax+j*2.8,ay-24,ink,3.3)+L(ax+.8,ay-1,ax+j*2.8+.8,ay-24,'#91a070',.75)+L(ax-1.6,ay,ax+1.4,ay,ochre,1);
  let dir=j%2?-1:1;
  if(j===0) continue;
  for(let a=0;a<2;a++){
   let dx=dir*(12+a*12),dy=-15-a*3;
   d+=P(`M${ax} ${ay}q${dx*.3} -12 ${dx} ${dy}`,'none',ink,.93);
   for(let i=0;i<7;i++)d+=G(ax+dx,ay+dy,P('M0 0Q-1 -8 2 -23Q6 -6 0 0Z',i%3===1?'#546749':'#192f2d',ink,.2),R(.57,1.2),dir*(i*24+12));
  }
 }
 return G(x,y,d,k,rot)
}
function book(x,y,k,z,clr,label=1){
 let r=P('M-36 0H31L38 -18H-27Z',clr,ink,1)+P('M-36 0L-35 5H31V0Z',u('paper'),bark,.51)+P('M31 5L38 -12V-18L31 0Z','#927141',bark,.5);
 r+=L(-35,4,30,4,bark,.4)+L(-32,1.7,30,1.7,bark,.33)+L(-31,3,31,3,ivory,.44);
 r+=P('M-35 -.4H30L37 -17','none','#90a192',.66)+L(-29,-.5,-22,-17,ivory,.75)+many(5,i=>L(-34+i*1.64,-1-i*3.4,-28+i*1.34,-1-i*3.4,ivory,.87));
 if(label) r+=P('M12 -5L16 -15H29L25 -5Z',rice)+many(4,i=>L(16+i*2.26,-7,18+i*2.2,-12,bark,.9));
 return G(x,y,r,k,z);
}
function tomes(x,y,k,z){
 return G(x,y,book(-1,1,1,-2,'#19454b')+book(2,-5,.94,3,'#913928')+book(-3,-11,1,-1,'#314653'),k,z)
}
function scroll(x,y,k,z){
 let r=P('M-31 1 L25 -3 L41 -39 L-16 -38Z',u('paper'),bark,.7);
 for(let j=0;j<12;j++){let tx=34-j*3.65;r+=many(j%3===1?7:11,i=>L(tx-i*.93,-35+i*2.48,tx-i*.93-R(-.5,1.3),-34+i*2.48,bark,R(.3,1.05),.78))}
 r+=P('M-18 -36L-11 -36L-26 0L-32 0Z',u('paper2'),bark,.57)+P('M22 -3L38 -39L43 -39L28 -3Z',u('paper2'),bark,.65);
 r+=E(-29,.3,3.7,2.8,rice,1,bark,.6)+E(25,-3,3.5,2.5,rice,1,bark,.5)+E(-29,0,1.7,1.4,bark)+E(25,-3,1.5,1.3,bark)+B(-17,-10,5,5,'#a34228');
 return G(x,y,r,k,z);
}
function mirror(x,y,k,z=0) {
 let r=P('M-15 27H15L21 30H-21Z',u('wood'),dark,1)+B(-6,17,12,10,bark)+P('M-22 7Q0 39 22 7L18 18Q0 31 -18 18Z',u('gilt'),bark,.8);
 r+=E(0,0,23,23,u('gilt'),1,bark,1.3)+E(0,0,20,20,u('brass'),1,'#94501e',2)+E(0,0,18.5,18.5,u('glint'),1,ivory,.65);
 r+=P('M-17 7 Q-13 17 1 18Q14 16 17 6L8 9L2 1L-3 5L-8 -2Z','#2a514b','none',.1,.65)+E(7,-6,3.7,3.7,ivory,.9);
 r+=P('M-17 -1Q-15 -14 -5 -15L-12 7ZM-9 11L-1 -16L2 -16Z','#fffddb','none',0,.44);
 r+=many(32,i=>G(0,0,E(0,-21.4,.54,.54,i%2?bark:ivory),1,i*11.25));
 return G(x,y,r,k,z)
}
function slips(x,y,k,z){
 let r='';
 for(let j=0;j<11;j++){
  let a=j*3.8-20;
  r+=B(a,-23+R(-1,1),3.85,46,j%2?'#c58a41':'#e1ae5b',1,.86)+L(a+.2,-22,a+.2,22,bark,.54)+L(a+1,-22,a+1,22,ivory,.38);
  r+=many(7,i=>L(a+1,-10+i*3.1,a+R(1.2,2.8),-9.1+i*3.1,bark,.78));
 }
 for(let a of [-15,14])r+=L(-20,a,21,a,'#641f18',2.6)+L(-20,a-.5,21,a-.5,'#f28248',.65);
 let face=B(-23,-23,11,47,u('paper2'),1,1)+E(-17.5,-22,5.7,2.7,'#d2a055',1,bark,.75)+E(-17.5,-22,2,1.3,bark);
 return G(x,y,r+face,k,z)
}
function lamp(x,y,k){
 return G(x,y,B(-5,-19,10,17,u('red'))+B(-12,3,24,4,u('wood'),1,2)+P('M-14 -2Q0 8 14 -2Z',u('gilt'),bark,.6)+L(-8,1,8,1,ivory,.5)+P('M0 -18 C-8 -23 0 -30 2 -36 C2 -28 10 -21 0 -18Z',u('fire'))+E(0,-22,1.5,2.7,'#fffdd1'),k);
}
function brush(x,y,k,z){
 return G(x,y,B(-1.9,-33,3.8,53,u('gilt'),1,1)+B(-2,14,4,6,ink)+B(-2,-33,4,3,ink)+P('M-2 20Q-4 25 1 32Q1 29 3 25Q4 22 2 20Z',ivory,bark,.47)+P('M-1 28L1 32L2 26Z',ink),k,z)
}
function yin(x,y,k,z=0){
 return G(x,y,E(0,0,23,23,u('gilt'),1,bark,1.1)+E(0,0,20,20,'#192f33')+P('M0 -20A20 20 0 0 1 0 20 A10 10 0 0 1 0 0A10 10 0 0 0 0 -20Z','#ffedc9')+E(0,-10,3.1,3.1,'#ffeac0')+E(0,10,3.1,3.1,'#153033'),k,z)
}

function scene(idx){
 const p=layers[idx],sx=[292,184,242][idx];
 state=781+idx;
 let r=B(0,0,512,132,u('sky'));
 r+=E(sx,30,24,24,'#fff1bd',.24)+E(sx,30,idx==1?17:11,idx==1?17:11,'#fff1cb',.95);
 for(let z=0;z<75;z++){
  let a=R(0,512),b=R(0,53);
  r+=P(`M${a} ${b}q32 ${R(-7,4)} 88 -1q-43 0 -88 1Z`,ivory,'none',0,R(.1,.4));
 }
 for(let j=0;j<3;j++){
  let far=[[0,60,139,58],[56,61,131,49],[130,65,128,39],[207,62,133,27],[284,66,105,42],[356,57,140,63],[430,63,96,36]],
      mid=[[-45,72,166,55],[34,74,148,34],[116,72,100,23],[238,71,180,39],[350,72,154,63],[444,74,121,45]],
      near=[[-54,81,149,54],[15,83,111,35],[280,77,192,22],[360,80,170,44]];
  let lx=[far,mid,near][j];
  if(idx===1) lx=lx.map(([x,y,w,h])=>[512-x-w,y,w,h]);
  if(idx===2) lx=lx.map(([x,y,w,h],i)=>[x+(j===1?-20:6),y,w,h*(x>260?1:.77)]);
  for(let a of lx)r+=ridge(...a,p[3+j],p[2],j>0);
  for(let z=0;z<36;z++) r+=E(R(0,512),R(52+j*8,72+j*4),R(7,75),R(.4,2.1),p[2],R(.1,.27));
 }
 r+=lake(p,sx)+grove(0,77,140,4,p)+grove(323,77,195,4,p);
 r+=many(8,i=>{let x=sx+R(-65,61),y=R(11,42);return G(x,y,P('M-4 -2Q-1 -1 0 1Q2 -2 5 -1Q1 0 0 3Q-2 0 -4 -2Z',ink),R(.38,.93),R(-28,24),.78)});
 if(idx===0){
  r+=E(306,77,48,2.5,p[6])+grove(269,76,74,4,p)+E(236,82,18,2,p[6])+grove(222,80,28,3,p)+tower(329,74,.44)+hall(290,77,.28)+G(236,81,roof(25,5),1);
  r+=P('M0 85L112 63L213 73L256 93L181 103L92 132H0Z',p[6])+grove(18,83,182,11,p)+tree(98,91,.72,p,-8);
  r+=hall(154,92,1.21)+hall(83,93,.54)+grove(31,103,102,9,p)+grove(195,94,55,8,p);
  r+=L(182,99,183,122,bark,2)+L(182,98,183,121,ivory,1)+many(7,i=>L(182.4,101+i*2,184.1,101+i*2,ink,.54));
  r+=P('M141 96 L169 95 L200 103 L153 107 L160 112 L185 127 L109 127 L146 108 L170 103Z','#c7ab77');
  r+=scholar(173,111,.79,'#893d2a',-1,1)+scholar(159,110,.72,'#e9d098')+scholar(135,117,.62,'#273c49');
  r+=boat(292,93,.43,'#af7542',false)+boat(266,81,.25,rice);
  r+=P('M0 118L95 113L154 126L210 132H0Z',p[9])+tree(38,131,1.35,p,15)+tree(4,92,1,p,41)+grove(0,127,109,10,p);
 }else if(idx===1){
  r+=E(280,77,31,2.6,p[6])+grove(258,76,46,4,p)+tower(92,75,.56)+hall(53,74,.56)+hall(281,77,.38)+grove(10,78,121,6,p);
  r+=arch(181,94,1)+P('M0 78L81 86L136 101L77 106L0 121Z','#493c2c')+grove(6,98,110,10,p);
  r+=P('M246 104L273 87L388 74L404 129Z',p[6])+grove(252,95,118,7,p)+tree(306,100,.72,p,0,true)+hall(281,94,.68);
  r+=boat(210,113,.53,'#a44326',false)+boat(236,84,.28,'#87401b',true);
  r+=P('M0 110L58 107L170 132H0Z',p[9])+tree(41,117,1.36,p,-5,true)+tree(31,95,1.24,p,37,true)+grove(0,123,69,11,p);
  r+=scholar(91,116,1.55,'#f6dcb2',1,1)+scholar(110,119,1.31,'#45565d',-1)+scholar(127,122,1.07,'#873827',-1,1);
  r+=many(39,()=>G(R(0,196),R(4,129),P('M-2 0Q0 -2 3 0Q0 1 -2 0Z',R()<.5?'#b3471c':gold),R(.41,1),R(-90,90)));
 }else{
  r+=E(316,77,52,2.6,p[6])+grove(271,77,80,4,p)+tower(316,74,.66)+hall(293,76,.35)+hall(128,75,.43)+grove(132,77,67,6,p);
  r+=boat(180,87,.98,'#b05a29')+boat(218,84,.55,'#8e452e')+boat(284,83,.38,rice)+boat(264,106,.7,'#53362c',false);
  r+=P('M0 110L86 85L190 96L221 105L193 114L147 107L93 111L152 132H0Z',p[6]);
  r+=P('M0 86L85 81L207 98L220 104L213 110L100 93L53 96L0 110Z','#aa8a5c',ink,.68);
  r+=many(20,i=>{let x=58+i*8,y=82+i*.95;return L(x,y,x-i*.4-1,y+7,p[9],2)+L(x+.8,y,x-i*.4,y+6,rice,.95)});
  r+=P('M58 82L210 100L217 104L74 89Z',rice)+grove(0,104,102,11,p)+tree(59,101,1.05,p,-7);
  r+=scholar(139,92,.75,'#922c24',1,1)+scholar(154,95,.73,'#2f4046',-1)+scholar(164,96,.65,'#dfcb9c',-1);
  r+=P('M0 108L91 106L203 132H0Z',p[9])+bamboo(-2,142,1.69,15)+bamboo(24,151,1.55,27);
 }
 // Foreground takes one quarter of the panorama, with a view through the rails.
 r+=P('M312 132L363 112L512 86V132Z',u('wood'),dark,1.2)+P('M354 111L512 84L512 95L346 120Z','#552d1c',ink,.7);
 r+=B(470,0,42,96,'#4e241b')+B(463,0,9,100,u('wood'))+B(459,0,4,100,ink)+B(472,0,2,97,'#c18646');
 for(let a=0;a<3;a++)r+=many(8,i=>P(`M${477+a*16} ${i*15} l7 -7 l7 7 l-7 7Z`,'#9b5331',dark,1.3));
 r+=P('M428 0H512V10H463Z',ink);
 r+=P('M282 132L356 96L512 96L512 132Z',u('wood'),dark,1.5)+L(357,97,512,97,gold,.96);
 for(let j=0;j<47;j++){let a=R(344,511),b=R(100,132);r+=L(a,b,a+R(6,84),b,R()<.5?ink:rice,R(.3,1.2),.25)}
 if(idx===0){
  r+=bamboo(462,100,.95,-16)+B(434,57,24,51,'#724029',1,3)+B(436,58,18,47,u('wood'))+L(434,62,458,62,gold,1);
  r+=tomes(409,101,1.13,1)+scroll(367,124,1.09,2)+brush(408,120,1.06,74)+yin(461,95,1.12,-13);
  r+=E(445,129,37,8,dark,.8)+E(445,127,32,6,'#4a4a42')+E(445,127,21,3.5,ink);
 }else if(idx===1){
  r+=P('M453 100Q433 82 446 72Q459 82 453 100Z',p[10])+L(452,100,439,44,p[9],1.7);
  for(let i=0;i<6;i++)r+=G(439,52,P('M0 0Q-9 -9 -3 -20Q6 -8 0 0Z',i%2?'#ebae96':'#ad463c','#832b25',.52),1,i*26-55);
  r+=tomes(447,106,1.18,-6)+mirror(382,72,1.54,-4)+scroll(419,131,.86,12)+brush(367,121,.77,70);
  r+=E(471,122,24,4,ink)+P('M450 108Q451 122 469 122Q481 122 487 108Z','#96aba1',ink,1)+E(468.5,108,18.5,4.8,rice,1,ivory,1)+E(468,108,14,3,'#843819');
  r+=P('M472 104Q463 97 472 87T473 69','none',ivory,1,.55);
 }else{
  r+=lamp(465,82,1.69)+tomes(414,95,1.06,-7);
  r+=P('M300 132L356 98L471 108L457 132Z',u('paper'),bark,1)+P('M325 132Q372 117 364 114T423 109M349 126Q398 120 416 125T450 120','none','#32737a',2.8);
  r+=many(43,()=>{let x=R(361,448),y=R(109,130);return P(`M${x} ${y}l2 -2l2 2`,'none',bark,.47,.79)});
  r+=B(404,111,6,6,'#993b23',.87)+slips(367,85,1.04,11)+brush(400,113,.93,63)+scroll(491,139,.95,-25);
 }
 return svg(512,132,r,p)
}
function medal(idx,frame=0){
 const field=['#155758','#a03925','#2e465b'][idx],accent=['#69b5a0','#e77343','#deb262'][idx];
 let r=E(0,1,28.5,28.5,dark,.8)+E(0,0,28,28,u('gilt'),1,'#2b1b10',1.2)+E(0,0,25.6,25.6,field,1,bark,.7)+E(0,0,22,22,u('black'),.76)+E(0,0,21,21,field,.57);
 r+=many(24,j=>G(0,0,j%3===0?P('M0 -26L2 -23L0 -21L-2 -23Z',ivory,bark,.42):E(0,-24,1,1,gold,1,bark,.45),1,j*15));
 r+=many(16,j=>G(0,0,L(0,-21,0,-14,accent,1,.44),1,j*22.5));
 if(idx===0)r+=yin(0,-.7,.87,22);
 else if(idx===1)r+=mirror(-.5,-3.2,.79);
 else r+=slips(1,-1,.75,12);
 if(frame===1){
  r=G(0,0,r,.70)+many(2,i=>G(0,0,P('M-25 3Q-24 -30 8 -24L6 -30L24 -17L3 -12L9 -18Q-13 -23 -25 3Z','#fff4b6',dark,1.96)+P('M-23 -3Q-15 -29 9 -21L9 -25L19 -18L9 -15L11 -19Q-11 -24 -23 -3Z',gold),1,i*180+22));
 }
 return r;
}
function card(idx) {
 return svg(59,63,G(29.5,31,P('M-8 18L-21 32L-12 29L-9 32L0 22L9 32L13 28L21 31L8 18Z',u('red'),bark,.98)+medal(idx)+P('M-4 -26L0 -30L4 -26L0 -23Z',ivory,bark,.61),.99))
}
const mapIcon=idx=>svg(76,38,G(19,18.7,medal(idx),.63)+G(57,18.7,medal(idx,1),.63));
// Legacy BGRA8, straight alpha, one layer, no premultiplication.
function dds(buf,w,h) {
 const out=Buffer.alloc(128+w*h*4);
 [0x20534444,124,0x100f,h,w,w*4,0,1, ...Array(11).fill(0),32,65,0,32,0xff0000,0xff00,0xff,0xff000000,0x1000,0,0,0,0].forEach((v,i)=>out.writeUInt32LE(v,4*i));
 for (let i=0;i<buf.length;i+=4){out[i+128]=buf[i+2];out[i+129]=buf[i+1];out[i+130]=buf[i];out[i+131]=buf[i+3]}
 return out
}
async function render(name,s,w,h,dest){
 const buf=await sharp(Buffer.from(s)).ensureAlpha().resize(w,h,{fit:'fill',kernel:'lanczos3'}).raw().toBuffer();
 if(w===512) {
  state=38413;
  for(let i=0;i<buf.length;i+=4){
   let x=i/4%w,y=Math.floor(i/4/w),t=R(-8,8)+R(-5,5)+.89*Math.sin(.65*x+.03*y);
   let v=1-.19*(Math.pow((x-246)/266,4)+.45*Math.pow((y-64)/68,4));
   for(let j=0;j<3;j++)buf[i+j]=Math.max(0,Math.min(255,Math.round(buf[i+j]*v+t)));
  }
 }
 save(dest,dds(buf,w,h));
 if(out){save(path.join(out,name+'.svg'),s);save(path.join(out,name+'.png'),await sharp(buf,{raw:{width:w,height:h,channels:4}}).png().toBuffer())}
 console.log(name,w,h)
}
(async()=>{
 for(const [i,k] of schools.entries()) {
  await render(k,scene(i),512,132,src('religion','event_pictures/lixue/'+k+'.dds'));
  await render('mission_'+k,card(i),59,63,src('missions','interface/missions/lixue_'+k+'.dds'));
  if(i) await render('center_'+k,mapIcon(i),76,38,src('religion','interface/lixue_center_'+k+'.dds'));
 }
})().catch(err=>{console.error(err);process.exitCode=1})
