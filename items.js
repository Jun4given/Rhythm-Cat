/* Rhythm Cat: wearable items, colors and decorations (v3.6).
   Loaded before the game script. Every function draws with a canvas context `g` in the cat's
   own coordinates: feet at (0,0), y goes up as it gets more negative, S = the cat's size unit.
   Body: ellipse (0,-.95S) .9S x 1.02S. Head: circle (0,-2.25S) radius S. Eyes at (±.38S,-2.15S).
   `cc` is the chosen color ('#rrggbb'), or null for the item's own (base) color. */
'use strict';

/* ---------- colors ---------- */
const TINT={pink:'#ff4fa3',red:'#e8384f',orange:'#ff8c3a',yellow:'#ffd23f',green:'#36c97a',mint:'#7fe6c6',sky:'#45c3f0',
  blue:'#5468f0',purple:'#9b5cff',lilac:'#cbb0ff',white:'#f6f2ff',black:'#3a3352',gold:'#f5b81c',silver:'#cfd8e8',brown:'#a5703f'};
// Each colorable item: its own base color, then 5 more colors she can buy (6 in all).
const ITEMPAL={
  outfit:{cape:['#c2185b','sky purple green gold black'],hoodie:['#3fb6e0','pink purple green yellow black'],armor:['#cfd8e8','gold pink sky purple black'],
    wings:['#783cc8','pink sky green gold black'],tutu:['#ff86c0','purple sky mint yellow white'],overalls:['#4f7fd6','pink red green purple brown'],
    raincoat:['#ffd23f','red pink green sky purple'],pajamas:['#b9a4ff','pink sky mint yellow white'],gown:['#ff9ad5','sky lilac gold mint white'],
    hero:['#e8384f','blue purple green pink black'],sweater:['#d62f43','green blue white purple pink'],santa:['#d62f43','pink blue purple green gold'],
    elf:['#2fa35a','red blue purple pink gold']},
  shoes:{sneakers:['#45c3f0','pink red green yellow black'],rainboots:['#ffd23f','red pink green sky purple'],ballet:['#ffb3d1','red lilac sky white gold'],
    lightup:['#f6f2ff','pink sky purple black gold'],skates:['#9b5cff','pink sky mint red white'],snowboots:['#a5703f','red pink sky purple white']},
  hat:{bow:['#ff4fa3','red sky purple gold white'],headphones:['#ff4fa3','sky green purple gold black'],witch:['#8f4fff','pink green sky black red'],
    ninja:['#24203a','red blue green purple pink'],crown:['#ffd23f','silver pink sky purple green'],flowers:['#ff86c0','yellow sky purple white red'],
    bunnyears:['#ffffff','pink black brown lilac sky'],party:['#45c3f0','pink yellow green purple red'],tophat:['#2e2840','purple red pink sky white'],
    beanie:['#ff8c3a','pink sky green purple red'],tiara:['#cfd8e8','gold pink sky purple mint'],santahat:['#d62f43','green blue pink purple gold'],
    elfhat:['#2fa35a','red blue purple pink gold'],antlers:['#a5703f','gold silver pink white black']},
  glasses:{sunglasses:['#2e2840','pink red sky white gold'],round:['#a5703f','black gold pink sky purple'],heartglasses:['#ff4fa3','red purple sky gold black'],
    starglasses:['#ffd23f','pink sky purple green silver']},
  gear:{wand:['#ffd23f','pink sky purple green white'],mic:['#ff4fa3','sky gold purple green black'],sword:['#bfefff','pink gold purple green red'],
    guitar:['#ff4fa3','red sky gold purple black'],brush:['#45c3f0','pink yellow green purple red'],balloon:['#ff4fa3','red yellow green sky purple'],
    umbrella:['#9b5cff','pink sky yellow green red'],lollipop:['#ff4fa3','sky green yellow purple orange'],tambourine:['#e8384f','sky gold purple green pink'],
    candycane:['#e8384f','green sky purple pink gold'],bells:['#f5b81c','silver red green sky pink']}};
const TINTCATS=Object.keys(ITEMPAL);
const palOf=(cat,id)=>{const p=ITEMPAL[cat]&&ITEMPAL[cat][id];return p?['base',...p[1].split(' ')]:null;};
const colHexOf=(cat,id,ck)=>!ck||ck==='base'?ITEMPAL[cat][id][0]:TINT[ck];

/* ---------- small helpers ---------- */
function itRGB(h){const n=parseInt(h.slice(1),16);return[n>>16,n>>8&255,n&255];}
const _itSh=new Map();
function itShade(h,k){const key=h+k;let v=_itSh.get(key);if(v)return v;const[r,g,b]=itRGB(h),f=x=>Math.max(0,Math.min(255,Math.round(k<0?x*(1+k):x+(255-x)*k)));
  v='#'+[f(r),f(g),f(b)].map(x=>(x<16?'0':'')+x.toString(16)).join('');_itSh.set(key,v);return v;}
function itLum(h){const[r,g,b]=itRGB(h);return(.299*r+.587*g+.114*b)/255;}
function itRedish(h){const[r,g,b]=itRGB(h);return r>g*1.5&&r>b*1.3;}
function itEll(g,x,y,rx,ry,rot){g.beginPath();g.ellipse(x,y,rx,ry,rot||0,0,7);}
function itCirc(g,x,y,r){g.beginPath();g.arc(x,y,r,0,7);}
function itStar(g,x,y,s,pts){pts=pts||5;g.beginPath();for(let i=0;i<pts*2;i++){const a=-Math.PI/2+i*Math.PI/pts,r=i%2?s*.45:s;g.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r);}g.closePath();}
function itHeart(g,x,y,s){g.beginPath();g.moveTo(x,y+s*.9);g.bezierCurveTo(x-s*1.4,y,x-s*.8,y-s*1.1,x,y-s*.35);g.bezierCurveTo(x+s*.8,y-s*1.1,x+s*1.4,y,x,y+s*.9);}
function itSpark(g,x,y,s){g.beginPath();g.moveTo(x,y-s);g.quadraticCurveTo(x,y,x+s,y);g.quadraticCurveTo(x,y,x,y+s);g.quadraticCurveTo(x,y,x-s,y);g.quadraticCurveTo(x,y,x,y-s);g.closePath();}
function itRR(g,x,y,w,h,r){g.beginPath();if(g.roundRect)g.roundRect(x,y,w,h,r);else g.rect(x,y,w,h);}
function itBody(g,S){g.beginPath();g.ellipse(0,-.95*S,.9*S,1.02*S,0,0,7);}

/* ---------- decorations on clothes (drawn inside a clip) ---------- */
function itDeco(g,id,x0,y0,w,h,C,S,t){if(!id||id==='none')return;const light=itLum(C)>.72,step=.46*S;
  if(id==='stripes'){g.fillStyle=light?'rgba(90,40,130,.2)':'rgba(255,255,255,.42)';for(let y=y0+step*.3;y<y0+h;y+=step*.62)g.fillRect(x0,y,w,.12*S);return;}
  let row=0;
  for(let y=y0+step*.35;y<y0+h+step*.5;y+=step*.8,row++)for(let x=x0+(row%2?step*.5:0);x<x0+w+step*.5;x+=step){
    if(id==='stars'){g.fillStyle=light?'#ff4fa3':'#ffe14d';itStar(g,x,y,.13*S);g.fill();}
    else if(id==='hearts'){g.fillStyle=light?'#ff4fa3':'#ffffff';itHeart(g,x,y,.1*S);g.fill();}
    else if(id==='dots'){g.fillStyle=light?'rgba(255,79,163,.85)':'rgba(255,255,255,.88)';itCirc(g,x,y,.07*S);g.fill();}
    else if(id==='sparkles'){const k=.5+.5*Math.sin(t*4+x*.07+y*.05);g.fillStyle=light?'#b06bff':'#ffffff';itSpark(g,x,y,(.07+.08*k)*S);g.fill();}}}
// Fill the current path with color C, then the decoration clipped to it.
function itFill(g,C,deco,x,y,w,h,S,t){g.fillStyle=C;g.fill();if(deco&&deco!=='none'){g.save();g.clip();itDeco(g,deco,x,y,w,h,C,S,t);g.restore();}}

