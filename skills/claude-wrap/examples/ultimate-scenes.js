// Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)
// The "ultimate cut" scenes, as used in Nabih's own video. Canvas 2D + three.js, same helpers as template/story.html
// (bg, kicker, rise, slam, label, flyTile, draw3D, hide3D, lights, pr, eOut, eExpo, rnd, B = beat n of the song).
// Fill the data from posters/collect.py: data.json -> calendar (per day: [messages, swear words]) and ai (tokens per AI).
// The numbers and words below are Nabih's: replace them with the user's.

const MSGDAY = [/* messages per day from Jan 1, from data.json calendar */];
const SWWEEK = [/* swear words per week, from data.json calendar */];

// ---- inside init3D(), before G={...}: the year as a city (add `city, blds` to G, and hide G.city in hide3D)
  // the year as a city: GitHub-calendar grid (48 weeks x 7 days), one building per day, height = messages (idea: GitHub Skyline, WrapYourGit)
  const city=new T.Group();city.visible=false;sc.add(city);const gm=new T.MeshStandardMaterial({color:0x5c5850,roughness:0.85});
  const bm=new T.MeshStandardMaterial({color:0xF3EEE3,roughness:0.5,metalness:0.05}),hm=new T.MeshStandardMaterial({color:0xD97757,roughness:0.4,emissive:0x5a2010});
  const tiles2=new T.InstancedMesh(new T.BoxGeometry(0.78,0.08,0.78),gm,MSGDAY.length),mtx=new T.Matrix4();const top=Math.max(...MSGDAY),blds=[];
  MSGDAY.forEach((m,i)=>{const X=(i%7-3)*0.92,Z=22-Math.floor(i/7)*0.92;   // January near the camera, December far: an avenuemtx.makeTranslation(X,0,Z);tiles2.setMatrixAt(i,mtx);
    if(m>0){const h=0.2+Math.sqrt(m)*0.34;const b=new T.Mesh(new T.BoxGeometry(0.7,1,0.7),m===top?hm:bm);b.position.set(X,0,Z);b.userData={h,i};city.add(b);blds.push(b)}});
  // the ground: the year's calendar printed on one plane (empty days stay visible: that is the joke)
  const gc=document.createElement('canvas'),nw=Math.ceil(MSGDAY.length/7);gc.width=7*40;gc.height=nw*40;const gx=gc.getContext('2d');gx.fillStyle='#1f1e1c';gx.fillRect(0,0,gc.width,gc.height);
  MSGDAY.forEach((m,i)=>{gx.fillStyle=m?'#D97757':'#4a4740';gx.fillRect((i%7)*40+4,(nw-1-Math.floor(i/7))*40+4,32,32)});
  const gt=new T.CanvasTexture(gc);gt.colorSpace=T.SRGBColorSpace;gt.anisotropy=8;
  const ground=new T.Mesh(new T.PlaneGeometry(7*0.92,nw*0.92),new T.MeshBasicMaterial({map:gt,toneMapped:false}));ground.rotation.x=-Math.PI/2;ground.position.set(0,0.01,22-(nw-1)*0.92/2);city.add(ground);

// ---- the count-up on the hero number (replace the static slam of the tokens card)
{const v=8.2*eExpo(pr(lt,0,0.5));slam(v.toFixed(1).replace('.',',')+' Md',W/2,860,300,CR,0,lt,{d:0.3,stroke:16,strokeCol:INK,rot:-0.04,stretch:1,maxW:820})}   // the count-up

// ---- confetti on the call-to-action card, once the word is typed (then everything holds still)
  {const q=lt-1.35;if(q>0&&q<2.6){const r=rnd(77),cols=[CO,YE,GR,PU,BL,CR];for(let i=0;i<90;i++){const vx=(r()-0.5)*1500,vy=-900-r()*900,x0=W/2+(r()-0.5)*200,y0=880;
      const px=x0+vx*q,py=y0+vy*q+1900*q*q;if(py>H+40)continue;x.save();x.translate(px,py);x.rotate(q*(4+r()*8));x.fillStyle=cols[i%6];x.fillRect(-11,-6,22,12);x.restore()}}}   // confetti when WRAPPED is typed

