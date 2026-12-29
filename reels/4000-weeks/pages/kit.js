// one beat of the music, 132 bpm (a hair early, so a hit lands on the nearest frame)
export const B=60/132, at=n=>n*B-.012;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const p=(t,a,b)=>cl((t-a)/(b-a));
export const out=x=>1-Math.pow(1-x,4);
export const inOut=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
export const back=x=>{const c=1.6;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
export const rnd=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export const el=(cls,txt='',css='',par=document.body)=>{const e=document.createElement('div');e.className=cls;e.textContent=txt;e.style.cssText=css;par.append(e);return e};
export const img=(src,css='',par=document.body)=>{const e=new Image();e.src=src;e.style.cssText='position:absolute;'+css;par.append(e);return e};
export const loaded=()=>Promise.all([document.fonts.load('700 40px IT'),...[...document.images].map(i=>i.decode())]);
// a word rises out of blur in five frames
export const rise=(e,t,a,d=.2)=>{const k=out(p(t,a,a+d));e.style.opacity=t<a?0:k;e.style.transform=`translateY(${(1-k)*38}px)`;e.style.filter=k<1?`blur(${(1-k)*14}px)`:'none'};
// one word at a time: [word, start]
export const words=(list,css,cls='c')=>{const es=list.map(([w])=>el(cls,w,css));return t=>es.forEach((e,i)=>{const a=list[i][1],b=list[i+1]?.[1]??1e9;const on=t>=a&&t<b;e.style.opacity=0;if(on)rise(e,t,a,.13)})};
export const dust=()=>{const d=[...Array(7)].map(()=>el('abs','','border-radius:50%;background:#43324d'));return t=>{const f=Math.floor(t*12+1e-4);d.forEach((e,i)=>{const s=rnd(f*13+i),z=2+rnd(f*7+i*3)*5;e.style.cssText+=`;left:${rnd(f*3+i*17)*1080}px;top:${rnd(f*5+i*11)*1920}px;width:${z}px;height:${z*(1+s*3)}px;opacity:${s>.55?.3:0}`})}};