/* ---------- outfits ---------- */
function itCape(g,C,deco,S,t,short){const b=short?-.35:0;g.beginPath();g.moveTo(-.55*S,-1.6*S);g.quadraticCurveTo(-1.3*S,(-.4+b)*S,-1.15*S+Math.sin(t*3)*.1*S,b*S);
  g.lineTo(1.15*S+Math.sin(t*3+1)*.1*S,b*S);g.quadraticCurveTo(1.3*S,(-.4+b)*S,.55*S,-1.6*S);g.closePath();itFill(g,C,deco,-1.3*S,-1.6*S,2.6*S,1.6*S,S,t);}
function itOutfit(g,id,layer,S,t,cc,deco){if(!id||id==='none')return;const base=!cc,C=cc||ITEMPAL.outfit[id][0];
  if(layer==='back'){
    if(id==='wings'){const fl=Math.sin(t*4)*.12;g.save();g.globalAlpha=.92;[-1,1].forEach(s=>{g.save();g.translate(s*.5*S,-1.5*S);g.rotate(s*(.15+fl));g.fillStyle=C;g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(s*1.1*S,-1.2*S,s*1.9*S,-.9*S);
      g.quadraticCurveTo(s*1.6*S,-.5*S,s*1.75*S,-.2*S);g.quadraticCurveTo(s*1.35*S,-.25*S,s*1.4*S,.2*S);g.quadraticCurveTo(s*.9*S,0,s*.9*S,.45*S);g.quadraticCurveTo(s*.4*S,.2*S,0,.3*S);g.closePath();g.fill();
      g.strokeStyle='#ff86c0';g.lineWidth=.05*S;g.stroke();g.fillStyle='#ffd23f';itStar(g,s*1.2*S,-.6*S,.12*S);g.fill();g.fillStyle='#3fe0ff';itStar(g,s*.8*S,-.1*S,.08*S);g.fill();g.restore();});g.restore();}
    else if(id==='cape'){itCape(g,C,deco,S,t);g.fillStyle='#ffd23f';itCirc(g,0,-1.55*S,.12*S);g.fill();}
    else if(id==='hero')itCape(g,itShade(C,-.4),null,S,t);
    else if(id==='raincoat'){g.fillStyle=itShade(C,-.1);itEll(g,0,-2.12*S,1.14*S,1.0*S);g.fill();g.strokeStyle=itShade(C,-.3);g.lineWidth=.05*S;g.stroke();}
    else if(id==='santa'||id==='elf'){}
    return;}
  if(id==='armor'){g.fillStyle=C;g.strokeStyle=base?'#8a96ad':itShade(C,-.3);g.lineWidth=.05*S;g.beginPath();g.moveTo(-.62*S,-1.75*S);g.quadraticCurveTo(0,-1.95*S,.62*S,-1.75*S);g.lineTo(.5*S,-.6*S);g.quadraticCurveTo(0,-.35*S,-.5*S,-.6*S);g.closePath();
    itFill(g,C,deco,-.62*S,-1.95*S,1.24*S,1.6*S,S,t);g.stroke();g.fillStyle=cc===TINT.gold?'#fff6c8':'#ffd23f';itStar(g,0,-1.2*S,.22*S);g.fill();return;}
  g.save();itBody(g,S);g.clip();
  if(id==='hoodie'){g.beginPath();g.rect(-S,-1.9*S,2*S,1.75*S);itFill(g,C,deco,-S,-1.9*S,2*S,1.75*S,S,t);g.fillStyle=base?'#2b97c0':itShade(C,-.18);g.fillRect(-.42*S,-.85*S,.84*S,.4*S);
    g.strokeStyle='#fff';g.lineWidth=.05*S;g.beginPath();g.moveTo(-.12*S,-1.75*S);g.lineTo(-.15*S,-1.3*S);g.moveTo(.12*S,-1.75*S);g.lineTo(.15*S,-1.3*S);g.stroke();}
  else if(id==='tutu'){g.beginPath();g.rect(-S,-1.95*S,2*S,1.47*S);itFill(g,itShade(C,.5),deco,-S,-1.95*S,2*S,1.47*S,S,t);}
  else if(id==='overalls'){g.beginPath();g.rect(-.42*S,-1.2*S,.84*S,.62*S);g.rect(-S,-.64*S,2*S,.8*S);itFill(g,C,deco,-S,-1.2*S,2*S,1.36*S,S,t);
    g.strokeStyle=C;g.lineWidth=.14*S;g.beginPath();g.moveTo(-.34*S,-1.18*S);g.lineTo(-.62*S,-1.6*S);g.moveTo(.34*S,-1.18*S);g.lineTo(.62*S,-1.6*S);g.stroke();
    g.strokeStyle=itShade(C,-.3);g.lineWidth=.035*S;g.setLineDash([.06*S,.05*S]);g.strokeRect(-.22*S,-1.06*S,.44*S,.3*S);g.beginPath();g.moveTo(-S,-.62*S);g.lineTo(S,-.62*S);g.stroke();g.setLineDash([]);
    g.fillStyle='#ffd23f';[-1,1].forEach(s=>{itCirc(g,s*.3*S,-1.1*S,.065*S);g.fill();});}
  else if(id==='raincoat'){g.beginPath();g.rect(-S,-1.95*S,2*S,2.1*S);itFill(g,C,deco,-S,-1.95*S,2*S,2.1*S,S,t);g.strokeStyle=itShade(C,-.3);g.lineWidth=.05*S;g.beginPath();g.moveTo(0,-1.3*S);g.lineTo(0,.1*S);
    g.moveTo(-.72*S,-.5*S);g.lineTo(-.36*S,-.5*S);g.moveTo(.36*S,-.5*S);g.lineTo(.72*S,-.5*S);g.stroke();g.fillStyle=itLum(C)>.6?'#6b4a2a':'#fff3d6';[-1.0,-.66,-.32].forEach(y=>{itRR(g,.07*S,y*S,.2*S,.08*S,.04*S);g.fill();});}
  else if(id==='pajamas'){g.beginPath();g.rect(-S,-1.95*S,2*S,2.1*S);itFill(g,C,deco,-S,-1.95*S,2*S,2.1*S,S,t);g.fillStyle=itShade(C,.4);g.fillRect(-S,-.22*S,2*S,.32*S);
    g.fillStyle='#fff';[-1.05,-.72,-.4].forEach(y=>{itCirc(g,0,y*S,.06*S);g.fill();});g.fillStyle='rgba(255,255,255,.75)';itStar(g,-.45*S,-.95*S,.1*S);g.fill();itStar(g,.5*S,-.55*S,.08*S);g.fill();}
  else if(id==='gown'){g.beginPath();g.rect(-S,-1.95*S,2*S,1.33*S);itFill(g,C,deco,-S,-1.95*S,2*S,1.33*S,S,t);}
  else if(id==='hero'){g.beginPath();g.rect(-S,-1.95*S,2*S,2.1*S);itFill(g,C,deco,-S,-1.95*S,2*S,2.1*S,S,t);g.fillStyle='#ffd23f';g.fillRect(-S,-.5*S,2*S,.14*S);}
  else if(id==='sweater'){g.beginPath();g.rect(-S,-1.95*S,2*S,2.1*S);itFill(g,C,deco,-S,-1.95*S,2*S,2.1*S,S,t);const D=itShade(C,-.28),W2=itLum(C)>.8?'#d62f43':'#ffffff';
    g.fillStyle=D;g.fillRect(-S,-1.02*S,2*S,.34*S);g.strokeStyle=W2;g.lineWidth=.05*S;g.beginPath();for(let i=0;i<=10;i++)g.lineTo(-S+i*.2*S,(i%2?-.93:-.77)*S);g.stroke();
    g.fillStyle=W2;for(let i=0;i<10;i++){itCirc(g,-.9*S+i*.2*S,-1.12*S,.035*S);g.fill();itCirc(g,-.9*S+i*.2*S,-.58*S,.035*S);g.fill();}
    g.fillStyle=D;g.fillRect(-S,-.24*S,2*S,.34*S);g.strokeStyle='rgba(255,255,255,.3)';g.lineWidth=.03*S;g.beginPath();for(let x=-S;x<S;x+=.12*S){g.moveTo(x,-.22*S);g.lineTo(x,.1*S);}g.stroke();}
  else if(id==='santa'){g.beginPath();g.rect(-S,-1.95*S,2*S,2.1*S);itFill(g,C,deco,-S,-1.95*S,2*S,2.1*S,S,t);g.fillStyle='#fff';g.fillRect(-.12*S,-1.4*S,.24*S,1.4*S);
    for(let x=-.9;x<=.9;x+=.2){itCirc(g,x*S,-.06*S,.13*S);g.fill();}g.fillStyle='#2b1d2e';g.fillRect(-S,-.62*S,2*S,.17*S);g.strokeStyle='#ffd23f';g.lineWidth=.05*S;g.strokeRect(-.15*S,-.66*S,.3*S,.25*S);}
  else if(id==='elf'){g.beginPath();g.moveTo(-S,-1.95*S);g.lineTo(S,-1.95*S);g.lineTo(S,-.3*S);for(let i=0;i<=8;i++)g.lineTo(S-i*.25*S,(i%2?-.1:-.3)*S);g.closePath();itFill(g,C,deco,-S,-1.95*S,2*S,1.85*S,S,t);
    g.fillStyle='#2b1d2e';g.fillRect(-S,-.66*S,2*S,.16*S);g.strokeStyle='#ffd23f';g.lineWidth=.05*S;g.strokeRect(-.14*S,-.7*S,.28*S,.24*S);
    g.fillStyle=itRedish(C)?'#2fa35a':'#e8384f';g.beginPath();g.moveTo(-.9*S,-1.32*S);for(let i=0;i<=8;i++)g.lineTo(-.9*S+i*.225*S,(i%2?-1.05:-1.32)*S);g.lineTo(.9*S,-1.6*S);g.lineTo(-.9*S,-1.6*S);g.closePath();g.fill();
    g.fillStyle='#ffd23f';for(let i=1;i<8;i+=2){itCirc(g,-.9*S+i*.225*S,-1.03*S,.05*S);g.fill();}}
  g.restore();
  if(id==='tutu'){g.fillStyle=itShade(C,.25);itEll(g,0,-.44*S,1.24*S,.26*S);g.fill();g.fillStyle=C;for(let i=0;i<=8;i++){const a=Math.PI*(i/8),x=Math.cos(a)*1.12*S,y=-.4*S+Math.sin(a)*.2*S;itCirc(g,x,y,.14*S);g.fill();}
    itEll(g,0,-.42*S,1.1*S,.18*S);g.fill();g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=.03*S;g.beginPath();g.ellipse(0,-.47*S,1.0*S,.14*S,0,Math.PI*1.05,Math.PI*1.95);g.stroke();}
  else if(id==='gown'){g.beginPath();g.moveTo(-.64*S,-.68*S);g.quadraticCurveTo(-1.02*S,-.3*S,-1.3*S,.04*S);g.lineTo(1.3*S,.04*S);g.quadraticCurveTo(1.02*S,-.3*S,.64*S,-.68*S);g.closePath();
    itFill(g,C,deco,-1.3*S,-.7*S,2.6*S,.76*S,S,t);g.fillStyle=itShade(C,.45);for(let x=-1.18;x<=1.19;x+=.236){itCirc(g,x*S,.04*S,.12*S);g.fill();}
    g.fillStyle=itShade(C,-.2);g.fillRect(-.66*S,-.74*S,1.32*S,.12*S);g.fillStyle='#fff';itSpark(g,-.5*S,-.3*S,.09*S);g.fill();itSpark(g,.55*S,-.18*S,.07*S);g.fill();
    g.fillStyle=itShade(C,.3);[-1,1].forEach(s=>{itEll(g,s*.74*S,-1.12*S,.22*S,.17*S);g.fill();});}
  else if(id==='hero'){g.fillStyle='#fff';itCirc(g,0,-.92*S,.27*S);g.fill();g.fillStyle=C;itStar(g,0,-.9*S,.2*S);g.fill();g.strokeStyle='#ffd23f';g.lineWidth=.05*S;itCirc(g,0,-.92*S,.27*S);g.stroke();}}

