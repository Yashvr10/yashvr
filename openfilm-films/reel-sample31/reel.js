// Sample (1 min, 16:9) of video 31 "Why Failure Is a Privilege" in the reel-maker look: the first 16 narration lines
// (Yash Voice) and the owner's clips for scenes 1-10, each clip a rounded card with depth, a huge word behind it,
// the small words appearing as they are heard. Palette: cream, ink, red.
const INK='#171413',CR='#f4ede2',RED='#e3212b',END=lineEnd(16)+1.2;
const GC={g0:'#f6f0e6',g1:'#e0d4c0'},GD={g0:'#3a3331',g1:'#161312'},GR={g0:'#e8362c',g1:'#b3141b'},GK={g0:'#262221',g1:'#0e0c0c'};
const cam=(t0,t1,dx=0)=>[[t0-.1,dx,30,1.12,0],[t0+1.3,0,0,1,0],[t1,-dx*.3,-10,1.04,0]];
const cut=n=>L[n]-.3;                                        // a scene starts .3 s before its first word
// vid(clip, frames, {x,y,w,t,...}): the owner's clip as a card; its frames play in step with the reel (30 a second)
// seq(folder, frames, ext, fps, loop, {x,y,w,t,...}): a run of picture files played in step with the reel
const seq=(dir,n,ext,fps,loop,o)=>{const T={w:1280,h:720},fr=[];
  for(let i=1;i<=n;i++){const im=new Image();fr.push(im);jobs.push(new Promise(r=>{im.onload=r;im.onerror=r;im.src=`${dir}/f${String(i).padStart(4,'0')}.${ext}`}))}
  late.push(()=>Object.assign(T,mk(fr[0])));let last=-1;const t0=o.t,f0=o.fn;
  return put(T,{...o,fn:(t,q)=>{let f=Math.max(0,Math.floor((t-t0+.3)*fps));f=loop&&n>1?(f%(2*n-2)<n?f%(2*n-2):2*n-2-f%(2*n-2)):Math.min(n-1,f);if(f!==last){last=f;upd(T,fr[f])}f0&&f0(t,q)}})};
// vid: the owner's clip as a rounded card with a shadow (30 frames a second)
const vid=(k,n,o)=>seq(`clips/${k}`,n,'jpg',30,0,{rad:34,sh:.5,sx:-30,sy:44,sb:60,drift:0,z:.12,ord:10,d:.6,pop:.9,...o});
// ground: the owner's paper/grid backgrounds instead of a flat colour (15 frames a second, played back and forth)
const BGN={paper:1,gridw:120,gridd:120,topo:120,wavy:76};
const BGA={wavy:.38,topo:.5};   // line patterns dimmed so white words stay readable on them
const ground=(k,a)=>seq(`bg/${k}`,BGN[k],'jpg',15,1,{x:960,y:540,w:2300,rot:0,t:a-.05,d:.01,pop:1,sh:0,drift:0,z:-.6,ord:0,al:BGA[k]??1});
// effect: a green-screen effect from the owner's kit (transparent PNG frames)
const effect=(k,n,fps,loop,o)=>seq(`fx/${k}`,n,'png',fps,loop,{sh:0,drift:0,d:.15,pop:1,ord:30,z:0,...o});
const big=(words,o)=>text(words,{cls:'i',fs:360,ord:4,z:-.3,d:.7,...o});

// ---- 1  "In 2008, a woman stood in front of the graduating class at Harvard."
let a=0,b=cut(2);use(scene(a,b-.06,{...GC,cam:cam(a,b,40)}));ground('paper',a);
big([['2008',w(1,'2008')]],{cls:'h',fs:330,x:500,y:540,col:RED});fx('click',w(1,'2008'),1.2);
vid('s01',182,{x:1340,y:630,w:960,rot:-.02,t:.1});fx('whoosh',.1,.7,.3);
say(1,'a woman stood',{cls:'b',fs:74,x:500,y:250,col:INK});fx('pop',w(1,'a'));
say(1,'at Harvard.',{cls:'i',fs:110,x:520,y:880,col:INK});fx('pop',w(1,'harvard'));

