// Moteur Motion Studio — primitives d'animation réglées sur des valeurs mesurées (30 img/s).
// Contrat d'une scène : définir TOTAL (nombre d'images), SHOTS ([[sélecteur,début,fin],...]) et window.render(f).
const FPS=30,W=window.innerWidth||1920,H=window.innerHeight||1080;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const lerp=(a,b,t)=>a+(b-a)*t;
const P=(f,a,d)=>cl((f-a)/d);
const E={out:t=>1-Math.pow(1-cl(t),3),expo:t=>cl(t)>=1?1:1-Math.pow(2,-10*cl(t)),in:t=>Math.pow(cl(t),3),io:t=>{t=cl(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2},back:t=>{t=cl(t);const c=1.9;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)}};
const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)];
const fr=n=>Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g,' ');
function rng(seed){let s=seed>>>0;return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296}}
// Entrée d'un bloc : opacité en 2-3 images, échelle 94,5 % -> 100 % amortie, glissement
function enter(el,f,t0,o={}){const{dx=0,dy=0,s=.945,tau=2.8,rot=0,keep=''}=o,d=f-t0,e=d<0?1:Math.exp(-d/tau);el.style.opacity=cl(d/2.4+.5)*(d<-1?0:1);el.style.transform=`${keep} translate(${dx*e}px,${dy*e}px) scale(${1-(1-s)*e}) rotate(${rot*e}deg)`}
// Caméra : entrée qui freine (≈15 %), dérive lente, sortie qui accélère sur ≈10 images (≈11,5 %)
function cam(el,f,a,b,o={}){const{inn=0,out=0,drift=0,panIn=0,panOut=0,tiltIn=0,ox=W/2,oy=H/2}=o,t=f-a;
 const s=1-inn*.15*Math.exp(-t/6)+drift*(t-(b-a)/2)/FPS+out*.115*Math.exp((f-b)/3.8);
 const x=panIn*170*Math.exp(-t/6)-panOut*130*Math.exp((f-b)/3.8),y=tiltIn*170*Math.exp(-t/6);
 el.style.transformOrigin=`${ox}px ${oy}px`;el.style.transform=`translate(${x}px,${y}px) scale(${s})`}
function shots(f,list){let cur=null;for(const s of list){const on=f>=s[1]&&f<s[2];$(s[0]).style.display=on?'block':'none';if(on)cur=s}return cur}
// Texte mot par mot : 0,12 s par mot, flou -> net
function splitWords(el){const t=el.textContent.trim().split(/\s+/);el.innerHTML=t.map(w=>`<span class="w">${w}</span>`).join(' ')}
function words(el,f,t0,per=3.6,gaps={}){let t=t0;[...el.querySelectorAll('.w')].forEach((s,i)=>{if(gaps[i])t+=gaps[i];const k=cl((f-t+1)/3.4);s.style.opacity=k;s.style.filter=k<1?`blur(${(1-k)*8}px)`:'none';t+=per})}
function typer(el,f,t0,cpf=1.6){if(el.dataset.full===undefined)el.dataset.full=el.textContent;const n=Math.floor(cl((f-t0)*cpf,0,el.dataset.full.length));el.textContent=el.dataset.full.slice(0,n);el.style.visibility=f>=t0?'visible':'hidden'}
function draw(el,p){el.setAttribute('pathLength','1');el.style.strokeDasharray=`${cl(p)} 1.001`;el.style.opacity=p>0?1:0}
// Compteur : vitesse constante puis freinage sur la dernière demi-seconde
function counter(f,t0,dur,a,b,brake=15){const lin=dur-brake,t=f-t0;if(t<=0)return a;if(t>=dur)return b;const v=1/(lin+brake/3);if(t<lin)return a+(b-a)*v*t;const k=(t-lin)/brake;return a+(b-a)*(v*lin+(1-v*lin)*(1-Math.pow(1-k,3)))}
// Grain animé
function grain(alpha=.12,size=220){const c=document.createElement('canvas');c.width=c.height=size;const x=c.getContext('2d'),im=x.createImageData(size,size),r=rng(7);for(let i=0;i<im.data.length;i+=4){const v=r()*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255}x.putImageData(im,0,0);
 const d=document.createElement('div');d.id='grain';d.style.cssText=`position:absolute;inset:-300px;z-index:99;pointer-events:none;opacity:${alpha};mix-blend-mode:overlay;background:url(${c.toDataURL()});background-size:${size*2}px`;document.body.appendChild(d)}
function grainStep(f){const g=$('#grain');if(g){const r=rng(f*977+3);g.style.transform=`translate(${Math.floor(r()*260)}px,${Math.floor(r()*260)}px)`}}
// Texte calé sur la voix : times = image d'apparition de chaque mot (issue de plan.json)
function wordsTimed(el,f,times){[...el.querySelectorAll('.w')].forEach((s,i)=>{const k=cl((f-(times[i]??times[times.length-1])+1)/3.4);s.style.opacity=k;s.style.filter=k<1?`blur(${(1-k)*8}px)`:'none'})}
// Caméra « jeu vidéo » : le plan démarre zoomé de 20 % et recule en freinant
function punch(el,f,a,b,o={}){const{ox=W/2,oy=H/2,z=1,amt=.2}=o,t=f-a;el.style.transformOrigin=`${ox}px ${oy}px`;el.style.transform=`scale(${z*(1+amt*Math.exp(-t/7)+.035*(1-t/(b-a)))})`}
// Bord de papier déchiré (clip-path)
function torn(seed,n=9){const r=rng(seed),p=[],j=()=>(r()*2.2).toFixed(1);for(let i=0;i<=n;i++)p.push(`${(i/n*100).toFixed(1)}% ${j()}%`);for(let i=0;i<=n;i++)p.push(`${(100-r()*2.2).toFixed(1)}% ${(i/n*100).toFixed(1)}%`);for(let i=n;i>=0;i--)p.push(`${(i/n*100).toFixed(1)}% ${(100-r()*2.2).toFixed(1)}%`);for(let i=n;i>=0;i--)p.push(`${j()}% ${(i/n*100).toFixed(1)}%`);return`polygon(${p.join(',')})`}
// Secousse d'impact : n images après le coup
function shake(last,amp=5,dur=4){return last<dur?(last%2?amp:-amp):0}
// Mise au point : k=0 net, k=1 flou et sombre
function focus(el,k,blur=9){el.style.filter=`blur(${k*blur}px) brightness(${1-k*.55})`}