/* ---------- shoes (one foot; x = foot center, s = -1 left, 1 right) ---------- */
const IT_LIGHT=['#ff4fa3','#ffd23f','#3fe0ff','#7dff8a','#a66bff'];
function itShoe(g,id,x,s,S,t,cc){const C=cc||ITEMPAL.shoes[id][0],O=itShade(C,-.38),y=-.02*S;g.lineWidth=.04*S;g.strokeStyle=O;
  if(id==='sneakers'||id==='lightup'){g.fillStyle=C;itEll(g,x+s*.03*S,y,.3*S,.17*S);g.fill();g.save();g.clip();
    g.fillStyle=id==='lightup'?IT_LIGHT[Math.floor(t*5+(s>0?2:0))%IT_LIGHT.length]:'#ffffff';g.fillRect(x-.4*S,y+.06*S,.8*S,.2*S);g.restore();itEll(g,x+s*.03*S,y,.3*S,.17*S);g.stroke();
    g.strokeStyle=itLum(C)>.8?'#a66bff':'#fff';g.lineWidth=.035*S;g.beginPath();g.moveTo(x-s*.12*S,y-.1*S);g.lineTo(x+s*.02*S,y-.13*S);g.moveTo(x-s*.08*S,y-.04*S);g.lineTo(x+s*.06*S,y-.07*S);g.stroke();
    if(id==='lightup'){g.save();g.globalCompositeOperation='lighter';g.globalAlpha=.35+.25*Math.sin(t*10);g.fillStyle=IT_LIGHT[Math.floor(t*5+(s>0?2:0))%IT_LIGHT.length];itEll(g,x,y+.1*S,.36*S,.1*S);g.fill();g.restore();}}
  else if(id==='rainboots'||id==='snowboots'||id==='skates'){const top=id==='skates'?-.4:-.48;g.fillStyle=C;itRR(g,x-.17*S,(y/S+top)*S,.34*S,(-top)*S,.08*S);g.fill();g.stroke();
    itEll(g,x+s*.06*S,y,.28*S,.15*S);g.fill();g.stroke();g.fillStyle='rgba(255,255,255,.45)';g.fillRect(x-.1*S,(y/S+top+.08)*S,.05*S,(-top-.2)*S);
    if(id==='snowboots'){g.fillStyle='#fff';for(let k=-1;k<=1;k++){itCirc(g,x+k*.12*S,(y/S+top)*S,.1*S);g.fill();}g.fillStyle='#4a3a5a';g.fillRect(x-.25*S,y+.09*S,.55*S,.05*S);}
    if(id==='skates'){g.fillStyle='#5a5470';g.fillRect(x-.27*S,y+.08*S,.54*S,.06*S);g.fillStyle='#ffd23f';[-.15,.15].forEach(k=>{itCirc(g,x+k*S,y+.19*S,.085*S);g.fill();});g.fillStyle='#ff4fa3';itCirc(g,x+s*.3*S,y+.1*S,.05*S);g.fill();
      g.strokeStyle='#fff';g.lineWidth=.03*S;g.beginPath();for(let k=0;k<3;k++){g.moveTo(x-.08*S,y-(.12+k*.09)*S);g.lineTo(x+.08*S,y-(.12+k*.09)*S);}g.stroke();}
    if(id==='rainboots'){g.fillStyle=itShade(C,-.18);g.fillRect(x-.19*S,(y/S+top)*S,.38*S,.08*S);}}
  else if(id==='ballet'){g.strokeStyle=C;g.lineWidth=.035*S;g.beginPath();g.moveTo(x-.12*S,y-.05*S);g.lineTo(x+.1*S,y-.38*S);g.moveTo(x+.12*S,y-.05*S);g.lineTo(x-.1*S,y-.38*S);g.stroke();
    g.fillStyle=C;itEll(g,x+s*.03*S,y,.28*S,.15*S);g.fill();g.strokeStyle=O;g.lineWidth=.03*S;g.stroke();g.fillStyle=itShade(C,-.15);itEll(g,x,y-.07*S,.13*S,.05*S);g.fill();
    g.fillStyle=itShade(C,-.25);itCirc(g,x,y-.1*S,.05*S);g.fill();}}