// ---- the three scenes (podium, patience curve, city)
// v7 · THE ULTIMATE CUT: ideas from the best Wrappeds of every kind (Spotify, GitHub Unwrapped, GitHub Skyline, WrapYourGit, Chesswrap, Plex…)
// podium of the AIs (the top-X list, rank 1 in the middle): bars grow, the real tiles land on top
card(B(24),lt=>{
  bg(CR);checker(0,110,55,INK,CR,lt*250);
  kicker('Qui a tout mangé ?',INK,lt,330);rise('Mon podium',W/2,520,150,INK,0,lt,{d:0.3});
  const P=[['Codex',7,270,330,'codex'],['Claude',90,540,700,'claude'],['Antigravity',2,810,210,'antigravity']],base=1560;
  P.forEach(([n,pc,cx,hh,key],i)=>{const g=eOut(pr(lt,0.2+i*0.08,0.6)),h=hh*g;
    x.fillStyle=i===1?CO:INK;x.fillRect(cx-125,base-h,250,h);x.fillStyle=i===1?INK:CR;
    if(g>0.3){F(64,900,'expanded');x.textAlign='center';x.textBaseline='alphabetic';x.fillText(Math.round(pc*eOut(pr(lt,0.3,0.6)))+' %',cx,base-h+80)}
    label(n,cx,base+60,36,INK,CR,0,0.6+i*0.1,lt,{align:'center'})});
  if(G){hide3D();lights(lt);const T3=[[G.tiles.codex,270,330],[G.tiles.claude,540,700],[G.tiles.antigravity,810,210]];
    T3.forEach(([g,cx,hh],i)=>flyTile(g,cx,1560-hh-95,i===1?190:150,0.55+i*0.1,lt,{fy:8,roll:(i-1)*0.1}));draw3D()}
},{flash:CR});
// my patience in 2026: one line per week, flat… then the November crash (the Elo graph of Chesswrap, upside down)
card(B(35),lt=>{
  bg(CR);checker(H-330,90,45,INK,CR,lt*200);
  kicker('Ma patience en 2026',INK,lt,330);
  const X0=110,X1=970,Y0=560,Y1=1180,n=SWWEEK.length,mx=Math.max(...SWWEEK),p=eOut(pr(lt,0.1,1.3)),k=Math.max(1,Math.floor(p*(n-1)));
  x.strokeStyle=INK;x.lineWidth=4;x.beginPath();x.moveTo(X0,Y1+20);x.lineTo(X1,Y1+20);x.stroke();
  F(30,800,'normal');x.fillStyle=INK;x.textAlign='center';'JFMAMJJASOND'.split('').forEach((m,i)=>x.fillText(m,X0+(X1-X0)*(i+0.5)/12,Y1+66));
  x.strokeStyle=RE;x.lineWidth=16;x.lineJoin='round';x.lineCap='round';x.beginPath();
  for(let i=0;i<=k;i++){const X=X0+(X1-X0)*i/(n-1),Y=Y0+(Y1-Y0)*SWWEEK[i]/mx;i?x.lineTo(X,Y):x.moveTo(X,Y)}x.stroke();
  F(40,800,'normal');x.fillStyle=INK;x.textAlign='left';x.fillText('100 %',X0,Y0-30);
  if(p>0.93){slam('0 %',700,1080,130,RE,1.25,lt,{d:0.2,stroke:10,strokeCol:INK})}
  label('117 gros mots en 7 jours',W/2,1420,54,INK,CR,-0.02,1.55,lt,{align:'center'});
});
// the year as a city: one building per day, the camera flies to November, the tallest tower glows
card(B(86),lt=>{
  bg(INK);
  if(G){hide3D();const c=G.city;c.visible=true;lights(lt);
    const gr=t=>eOut(cl(t));G.blds.forEach(b=>{const s=gr((lt-0.15-b.userData.i*0.0025)/0.7)*b.userData.h;b.scale.y=Math.max(0.01,s);b.position.y=s/2+0.04});
    const p=eOut(pr(lt,0,3.4));G.cam.position.set(Math.sin(lt*0.5)*2.5,13-5*p,44-32*p);G.cam.lookAt(0,4.2,18-36*p);G.key.position.set(-6,14,10);
    draw3D();G.cam.position.set(0,0,20);G.cam.lookAt(0,0,0);G.key.position.set(-4,6,8)}
  kicker('Mon année : 1 jour = 1 immeuble',CO,lt,330);
  slam('Novembre',W/2,560,190,CR,1.2,lt,{d:0.25,stroke:14,strokeCol:INK});
  label('812 messages en un mois',W/2,720,54,CO,INK,0.02,1.45,lt,{align:'center'});
  if(lt<2.1)label('janvier → août : 1 seul message',W/2,1480,44,CR,INK,-0.02,0.35,lt,{align:'center'});
  else label('record : 5 nov., 124 messages',W/2,1480,44,CR,INK,-0.02,2.1,lt,{align:'center'});
});