// ---- 2  "They expected a speech about success. She was, by then, one of the most successful writers alive."
a=cut(2);b=cut(4);use(scene(a,b-.06,{...GD,cam:cam(a,b,-40)}));ground('gridd',a);fx('whoosh',a);
vid('s02',243,{x:600,y:570,w:1000,rot:.02,t:a+.05,rad:0,sh:0,pop:1,d:.35});
effect('tv',1,1,0,{x:600,y:570,w:1120,rot:.02,t:a+.05,d:.35,pop:1,ord:11,z:.12,rad:26,sh:.55,sx:-30,sy:44,sb:60});
say(2,'They expected a speech about',{cls:'b',fs:54,x:1540,y:260,col:CR});fx('pop',w(2,'they'));
big([['success.',w(2,'success')]],{fs:240,x:1530,y:540,col:CR});fx('click',w(2,'success'),1.2);
say(3,'one of the most successful writers alive.',{cls:'b',fs:46,x:1530,y:830,col:'#cfc3b3'});fx('pop',w(3,'one'),.8);

// ---- 3  "She gave them a speech about failure instead."
a=cut(4);b=cut(5);use(scene(a,b-.06,{...GR,cam:cam(a,b,30)}));ground('wavy',a);fx('whoosh',a);
big([['failure',w(4,'failure')]],{fs:340,x:560,y:560,col:CR});fx('click',w(4,'failure'),1.3);
vid('s03',136,{x:1400,y:580,w:820,rot:-.03,t:a+.05});
say(4,'She gave them a speech about',{cls:'b',fs:66,x:560,y:250,col:CR});fx('pop',w(4,'she'));
say(4,'instead.',{cls:'h',fs:120,x:1500,y:960,col:RED,ord:20});fx('pop',w(4,'instead'));

// ---- 4  "Seven years after leaving university ... epic scale. A marriage ... No job. As poor as you can be ..."
a=cut(5);b=cut(10);use(scene(a,b-.06,{...GC,cam:cam(a,b,-30)}));ground('gridw',a);fx('whoosh',a);
vid('s04',574,{x:600,y:580,w:940,rot:.02,t:a+.05});
say(5,'Seven years after leaving university,',{cls:'i',fs:76,x:1330,y:200,col:INK,x1:L[6]-.2});fx('pop',w(5,'seven'));
text([['she',w(5,'she',1)],['had',w(5,'had')],['failed',w(5,'failed')],['on',w(5,'on')],['an',w(5,'an')]],{cls:'b',fs:66,x:1480,y:400,col:INK,x1:L[6]-.2});fx('pop',w(5,'she',1));
big([['epic',w(5,'epic')],['scale.',w(5,'scale')]],{cls:'h',fs:150,x:1480,y:600,col:RED,x1:L[6]-.2});fx('click',w(5,'epic'),1.3);
[[6,'a','ONE','a marriage that had ended',1450,250,-.05],[7,'a','TWO','a child to raise on her own',1470,470,.04],
 [8,'no','THREE','no job.',1420,690,-.03],[9,'as','FOUR','as poor as you can be in Britain',1480,900,.05]].forEach(([n,wd,lab,body,x,y,r],i)=>{
  const T=w(n,wd)-.38;put(note(lab,body,{w:820,fs:96,lc:RED}),{x,y,w:560,rot:r,t:T,d:.01,pop:1,drift:0,ord:12+i,z:.15,fn:(t,o)=>{o.y+=drop(t,T,1300)}});
  fx('whoosh',T,.5,.3);fx('click',T+.38,1.3,.35)});

// ---- 5  "By every normal measure, she said, she was the biggest failure she knew."
a=cut(10);b=cut(11);use(scene(a,b-.06,{...GD,cam:cam(a,b,40)}));ground('gridd',a);fx('whoosh',a);
say(10,'By every normal measure',{cls:'b',fs:66,x:540,y:250,col:CR});fx('pop',w(10,'by'));
say(10,'the biggest',{cls:'b',fs:66,x:540,y:400,col:'#cfc3b3'});
big([['failure',w(10,'failure')]],{fs:290,x:520,y:640,col:RED});fx('click',w(10,'failure'),1.3);
vid('s05',186,{x:1400,y:580,w:860,rot:-.025,t:a+.05});
effect('rain',80,15,1,{x:960,y:540,w:2100,t:w(10,'biggest')-.2,d:.6,al:.55,ord:40,z:.2});