/* ---------- hats ---------- */
function itHat(g,id,layer,S,t,cc){if(!id||id==='none'||id==='ninja')return;const base=!cc,C=cc||ITEMPAL.hat[id][0];
  if(layer==='back'){if(id==='headphones'){g.strokeStyle='#2b2b3a';g.lineWidth=.16*S;g.beginPath();g.arc(0,-2.3*S,1.08*S,Math.PI*1.08,Math.PI*1.92);g.stroke();}return;}
  if(id==='headphones'){[-1,1].forEach(s=>{g.fillStyle=C;itEll(g,s*1.02*S,-2.2*S,.2*S,.32*S);g.fill();g.fillStyle='#2b2b3a';itEll(g,s*1.1*S,-2.2*S,.1*S,.22*S);g.fill();});}
  else if(id==='bow'){g.fillStyle=C;g.strokeStyle='#fff';g.lineWidth=.04*S;g.save();g.translate(.55*S,-3.25*S);g.rotate(.25);g.beginPath();g.moveTo(0,0);g.lineTo(-.45*S,-.3*S);g.lineTo(-.45*S,.3*S);g.closePath();g.fill();g.stroke();
    g.beginPath();g.moveTo(0,0);g.lineTo(.45*S,-.3*S);g.lineTo(.45*S,.3*S);g.closePath();g.fill();g.stroke();itCirc(g,0,0,.12*S);g.fill();g.restore();}
  else if(id==='crown'){g.fillStyle=C;g.strokeStyle=base?'#ffb800':itShade(C,-.2);g.lineWidth=.04*S;g.beginPath();g.moveTo(-.45*S,-3.15*S);g.lineTo(-.5*S,-3.75*S);g.lineTo(-.22*S,-3.45*S);g.lineTo(0,-3.9*S);g.lineTo(.22*S,-3.45*S);g.lineTo(.5*S,-3.75*S);g.lineTo(.45*S,-3.15*S);g.closePath();g.fill();g.stroke();
    g.fillStyle=itRedish(C)||C===TINT.pink?'#3fe0ff':'#ff4fa3';itCirc(g,0,-3.3*S,.08*S);g.fill();}
  else if(id==='witch'){g.fillStyle=base?'#6b2fd6':itShade(C,-.22);itEll(g,0,-3.05*S,1.15*S,.22*S);g.fill();g.fillStyle=C;g.beginPath();g.moveTo(-.6*S,-3.1*S);g.quadraticCurveTo(-.2*S,-3.9*S,.35*S,-4.4*S);g.quadraticCurveTo(.3*S,-3.8*S,.6*S,-3.1*S);g.closePath();g.fill();
    g.fillStyle='#ffd23f';itStar(g,0,-3.4*S,.15*S);g.fill();}
  else if(id==='flowers'){for(let i=0;i<7;i++){const a=Math.PI*(1.12+i*.126),x=Math.cos(a)*.97*S,y=-2.25*S+Math.sin(a)*.97*S;
      g.fillStyle='#3cae6a';itEll(g,x+.1*S,y+.04*S,.1*S,.05*S,a);g.fill();g.fillStyle=i%2?C:itShade(C,.45);for(let p=0;p<5;p++){const b=p/5*Math.PI*2+i;itCirc(g,x+Math.cos(b)*.1*S,y+Math.sin(b)*.1*S,.085*S);g.fill();}
      g.fillStyle='#ffd23f';itCirc(g,x,y,.06*S);g.fill();}}
  else if(id==='bunnyears'){g.strokeStyle=itShade(C,-.35);g.lineWidth=.07*S;g.beginPath();g.arc(0,-2.25*S,1.0*S,Math.PI*1.15,Math.PI*1.85);g.stroke();
    [-1,1].forEach(s=>{g.save();g.translate(s*.42*S,-3.05*S);g.rotate(s*.22+Math.sin(t*2+s)*.04);g.fillStyle=C;itEll(g,0,-.62*S,.22*S,.66*S);g.fill();g.strokeStyle=itShade(C,-.3);g.lineWidth=.04*S;g.stroke();
      g.fillStyle='#ffb3d1';itEll(g,0,-.6*S,.11*S,.48*S);g.fill();g.restore();});}
  else if(id==='party'){g.save();g.translate(.08*S,-3.02*S);g.rotate(.12);g.fillStyle=C;g.beginPath();g.moveTo(-.4*S,0);g.lineTo(0,-1.15*S);g.lineTo(.4*S,0);g.closePath();g.fill();g.save();g.clip();
    g.fillStyle=itLum(C)>.75?'#ff4fa3':'#fff';for(let k=0;k<4;k++){itCirc(g,(k%2?.12:-.12)*S,-(.2+k*.24)*S,.06*S);g.fill();}g.strokeStyle='rgba(255,255,255,.5)';g.lineWidth=.06*S;g.beginPath();g.moveTo(-.4*S,-.05*S);g.lineTo(.4*S,-.05*S);g.stroke();g.restore();
    g.fillStyle='#ffd23f';itCirc(g,0,-1.18*S,.16*S);g.fill();g.restore();}
  else if(id==='tophat'){const B=itLum(C)>.75?'#ff4fa3':itRedish(C)?'#ffd23f':'#ff4fa3';g.fillStyle=itShade(C,-.12);itEll(g,0,-3.1*S,.85*S,.17*S);g.fill();g.fillStyle=C;itRR(g,-.5*S,-4.1*S,1*S,1.02*S,.06*S);g.fill();
    g.fillStyle=B;g.fillRect(-.5*S,-3.38*S,1*S,.2*S);g.fillStyle='rgba(255,255,255,.18)';g.fillRect(-.38*S,-4.02*S,.1*S,.6*S);g.fillStyle=itShade(C,.15);itEll(g,0,-4.1*S,.5*S,.08*S);g.fill();}
  else if(id==='beanie'){g.fillStyle=C;g.beginPath();g.ellipse(0,-2.72*S,1.03*S,.82*S,0,Math.PI,0);g.closePath();g.fill();[-1,1].forEach(s=>{g.beginPath();g.moveTo(s*.98*S,-3.0*S);g.lineTo(s*.86*S,-3.72*S);g.lineTo(s*.4*S,-3.4*S);g.closePath();g.fill();});
    g.fillStyle=itShade(C,-.18);itRR(g,-1.04*S,-2.86*S,2.08*S,.3*S,.12*S);g.fill();g.strokeStyle=itShade(C,-.35);g.lineWidth=.03*S;g.beginPath();for(let x=-.92;x<=.93;x+=.14){g.moveTo(x*S,-2.83*S);g.lineTo(x*S,-2.6*S);}g.stroke();
    g.fillStyle='#ffb3d1';[-1,1].forEach(s=>{g.beginPath();g.moveTo(s*.82*S,-3.12*S);g.lineTo(s*.8*S,-3.52*S);g.lineTo(s*.5*S,-3.32*S);g.closePath();g.fill();});}
  else if(id==='tiara'){g.fillStyle=C;g.strokeStyle=itShade(C,-.3);g.lineWidth=.035*S;g.beginPath();g.moveTo(-.6*S,-3.05*S);g.quadraticCurveTo(0,-3.25*S,.6*S,-3.05*S);g.lineTo(.42*S,-3.3*S);g.lineTo(.22*S,-3.25*S);
    g.lineTo(0,-3.62*S);g.lineTo(-.22*S,-3.25*S);g.lineTo(-.42*S,-3.3*S);g.closePath();g.fill();g.stroke();g.fillStyle='#ff4fa3';itHeart(g,0,-3.33*S,.09*S);g.fill();g.fillStyle='#3fe0ff';[-1,1].forEach(s=>{itCirc(g,s*.36*S,-3.18*S,.045*S);g.fill();});
    g.fillStyle='#fff';itSpark(g,.12*S,-3.55*S,.07*S*(1+Math.sin(t*6)*.4));g.fill();}
  else if(id==='santahat'){g.fillStyle=C;g.beginPath();g.moveTo(-.92*S,-2.95*S);g.quadraticCurveTo(-.4*S,-4.0*S,.55*S,-3.95*S);g.quadraticCurveTo(1.15*S,-3.85*S,1.32*S,-3.05*S);g.lineTo(.95*S,-3.0*S);g.closePath();g.fill();
    g.fillStyle='#fff';itRR(g,-1.02*S,-3.14*S,2.04*S,.34*S,.17*S);g.fill();itCirc(g,1.34*S,-2.98*S,.2*S);g.fill();}
  else if(id==='elfhat'){g.fillStyle=C;g.beginPath();g.moveTo(-.8*S,-2.98*S);g.quadraticCurveTo(-.2*S,-3.6*S,.45*S,-4.35*S);g.quadraticCurveTo(.75*S,-4.5*S,.85*S,-4.25*S);g.quadraticCurveTo(.45*S,-3.7*S,.8*S,-2.98*S);g.closePath();g.fill();
    g.fillStyle=itRedish(C)?'#2fa35a':'#e8384f';g.beginPath();g.moveTo(-.88*S,-3.08*S);for(let i=0;i<=8;i++)g.lineTo(-.88*S+i*.22*S,(i%2?-2.84:-3.08)*S);g.lineTo(.88*S,-3.22*S);g.lineTo(-.88*S,-3.22*S);g.closePath();g.fill();
    g.fillStyle='#ffd23f';itCirc(g,.88*S,-4.22*S,.12*S);g.fill();g.fillStyle='#b88a00';itCirc(g,.88*S,-4.17*S,.04*S);g.fill();}
  else if(id==='antlers'){g.strokeStyle=C;g.lineCap='round';[-1,1].forEach(s=>{g.lineWidth=.13*S;g.beginPath();g.moveTo(s*.45*S,-3.0*S);g.quadraticCurveTo(s*.55*S,-3.6*S,s*.95*S,-4.05*S);g.stroke();
      g.lineWidth=.1*S;g.beginPath();g.moveTo(s*.55*S,-3.45*S);g.lineTo(s*.25*S,-3.8*S);g.moveTo(s*.75*S,-3.8*S);g.lineTo(s*.62*S,-4.15*S);g.moveTo(s*.72*S,-3.62*S);g.lineTo(s*1.1*S,-3.62*S);g.stroke();});
    g.fillStyle='#2fa35a';[-1,1].forEach(s=>{itEll(g,s*.16*S,-3.18*S,.14*S,.07*S,s*.5);g.fill();});g.fillStyle='#e8384f';itCirc(g,0,-3.2*S,.07*S);g.fill();}}

