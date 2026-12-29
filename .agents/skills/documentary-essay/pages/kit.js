// The stage: positions are fractions of it, sizes are px on a 1920 wide frame (an upright frame gets them larger).
export const W=innerWidth,H=innerHeight,U=W>=H?W/1920:W/1150;
export const FR=1/30;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const p=(t,a,d)=>cl((t-a)/d);
export const out=x=>1-Math.pow(1-x,3);
export const inOut=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
export const rnd=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export const el=(cls,txt='',css='',par=document.body)=>{const e=document.createElement('div');e.className=cls;e.textContent=txt;e.style.cssText=css;par.append(e);return e};
export const img=(src,css='',par=document.body)=>{const e=new Image();e.src=src;e.style.cssText='position:absolute;'+css;par.append(e);return e};
export const ready=(...f)=>Promise.all([...f.map(x=>document.fonts.load(x)),...[...document.images].map(i=>i.decode())]);
export const ESSAY='900 40px Essay',CHAPTER='800 40px Chapter',QUOTE='400 40px Quote';