// ---- 6  "Her name was J.K. Rowling."
a=cut(11);b=cut(12);use(scene(a,b-.06,{...GR,cam:cam(a,b,0)}));ground('topo',a);fx('whoosh',a);
say(11,'Her name was',{cls:'b',fs:64,x:960,y:190,col:CR});fx('pop',w(11,'her'));
big([['J.K.',w(11,'jk')],['Rowling.',w(11,'rowling')]],{fs:330,x:960,y:470,col:CR});fx('click',w(11,'jk'),1.2);fx('click',w(11,'rowling'),1.4);
vid('s06',103,{x:1390,y:810,w:620,rot:.05,r0:.2,t:w(11,'rowling')-.1,ord:14,z:.25});fx('pop',w(11,'rowling')-.1,.9,.4);

// ---- 7  "And then she said the line that stayed with people for years."
a=cut(12);b=cut(13);use(scene(a,b-.06,{...GC,cam:cam(a,b,-30)}));ground('paper',a);fx('whoosh',a);
big([['the line',w(12,'line')]],{fs:330,x:960,y:330,col:RED});fx('click',w(12,'line'),1.2);
vid('m23066',168,{x:960,y:640,w:920,rot:-.015,t:a+.05});
say(12,'that stayed with people for years.',{cls:'b',fs:62,x:960,y:1000,col:INK,ord:20});fx('pop',w(12,'that'));

// ---- 8  "Rock bottom became the solid foundation on which I rebuilt my life."
a=cut(13);b=cut(14);use(scene(a,b-.06,{...GK,cam:cam(a,b,30)}));ground('gridd',a);fx('whoosh',a);
say(13,'"Rock bottom became the solid',{cls:'i',fs:104,x:960,y:150,col:CR});fx('pop',w(13,'rock'));
say(13,'foundation',{cls:'h',fs:150,x:960,y:290,col:RED,ord:20});fx('click',w(13,'foundation'),1.3);
say(13,'on which I rebuilt my life."',{cls:'i',fs:104,x:960,y:430,col:CR});
vid('s08',195,{x:960,y:780,w:760,rot:.02,t:a+.05});

// ---- 9  "Here's the twist."
a=cut(14);b=cut(15);use(scene(a,b-.06,{...GK,g0:'#2e2a28',cam:cam(a,b,0)}));ground('wavy',a);fx('whoosh',a);
say(14,"Here's the",{cls:'b',fs:74,x:960,y:150,col:CR});fx('pop',w(14,"here's"));
big([['twist.',w(14,'twist')]],{fs:520,x:960,y:560,col:RED});fx('click',w(14,'twist'),1.5);
effect('speed',45,15,0,{x:960,y:540,w:2000,t:w(14,'twist')-.1,x1:w(14,'twist')+1.6,d:.05,ord:2,z:-.2,al:.9});
vid('s09',83,{x:560,y:800,w:600,rot:-.06,r0:-.25,t:w(14,'twist')+.05,ord:14,z:.25});fx('pop',w(14,'twist')+.05,.9,-.4);

// ---- 10  "Failure wasn't the thing that nearly ruined her life. It was the thing that built it."
a=cut(15);b=END+1;use(scene(a,b,{...GC,cam:cam(a,END,-40)}));ground('paper',a);fx('whoosh',a);
vid('s10',251,{x:1400,y:580,w:860,rot:.02,t:a+.05});
say(15,'nearly ruined her life.',{cls:'b',fs:70,x:540,y:250,col:INK});fx('pop',w(15,'nearly'));
say(16,'It was the thing that',{cls:'b',fs:64,x:540,y:400,col:'#5a5048'});fx('pop',w(16,'it'),.8);
big([['built',w(16,'built')],['it.',w(16,'it',1)]],{cls:'h',fs:200,x:520,y:620,col:RED});fx('click',w(16,'built'),1.4);
start(END);