/* ---------- glasses ---------- */
function itGlasses(g,id,S,t,cc){if(!id||id==='none')return;const C=cc||ITEMPAL.glasses[id][0],y=-2.15*S;g.lineCap='round';g.lineJoin='round';
  g.strokeStyle=C;g.lineWidth=.06*S;g.beginPath();g.moveTo(-.16*S,y-.04*S);g.quadraticCurveTo(0,y-.12*S,.16*S,y-.04*S);g.moveTo(-.64*S,y-.05*S);g.lineTo(-.95*S,y-.12*S);g.moveTo(.64*S,y-.05*S);g.lineTo(.95*S,y-.12*S);g.stroke();
  [-1,1].forEach(s=>{const x=s*.38*S;
    if(id==='sunglasses'){itRR(g,x-.27*S,y-.2*S,.54*S,.36*S,.14*S);g.fillStyle='#1c1a2e';g.fill();g.lineWidth=.06*S;g.stroke();g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=.04*S;g.beginPath();g.moveTo(x-.14*S,y-.06*S);g.lineTo(x-.04*S,y-.14*S);g.stroke();g.strokeStyle=C;}
    else if(id==='round'){itCirc(g,x,y,.26*S);g.fillStyle='rgba(200,235,255,.22)';g.fill();g.lineWidth=.06*S;g.stroke();}
    else if(id==='heartglasses'){itHeart(g,x,y+.02*S,.24*S);g.fillStyle=C;g.globalAlpha=.45;g.fill();g.globalAlpha=1;g.lineWidth=.06*S;g.stroke();}
    else if(id==='starglasses'){itStar(g,x,y,.33*S);g.fillStyle=C;g.globalAlpha=.42;g.fill();g.globalAlpha=1;g.strokeStyle=itShade(C,-.15);g.lineWidth=.06*S;g.stroke();g.strokeStyle=C;}});}

/* ---------- gear (held at the paw: x,y; items reach upward) ---------- */
function itGear(g,id,x,y,S,t,cc){if(!id||id==='none')return;const base=!cc,C=cc||(ITEMPAL.gear[id]||['#ffd23f'])[0];
  if(id==='wand'){g.strokeStyle='#c98a00';g.lineWidth=.1*S;g.beginPath();g.moveTo(x,y+.05*S);g.lineTo(x,y-.7*S);g.stroke();g.fillStyle=C;itStar(g,x,y-.85*S,.28*S);g.fill();g.fillStyle='rgba(255,255,255,.8)';itStar(g,x+.35*S,y-1.15*S,.07*S*(1+Math.sin(t*8)*.5));g.fill();}
  else if(id==='mic'){g.fillStyle='#4b4a66';g.fillRect(x-.06*S,y-.55*S,.12*S,.55*S);g.fillStyle=C;itCirc(g,x,y-.7*S,.2*S);g.fill();g.strokeStyle='rgba(255,255,255,.6)';g.lineWidth=.03*S;itCirc(g,x,y-.7*S,.13*S);g.stroke();}
  else if(id==='sword'){if(base){const gr=g.createLinearGradient(x,y,x,y-1.3*S);gr.addColorStop(0,'#bfefff');gr.addColorStop(1,'#ffffff');g.fillStyle=gr;}else g.fillStyle=C;
    g.beginPath();g.moveTo(x-.1*S,y-.15*S);g.lineTo(x-.1*S,y-1.2*S);g.lineTo(x,y-1.4*S);g.lineTo(x+.1*S,y-1.2*S);g.lineTo(x+.1*S,y-.15*S);g.closePath();g.fill();
    if(!base){g.fillStyle='rgba(255,255,255,.55)';g.fillRect(x-.02*S,y-1.15*S,.04*S,.95*S);}g.fillStyle='#ffd23f';g.fillRect(x-.28*S,y-.2*S,.56*S,.1*S);g.fillStyle='#ff4fa3';itStar(g,x+.25*S,y-1.1*S,.08*S*(1+Math.sin(t*9)*.5));g.fill();}
  else if(id==='guitar'){g.save();g.translate(x,y);g.rotate(-.5);g.fillStyle='#8a5a3a';g.fillRect(-.05*S,-1.25*S,.1*S,1.0*S);g.fillStyle='#5a3a22';itRR(g,-.09*S,-1.42*S,.18*S,.22*S,.04*S);g.fill();
    g.fillStyle=C;itCirc(g,0,-.12*S,.3*S);g.fill();itCirc(g,0,-.42*S,.22*S);g.fill();g.fillStyle='#2b1d2e';itCirc(g,0,-.3*S,.08*S);g.fill();g.fillStyle='#5a3a22';g.fillRect(-.12*S,-.04*S,.24*S,.05*S);
    g.strokeStyle='rgba(255,255,255,.7)';g.lineWidth=.012*S;g.beginPath();g.moveTo(-.025*S,-1.3*S);g.lineTo(-.025*S,-.02*S);g.moveTo(.025*S,-1.3*S);g.lineTo(.025*S,-.02*S);g.stroke();g.restore();}
  else if(id==='brush'){g.fillStyle='#b5793e';g.fillRect(x-.05*S,y-.65*S,.1*S,.75*S);g.fillStyle='#cfd8e8';g.fillRect(x-.07*S,y-.8*S,.14*S,.17*S);g.fillStyle=C;g.beginPath();g.moveTo(x-.08*S,y-.8*S);g.quadraticCurveTo(x-.14*S,y-1.05*S,x,y-1.25*S);
    g.quadraticCurveTo(x+.14*S,y-1.05*S,x+.08*S,y-.8*S);g.closePath();g.fill();itCirc(g,x+.16*S,y-.95*S+((t*1.5)%1)*.5*S,.04*S);g.fill();}
  else if(id==='balloon'){const bx=x+.28*S+Math.sin(t*1.6)*.05*S,by=y-1.75*S+Math.sin(t*2.1)*.05*S;g.strokeStyle='rgba(255,255,255,.8)';g.lineWidth=.025*S;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+.25*S,y-.6*S,bx,by+.45*S);g.stroke();
    g.fillStyle=C;itEll(g,bx,by,.36*S,.44*S);g.fill();g.beginPath();g.moveTo(bx,by+.42*S);g.lineTo(bx-.06*S,by+.52*S);g.lineTo(bx+.06*S,by+.52*S);g.closePath();g.fill();g.fillStyle='rgba(255,255,255,.55)';itEll(g,bx-.13*S,by-.16*S,.07*S,.12*S,-.4);g.fill();}
  else if(id==='umbrella'){const ux=x,uy=y-1.45*S;g.strokeStyle='#5a5470';g.lineWidth=.06*S;g.beginPath();g.moveTo(x,y+.08*S);g.lineTo(ux,uy);g.stroke();g.beginPath();g.arc(x-.09*S,y+.08*S,.09*S,0,Math.PI);g.stroke();
    g.fillStyle=C;g.beginPath();g.arc(ux,uy,.9*S,Math.PI,0);for(let i=0;i<5;i++){const x1=ux+.9*S-(i+1)*.36*S;g.quadraticCurveTo(x1+.18*S,uy-.12*S,x1,uy);}g.closePath();g.fill();
    g.fillStyle=itShade(C,-.18);g.beginPath();g.moveTo(ux,uy-.9*S);g.quadraticCurveTo(ux-.32*S,uy-.5*S,ux-.36*S,uy);g.quadraticCurveTo(ux-.18*S,uy-.12*S,ux,uy);g.quadraticCurveTo(ux+.18*S,uy-.12*S,ux+.36*S,uy);g.quadraticCurveTo(ux+.32*S,uy-.5*S,ux,uy-.9*S);g.fill();
    g.fillStyle='#ffd23f';itCirc(g,ux,uy-.92*S,.06*S);g.fill();}
  else if(id==='lollipop'){g.strokeStyle='#fff';g.lineWidth=.07*S;g.beginPath();g.moveTo(x,y+.05*S);g.lineTo(x,y-.6*S);g.stroke();g.fillStyle='#fff';itCirc(g,x,y-.95*S,.38*S);g.fill();
    g.strokeStyle=C;g.lineWidth=.1*S;g.beginPath();for(let a=0;a<12.5;a+=.25){const r=a*.028*S;g.lineTo(x+Math.cos(a+t*2)*r,y-.95*S+Math.sin(a+t*2)*r);}g.stroke();}
  else if(id==='tambourine'){const ty=y-.42*S;g.fillStyle='#fff3e0';itCirc(g,x,ty,.4*S);g.fill();g.strokeStyle=C;g.lineWidth=.12*S;g.stroke();g.fillStyle='#ffd23f';
    for(let i=0;i<6;i++){const a=i/6*Math.PI*2+Math.sin(t*12)*.05;itEll(g,x+Math.cos(a)*.4*S,ty+Math.sin(a)*.4*S,.08*S,.05*S,a);g.fill();}g.fillStyle=itShade(C,.4);itStar(g,x,ty,.14*S);g.fill();}
  else if(id==='candycane'){g.lineCap='round';g.lineWidth=.16*S;g.strokeStyle='#fff';g.beginPath();g.moveTo(x,y+.15*S);g.lineTo(x,y-1.15*S);g.arc(x+.25*S,y-1.15*S,.25*S,Math.PI,0);g.lineTo(x+.5*S,y-1.0*S);g.stroke();
    g.strokeStyle=C;g.setLineDash([.1*S,.1*S]);g.stroke();g.setLineDash([]);g.lineCap='butt';}
  else if(id==='bells'){g.strokeStyle='#b5793e';g.lineWidth=.08*S;g.beginPath();g.moveTo(x,y+.05*S);g.lineTo(x,y-.35*S);g.stroke();g.fillStyle='#e8384f';itEll(g,x-.1*S,y-.4*S,.12*S,.07*S,.5);g.fill();itEll(g,x+.1*S,y-.4*S,.12*S,.07*S,-.5);g.fill();
    [[-.2,-.62],[.2,-.62],[0,-.82]].forEach(([dx,dy],i)=>{const bx=x+dx*S+Math.sin(t*10+i)*.02*S,by=y+dy*S;g.fillStyle=C;itCirc(g,bx,by,.15*S);g.fill();g.fillStyle=itShade(C,-.35);g.fillRect(bx-.1*S,by+.02*S,.2*S,.025*S);itCirc(g,bx,by+.08*S,.035*S);g.fill();
      g.fillStyle='rgba(255,255,255,.6)';itCirc(g,bx-.05*S,by-.05*S,.035*S);g.fill();});}}

