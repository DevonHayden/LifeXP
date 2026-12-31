// The faces, drawn flat. x runs -110..110 and y runs 110 above to -140 below the head's centre (mm).
const {chromium}=require('playwright');
const eye=(s,o)=>`<g transform="translate(${s*o.x} ${o.y}) scale(${s} 1)">
 <path d="${o.white}" fill="#fbf7f4"/>
 <clipPath id="c${s}"><path d="${o.white}"/></clipPath>
 <g clip-path="url(#c${s})"><ellipse cx="${-s*0+o.ix}" cy="${o.iy}" rx="${o.irx}" ry="${o.iry}" fill="${o.iris}"/>
 <ellipse cx="${o.ix}" cy="${o.iy-o.iry*.35}" rx="${o.irx}" ry="${o.iry*.75}" fill="${o.irisDark}"/>
 <ellipse cx="${o.ix}" cy="${o.iy}" rx="${o.irx*.42}" ry="${o.iry*.46}" fill="#120c10"/>
 <ellipse cx="${o.ix}" cy="${o.iy+o.iry*.62}" rx="${o.irx*.55}" ry="${o.iry*.2}" fill="${o.glow}" opacity=".8"/>
 <path d="M-30 -30H30V${o.lid}Q0 ${o.lid-5} -30 ${o.lid}Z" fill="#5b3a44" opacity=".35"/></g>
 <path d="${o.lash}" fill="#1a1116"/><path d="${o.low}" fill="none" stroke="#5a3036" stroke-width="1.1" stroke-linecap="round"/>
 <path d="${o.crease}" fill="none" stroke="#8f5344" stroke-width="1" stroke-linecap="round"/>
 <ellipse cx="${o.ix-3*s}" cy="${o.iy-o.iry*.42}" rx="2.5" ry="3" fill="#fff"/><circle cx="${o.ix+3*s}" cy="${o.iy+o.iry*.4}" r="1.1" fill="#fff"/></g>`;
const man={x:42,y:24,ix:-1,iy:0,irx:8.2,iry:9.6,iris:"#9a5a2c",irisDark:"#4a2618",glow:"#e0a05a",lid:-4,
 white:"M-17 3Q-14 -8 0 -9.5Q13 -9.5 19 -3Q16 6 6 8.5Q-9 10 -17 3Z",
 lash:"M-19 4Q-15 -10 0 -12Q14 -12.5 23 -5.5Q17 -7 11 -8Q-6 -10 -13 -3Q-16 0 -19 4Z",
 low:"M-7 9.2Q5 10.4 13 5.5",crease:"M-11 -14Q2 -18 15 -13"};
const woman={x:41,y:23,ix:-1,iy:0,irx:9.4,iry:11.6,iris:"#8a5230",irisDark:"#3f2118",glow:"#e3a766",lid:-6,
 white:"M-16 3Q-13 -10 1 -12Q14 -12 19 -3Q16 8 5 11Q-9 12 -16 3Z",
 lash:"M-18 4Q-14 -12 1 -14.5Q15 -15 22 -7L29 -11Q25 -3 20 -1Q17 -8 11 -10Q-5 -12.5 -12 -4Q-15 0 -18 4Z",
 low:"M-5 11.6Q6 12.6 15 5.5",crease:"M-10 -17.5Q3 -21 16 -16"};
const mk=(k)=>{const o=k=='man'?man:woman,f=k!='man';return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-110 -110 220 250" width="1760" height="2000">
 ${eye(1,o)}${eye(-1,o)}
 ${[1,-1].map(s=>`<path transform="scale(${s} 1)" d="${f?"M22 1Q40 -9 63 -1.5L64 .5Q41 -5 23 4Z":"M20 5.5Q38 -4 64 2.5L66 5.5Q42 2 22 10Z"}" fill="#241a1f"/>`).join('')}
 <path d="M-1 60Q4 62 5 58" fill="none" stroke="#8d4d3c" stroke-width="1.6" stroke-linecap="round"/>
 <path d="M-3 40Q-6 54 -4 60L1 60Q-2 50 -3 40Z" fill="#c4805f" opacity=".6"/>
 ${f?'<path d="M-9 82Q-3 79 0 80.5Q3 79 10 81Q1 90 -9 82Z" fill="#c4675c"/><ellipse cx="-50" cy="52" rx="13" ry="6" fill="#e07a5f" opacity=".28"/><ellipse cx="50" cy="52" rx="13" ry="6" fill="#e07a5f" opacity=".28"/>':""}<path d="${f?"M-12 81.5Q0 85 13 80":"M-15 82Q0 87 17 79.5"}" fill="none" stroke="#5e2a2a" stroke-width="2" stroke-linecap="round"/><path d="${f?"M13 80L14 79":"M17 79.5Q19 78.5 19.5 76.8"}" fill="none" stroke="#5e2a2a" stroke-width="1.4" stroke-linecap="round"/>
 <path d="M-6 92Q0 94 7 91.5" fill="none" stroke="#b06f55" stroke-width="1.5" stroke-linecap="round"/></svg>`};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1760,height:2000}});
for(const k of ['man','woman']){await p.setContent(`<style>body{margin:0}svg{display:block}</style>${mk(k)}`);await p.screenshot({path:`${__dirname}/face-${k}.png`,omitBackground:true});}
await b.close()})()