/* ---------- tap-effect shapes ---------- */
function itShape(g,p,x,y,s){
  if(p==='b'){g.lineWidth=Math.max(1,s*.22);g.strokeStyle=g.fillStyle;itCirc(g,x,y,s);g.stroke();itCirc(g,x-s*.35,y-s*.35,s*.22);g.fill();}
  else if(p==='n'){itEll(g,x,y,s*.55,s*.42,-.3);g.fill();g.fillRect(x+s*.38,y-s*1.5,s*.18,s*1.5);g.beginPath();g.moveTo(x+s*.56,y-s*1.5);g.quadraticCurveTo(x+s*1.1,y-s*1.2,x+s*.9,y-s*.8);g.lineTo(x+s*.56,y-s*1.15);g.fill();}
  else if(p==='w'){for(let i=0;i<5;i++){const a=i*1.2566;itCirc(g,x+Math.cos(a)*s*.55,y+Math.sin(a)*s*.55,s*.42);g.fill();}}
  else if(p==='r'){g.fillRect(x-s*.5,y-s*.25,s,s*.5);}
  else if(p==='y'){itEll(g,x-s*.45,y-s*.2,s*.5,s*.36,-.5);g.fill();itEll(g,x+s*.45,y-s*.2,s*.5,s*.36,.5);g.fill();itEll(g,x-s*.35,y+s*.3,s*.32,s*.24,.4);g.fill();itEll(g,x+s*.35,y+s*.3,s*.32,s*.24,-.4);g.fill();}
  else if(p==='k'){g.lineWidth=Math.max(1,s*.2);g.strokeStyle=g.fillStyle;g.beginPath();for(let i=0;i<3;i++){const a=i*1.0472,dx=Math.cos(a)*s,dy=Math.sin(a)*s;g.moveTo(x-dx,y-dy);g.lineTo(x+dx,y+dy);}g.stroke();}}
// Particle shape and color for each tap effect (k = particle number, ln = lane color).
const IT_FX={bubbles:['b',['#bff3ff','#ffffff','#9fd8ff']],notes:['n',null],flowers:['w',['#ff86c0','#ffd23f','#ffffff','#c39bff']],
  confetti:['r',null],butterflies:['y',['#ff86c0','#7fe6ff','#ffe066','#c39bff']],snow:['k',['#ffffff','#d8f2ff','#bfe6ff']]};

/* ---------- pets ---------- */
function itPet(g,id,S,t){
  const el=(X,Y,rx,ry,col,rot)=>{g.fillStyle=col;g.beginPath();g.ellipse(X,Y,rx,ry,rot||0,0,7);g.fill();};
  const eyes=(y0,sp,r,col)=>{[-1,1].forEach(s=>{el(s*sp,y0,r*.8,r,col||'#2b1840');g.fillStyle='#fff';itCirc(g,s*sp+r*.28,y0-r*.35,r*.33);g.fill();});};
  const blush=(y0,sp,r)=>{[-1,1].forEach(s=>el(s*sp,y0,r,r,'rgba(255,120,170,.5)'));};
  const smile=(y0,r,col)=>{g.strokeStyle=col||'#2b1840';g.lineWidth=r*.4;[-1,1].forEach(s=>{g.beginPath();g.arc(s*r,y0,r,0,Math.PI);g.stroke();});};
  if(id==='hamster'){const F='#f2b36b',W='#fff3e0';[-1,1].forEach(s=>{el(s*.38*S,-1.62*S,.16*S,.16*S,F);el(s*.38*S,-1.62*S,.08*S,.08*S,'#ffb3d1');});
    el(0,-.6*S,.72*S,.6*S,F);el(0,-.46*S,.44*S,.38*S,W);el(0,-1.22*S,.58*S,.5*S,F);[-1,1].forEach(s=>el(s*.36*S,-1.06*S,.24*S,.19*S,W));
    eyes(-1.3*S,.21*S,.085*S);el(0,-1.14*S,.06*S,.045*S,'#ff7fb0');smile(-1.07*S,.05*S);blush(-1.1*S,.42*S,.07*S);[-1,1].forEach(s=>el(s*.25*S,-.06*S,.15*S,.08*S,'#ffcfa0'));}
  else if(id==='kitten'){const F='#c9c3d9',D='#9a92b0';g.strokeStyle=F;g.lineWidth=.16*S;g.beginPath();g.moveTo(.4*S,-.4*S);g.quadraticCurveTo(1.0*S,-.5*S,.85*S,-1.1*S+Math.sin(t*3)*.1*S);g.stroke();
    el(0,-.55*S,.55*S,.5*S,F);el(0,-.45*S,.3*S,.32*S,'#fff');[-1,1].forEach(s=>{g.fillStyle=F;g.beginPath();g.moveTo(s*.52*S,-1.45*S);g.lineTo(s*.48*S,-2.0*S);g.lineTo(s*.12*S,-1.72*S);g.closePath();g.fill();
      g.fillStyle='#ffb3d1';g.beginPath();g.moveTo(s*.44*S,-1.55*S);g.lineTo(s*.43*S,-1.86*S);g.lineTo(s*.22*S,-1.7*S);g.closePath();g.fill();});
    el(0,-1.32*S,.56*S,.48*S,F);g.strokeStyle=D;g.lineWidth=.06*S;g.beginPath();[-.15,0,.15].forEach(x=>{g.moveTo(x*S,-1.78*S);g.lineTo(x*S,-1.6*S);});g.stroke();
    eyes(-1.34*S,.22*S,.1*S,'#3a7a3a');el(0,-1.2*S,.06*S,.045*S,'#ff7fb0');smile(-1.14*S,.05*S);blush(-1.18*S,.38*S,.07*S);[-1,1].forEach(s=>el(s*.22*S,-.06*S,.15*S,.08*S,'#fff'));}
  else if(id==='penguin'){const B='#2e2a40';[-1,1].forEach(s=>el(s*.56*S,-.75*S,.13*S,.36*S,B,s*.35+Math.sin(t*6)*s*.12));el(0,-.82*S,.58*S,.8*S,B);el(0,-.7*S,.4*S,.62*S,'#fff');
    el(0,-1.22*S,.4*S,.28*S,'#fff');eyes(-1.25*S,.17*S,.08*S);g.fillStyle='#ffa53a';g.beginPath();g.moveTo(-.1*S,-1.12*S);g.lineTo(.1*S,-1.12*S);g.lineTo(0,-.98*S);g.closePath();g.fill();blush(-1.08*S,.28*S,.06*S);
    [-1,1].forEach(s=>el(s*.2*S,-.04*S,.17*S,.08*S,'#ffa53a'));}
  else if(id==='fox'){const F='#ff8a3c';g.save();g.translate(.55*S,-.55*S);g.rotate(-.7+Math.sin(t*3)*.15);el(.3*S,0,.42*S,.2*S,F);el(.6*S,0,.16*S,.13*S,'#fff');g.restore();
    el(0,-.55*S,.55*S,.5*S,F);el(0,-.45*S,.3*S,.3*S,'#fff');[-1,1].forEach(s=>{g.fillStyle=F;g.beginPath();g.moveTo(s*.55*S,-1.4*S);g.lineTo(s*.5*S,-2.08*S);g.lineTo(s*.12*S,-1.72*S);g.closePath();g.fill();
      g.fillStyle='#3a2a3a';g.beginPath();g.moveTo(s*.52*S,-1.86*S);g.lineTo(s*.5*S,-2.08*S);g.lineTo(s*.34*S,-1.94*S);g.closePath();g.fill();});
    el(0,-1.3*S,.56*S,.46*S,F);[-1,1].forEach(s=>el(s*.24*S,-1.12*S,.24*S,.16*S,'#fff'));eyes(-1.36*S,.22*S,.09*S);el(0,-1.13*S,.08*S,.06*S,'#2b1840');smile(-1.05*S,.05*S);[-1,1].forEach(s=>el(s*.24*S,-.06*S,.15*S,.08*S,'#3a2a3a'));}
  else if(id==='turtle'){[-1,1].forEach(s=>el(s*.5*S,-.12*S,.17*S,.12*S,'#9ee07a'));el(0,-.62*S,.74*S,.52*S,'#3cae6a');g.strokeStyle='#7fd18f';g.lineWidth=.05*S;g.beginPath();g.ellipse(0,-.66*S,.42*S,.3*S,0,0,7);
    g.moveTo(-.42*S,-.66*S);g.lineTo(-.72*S,-.66*S);g.moveTo(.42*S,-.66*S);g.lineTo(.72*S,-.66*S);g.moveTo(0,-.96*S);g.lineTo(0,-1.1*S);g.moveTo(-.25*S,-.4*S);g.lineTo(-.4*S,-.2*S);g.moveTo(.25*S,-.4*S);g.lineTo(.4*S,-.2*S);g.stroke();
    el(0,-1.15*S,.34*S,.3*S,'#9ee07a');eyes(-1.2*S,.14*S,.075*S);smile(-1.06*S,.045*S);blush(-1.08*S,.24*S,.055*S);}
  else if(id==='axolotl'){const P='#ffb3d6';el(.62*S,-.42*S,.36*S,.15*S,'#ffd3e8',-.3);el(0,-.5*S,.62*S,.42*S,P);[-1,1].forEach(s=>{[0,1,2].forEach(k=>el(s*(.56+k*.03)*S,-(1.05+k*.2)*S,.2*S,.07*S,'#ff6fae',s*(-.5+k*.5)));});
    el(0,-1.12*S,.6*S,.44*S,P);eyes(-1.18*S,.3*S,.075*S);g.strokeStyle='#2b1840';g.lineWidth=.035*S;g.beginPath();g.arc(0,-1.1*S,.2*S,.2*Math.PI,.8*Math.PI);g.stroke();blush(-1.04*S,.42*S,.07*S);
    [-1,1].forEach(s=>el(s*.3*S,-.08*S,.15*S,.08*S,'#ff9fca'));}
  else if(id==='reindeer'){const F='#a5703f';g.strokeStyle='#e0c08a';g.lineCap='round';[-1,1].forEach(s=>{g.lineWidth=.08*S;g.beginPath();g.moveTo(s*.22*S,-1.68*S);g.lineTo(s*.42*S,-2.22*S);g.moveTo(s*.32*S,-1.95*S);g.lineTo(s*.58*S,-2.02*S);g.moveTo(s*.38*S,-2.1*S);g.lineTo(s*.26*S,-2.32*S);g.stroke();});
    el(0,-.55*S,.6*S,.5*S,F);el(0,-.45*S,.32*S,.3*S,'#e8c9a0');[-1,1].forEach(s=>el(s*.5*S,-1.5*S,.16*S,.08*S,F,s*-.4));el(0,-1.32*S,.5*S,.45*S,F);el(0,-1.14*S,.3*S,.2*S,'#e8c9a0');
    eyes(-1.42*S,.2*S,.085*S);g.save();g.globalAlpha=.4+.3*Math.sin(t*4);el(0,-1.24*S,.2*S,.17*S,'#ff6b6b');g.restore();el(0,-1.24*S,.11*S,.09*S,'#ff3b3b');smile(-1.08*S,.045*S);[-1,1].forEach(s=>el(s*.25*S,-.06*S,.15*S,.08*S,'#5a3a22'));}
  else if(id==='snowman'){g.strokeStyle='#8a5a3a';g.lineWidth=.06*S;g.beginPath();g.moveTo(-.5*S,-.75*S);g.lineTo(-.95*S,-1.1*S);g.moveTo(.5*S,-.75*S);g.lineTo(.95*S,-1.1*S);g.stroke();
    el(0,-.52*S,.6*S,.52*S,'#ffffff');g.strokeStyle='#bfe0ff';g.lineWidth=.04*S;g.stroke();el(0,-1.32*S,.46*S,.42*S,'#ffffff');g.stroke();
    g.fillStyle='#2b1840';[-.62,-.38].forEach(y=>{itCirc(g,0,y*S,.05*S);g.fill();});eyes(-1.4*S,.16*S,.06*S);g.fillStyle='#ff8c3a';g.beginPath();g.moveTo(0,-1.3*S);g.lineTo(.36*S,-1.24*S);g.lineTo(0,-1.2*S);g.closePath();g.fill();
    g.fillStyle='#2b1840';for(let i=-2;i<=2;i++){itCirc(g,i*.08*S,-1.1*S+Math.abs(i)*-.02*S,.025*S);g.fill();}g.fillStyle='#e8384f';itRR(g,-.42*S,-.98*S,.84*S,.13*S,.06*S);g.fill();itRR(g,.15*S,-.95*S,.13*S,.32*S,.05*S);g.fill();
    g.fillStyle='#2e2840';g.fillRect(-.3*S,-1.74*S,.6*S,.06*S);itRR(g,-.2*S,-2.05*S,.4*S,.33*S,.04*S);g.fill();g.fillStyle='#e8384f';g.fillRect(-.2*S,-1.8*S,.4*S,.06*S);}}

/* ---------- stages (song backgrounds) ---------- */
function itStage(x,w,h,name,r){let g;const k=Math.max(.15,h/800);const sky=(a,b,c)=>{g=x.createLinearGradient(0,0,0,h);g.addColorStop(0,a);g.addColorStop(.55,b);g.addColorStop(1,c);x.fillStyle=g;x.fillRect(0,0,w,h);};
  if(name==='beach'){sky('#ff9fbf','#ffc996','#ffe3a8');g=x.createRadialGradient(w*.72,h*.5,0,w*.72,h*.5,h*.35);g.addColorStop(0,'rgba(255,240,170,.9)');g.addColorStop(1,'rgba(255,240,170,0)');x.fillStyle=g;x.fillRect(0,0,w,h);
    x.fillStyle='#fff1b0';x.beginPath();x.arc(w*.72,h*.52,h*.12,Math.PI,0);x.fill();x.fillStyle='#3a8fd6';x.fillRect(0,h*.52,w,h*.2);x.strokeStyle='rgba(255,255,255,.6)';x.lineWidth=3*k;
    for(let i=0;i<9;i++){const yy=h*(.56+i%3*.05),xx=r()*w;x.beginPath();x.moveTo(xx,yy);x.quadraticCurveTo(xx+20*k,yy-6*k,xx+40*k,yy);x.stroke();}
    x.fillStyle='#ffe2a8';x.beginPath();x.moveTo(0,h*.72);x.quadraticCurveTo(w*.5,h*.66,w,h*.74);x.lineTo(w,h);x.lineTo(0,h);x.fill();x.fillStyle='rgba(255,255,255,.7)';x.fillRect(0,h*.7,w,4*k);
    [[.12,.86],[.9,.82]].forEach(([px,py],k)=>{const bx=w*px,by=h*py,th=h*.42;x.strokeStyle='#8a5a3a';x.lineWidth=h*.025;x.beginPath();x.moveTo(bx,by);x.quadraticCurveTo(bx+(k?-1:1)*h*.05,by-th*.5,bx+(k?-1:1)*h*.02,by-th);x.stroke();
      x.fillStyle='#2fa35a';for(let i=0;i<6;i++){const a=-Math.PI*.95+i*Math.PI*.38;x.beginPath();x.ellipse(bx+(k?-1:1)*h*.02+Math.cos(a)*h*.09,by-th+Math.sin(a)*h*.05+h*.02,h*.1,h*.025,a,0,7);x.fill();}});
    x.fillStyle='#ff4fa3';x.beginPath();x.arc(w*.3,h*.86,h*.035,0,7);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(w*.3,h*.86,h*.035,0,Math.PI*.6);x.lineTo(w*.3,h*.86);x.fill();}
  else if(name==='sea'){sky('#0f6fae','#0a3f80','#061e4a');x.fillStyle='rgba(255,255,255,.07)';for(let i=0;i<6;i++){const cx=w*(.1+i*.17);x.beginPath();x.moveTo(cx-15*k,0);x.lineTo(cx+15*k,0);x.lineTo(cx+90*k,h);x.lineTo(cx-60*k,h);x.fill();}
    x.strokeStyle='rgba(200,240,255,.5)';x.lineWidth=2*k;for(let i=0;i<40;i++){x.beginPath();x.arc(r()*w,r()*h*.8,(2+r()*6)*k,0,7);x.stroke();}
    x.fillStyle='#e8c98a';x.beginPath();x.moveTo(0,h*.88);for(let i=0;i<=12;i++)x.lineTo(i/12*w,h*(.88+Math.sin(i*1.7)*.015));x.lineTo(w,h);x.lineTo(0,h);x.fill();
    for(let i=0;i<14;i++){const bx=r()*w,th=h*(.15+r()*.25);x.strokeStyle=r()<.5?'#2fa35a':'#4fc27a';x.lineWidth=8*k;x.beginPath();x.moveTo(bx,h*.9);for(let j=1;j<=6;j++)x.lineTo(bx+Math.sin(j*1.3+i)*10*k,h*.9-th*j/6);x.stroke();}
    ['#ff7fb0','#ffb347','#ff5f6d'].forEach((cl,j)=>{const cx=w*(.2+j*.3),cy=h*.88;x.fillStyle=cl;for(let i=0;i<5;i++){x.beginPath();x.arc(cx+(i-2)*12*k,cy-(12-Math.abs(i-2)*-6-(i%2)*14)*k,12*k,0,7);x.fill();}});
    for(let i=0;i<7;i++){const fx=r()*w,fy=h*(.15+r()*.55),s=(10+r()*14)*k;x.fillStyle=['#ffd23f','#ff86c0','#7fe6ff','#ff8c3a'][i%4];x.beginPath();x.ellipse(fx,fy,s,s*.6,0,0,7);x.fill();x.beginPath();x.moveTo(fx+s*.8,fy);x.lineTo(fx+s*1.5,fy-s*.5);x.lineTo(fx+s*1.5,fy+s*.5);x.fill();x.fillStyle='#22093d';x.beginPath();x.arc(fx-s*.5,fy-s*.1,s*.12,0,7);x.fill();}}
  else if(name==='clouds'){sky('#9fd8ff','#ffd3ec','#fff2c8');const cx=w*.5,cy=h*.95;['#ff5f6d','#ffa53a','#ffe066','#6fe08a','#5fc3ff','#a66bff'].forEach((cl,i)=>{x.strokeStyle=cl;x.lineWidth=h*.045;x.globalAlpha=.75;x.beginPath();x.arc(cx,cy,h*(.72-i*.045),Math.PI,0);x.stroke();});x.globalAlpha=1;
    for(let i=0;i<10;i++){const px=r()*w,py=h*(.15+r()*.8),s=(24+r()*40)*k;x.fillStyle='rgba(255,255,255,.92)';[[0,0,1],[.9,.15,.75],[-.9,.15,.7],[.4,-.45,.75],[-.4,-.35,.6]].forEach(([a,b,k])=>{x.beginPath();x.arc(px+a*s,py+b*s,s*k*.75,0,7);x.fill();});}
    x.fillStyle='#fff';for(let i=0;i<24;i++){const px=r()*w,py=r()*h*.7,s=(3+r()*5)*k;x.beginPath();x.moveTo(px,py-s);x.quadraticCurveTo(px,py,px+s,py);x.quadraticCurveTo(px,py,px,py+s);x.quadraticCurveTo(px,py,px-s,py);x.quadraticCurveTo(px,py,px,py-s);x.fill();}}
  else if(name==='snowy'){sky('#0b1a46','#24346e','#5a6aa6');for(let i=0;i<120;i++){x.fillStyle=`rgba(255,255,255,${.3+r()*.6})`;x.beginPath();x.arc(r()*w,r()*h*.6,r()*1.5+.3,0,7);x.fill();}
    x.fillStyle='#fff8dc';x.beginPath();x.arc(w*.15,h*.16,h*.06,0,7);x.fill();
    x.fillStyle='#dfe8ff';x.beginPath();x.moveTo(0,h*.72);for(let i=0;i<=10;i++)x.lineTo(i/10*w,h*(.7-Math.sin(i*.9)*.04));x.lineTo(w,h);x.lineTo(0,h);x.fill();
    for(let i=0;i<7;i++){const hx=w*(.08+i*.14)+r()*20,hy=h*(.72+r()*.04),hw=h*(.1+r()*.04),hh=hw*.75;x.fillStyle=['#c2185b','#5a6ad6','#2fa35a','#ff8c3a'][i%4];x.fillRect(hx,hy-hh,hw,hh);
      x.fillStyle='#fff';x.beginPath();x.moveTo(hx-hw*.15,hy-hh);x.lineTo(hx+hw/2,hy-hh-hw*.5);x.lineTo(hx+hw*1.15,hy-hh);x.fill();x.fillStyle='#ffd86b';x.fillRect(hx+hw*.2,hy-hh*.7,hw*.22,hh*.3);x.fillRect(hx+hw*.58,hy-hh*.7,hw*.22,hh*.3);}
    for(let i=0;i<6;i++){const tx=r()*w,ty=h*(.86+r()*.08),s=h*(.1+r()*.05);x.fillStyle='#1f6b48';for(let j=0;j<3;j++){x.beginPath();x.moveTo(tx-s*(.5-j*.12),ty-j*s*.35);x.lineTo(tx,ty-s*.6-j*s*.35);x.lineTo(tx+s*(.5-j*.12),ty-j*s*.35);x.fill();}
      for(let j=0;j<6;j++){x.fillStyle=['#ff4fa3','#ffd23f','#7fe6ff'][j%3];x.beginPath();x.arc(tx+(r()-.5)*s*.6,ty-r()*s*.9,2.5*k,0,7);x.fill();}}
    x.fillStyle='rgba(255,255,255,.85)';for(let i=0;i<90;i++){x.beginPath();x.arc(r()*w,r()*h,(r()*2.2+.6)*Math.max(.5,k),0,7);x.fill();}}}
