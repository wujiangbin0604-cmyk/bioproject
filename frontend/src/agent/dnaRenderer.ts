// Project both strands, rungs and particles from a rotating local frame.
// Sort by depth each frame so the front strand occludes the rear one.
interface Center { x:number; y:number; r:number; alpha:number }
interface Bead extends Center {
  kind:0|1|2; u:number; px:number; py:number; z:number; si:number; co:number;
  size:number; side:number; opacity:number; shade:number; jitter:number;
}
interface Rod extends Center {
  u:number; co:number; si:number; z:number; fx:number; fy:number; len:number;
}
interface Segment { kind:3; rod:Rod; z:number; section:number; k:number }
interface Dust extends Center { u:number; v:number; d:number; a:number; size:number }

export function createHelix(canvas: HTMLCanvasElement, dark: boolean) {
  const ctx = canvas.getContext('2d')!;
  const tau=2*Math.PI, {cos,sin,max,min,pow}=Math;
  const clamp=(x:number)=>max(0,min(1,x)), ease=(x:number)=>{x=clamp(x);return x*x*(3-2*x)};

  let seed=37249;
  function random(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
  function makeSheet(n=96){let el=document.createElement('canvas');el.width=n;el.height=n;return el}
  let W = 0, H = 0, dpr = 1, phase = 0;
  let beads: Bead[] = [], rods: Rod[] = [], dust: Dust[] = [], points: (Bead|Segment)[] = [];
  let cloud: HTMLCanvasElement, texture: { fwdX: number; fwdY: number };
  let sprites: HTMLCanvasElement[][], sticks: HTMLCanvasElement[];
  function beadTexture(hue:number, blur:number) {
    const sheet=makeSheet(), pen=sheet.getContext('2d')!;
    const shift=dark?10:0;
    const glaze=pen.createRadialGradient(41,36,1,48,48,39);
    const hsv=(h:number,s:number,l:number,a=1)=>'hsla('+h+','+s+'%,'+min(100,l+shift)+'%,'+a+')';
    [[0,hsv(hue,82,83,.95)],[.27,hsv(hue,83,63,.94)],[.60,hsv(hue+3,94,42,.97)],
      [.81,hsv(hue+6,97,31,.99)],[.89,hsv(hue,86,52)],[.96,hsv(hue-6,94,75)],[1,hsv(hue,75,55,.4)]].forEach(([k,c])=>glaze.addColorStop(Number(k),String(c)));
    pen.fillStyle=glaze;pen.beginPath();pen.arc(48,48,39,0,tau);pen.fill();
    const dot=(x:number,y:number,r:number,ry:number,c:string)=>{pen.fillStyle=c;pen.beginPath();pen.ellipse(x,y,r,ry,-.5,0,tau);pen.fill()};
    dot(34,24,15,6,'rgba(255,255,255,.68)');dot(29,25,8,5,'rgba(255,255,255,.98)');
    dot(54,20,3,2.5,'rgba(255,255,255,.95)');dot(65,72,12,4,'rgba(211,255,255,.85)');
    pen.strokeStyle='rgba(255,255,255,.88)';pen.lineWidth=2.8;pen.beginPath();pen.arc(48,48,33,3.08,4.17);pen.stroke();
    if(!blur)return sheet;
    const depth=makeSheet(), b=depth.getContext('2d')!;b.filter='blur('+blur+'px)';b.drawImage(sheet,0,0);return depth;
  }
  function bridgeTexture(hue:number){
    const sheet=makeSheet(64);sheet.height=160;
    const c=sheet.getContext('2d')!, g=c.createLinearGradient(0,0,64,0);
    const tint=(l:number,a:number)=>'hsla('+hue+',80%,'+(l+(dark?10:0))+'%,'+a+')';
    [[0,tint(32,.36)],[.08,tint(38,.8)],[.24,tint(58,.7)],[.47,tint(79,.52)],[.67,tint(88,.48)],
     [.75,tint(89,.96)],[.86,tint(70,.68)],[1,tint(38,.75)]].forEach(([p,s])=>g.addColorStop(Number(p),String(s)));
    c.fillStyle=g;c.beginPath();c.roundRect(0,0,64,160,9);c.fill();
    c.fillStyle=tint(37,.58);c.fillRect(4,2,56,4);c.fillRect(4,154,56,4);
    c.fillStyle='rgba(255,255,255,.8)';c.fillRect(3,7,57,4);c.fillRect(45,13,6,129);
    return sheet;
  }
  function setup(){
    const box=canvas.getBoundingClientRect();
    if(box.width<1||box.height<1)return;
    W=box.width; H=box.height;dpr=min(2,max(1,devicePixelRatio||1));
    canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0);ctx.imageSmoothingQuality='medium';

    seed=46717;
    sprites ??= [161,170,178,187,196,201].map(h=>[0,4,8].map(b=>beadTexture(h,b)));
    sticks ??= [168,193].map(bridgeTexture);
    const small=ease((W-350)/380);
    const count=1.48+.5*small+ .32*ease((W-760)/580);
    const R=min(W*.136,H*.20);
    const slope=(.16+.32*small)*H/W;
    const ay=H*(.78+.053*small);
    const fwdX=slope/Math.hypot(1,slope), fwdY=1/Math.hypot(1,slope);
    function center(u:number){
      const x=u*W,y=ay-slope*x+H*.012*cos(u*tau);
      const scale=.52+.51*ease((u-.06)/.72);
      const alpha=.06+.94*ease((u+.04)/.43);
      return {x,y,r:R*scale,alpha};
    }
    beads=[];rods=[];dust=[];points=[];
    const steps=Math.ceil(count*60);
    function place(u:number,side:number,offset:number,sz:number,kind:0|1|2,opacity=1){
      const core=center(u), a=u*tau*count+side*Math.PI+offset;
      const radial=1+(kind===2?(random()-.5)*.44:(random()-.5)*.13);
      const color=side===0?(random()<.65?0:1):(random()<.48?5:4);
      const bead:Bead={...core,px:0,py:0,z:0,u,co:cos(a)*radial,si:sin(a)*radial,
        size:sz,kind,side,opacity,shade:random()<.18?(side===0?2:3):color,jitter:random()*tau};
      beads.push(bead);points.push(bead);return bead;
    }
    for(let side=0;side<2;side++){
      for(let i=-8;i<=steps+8;i++){
        const u=i/steps;
        place(u,side,0,.11+random()*.055,0);
        for(let j=0;j<3;j++)place(u+random()/steps,side,(random()-.5)*.27,.026+random()*.06,1);
        for(let j=0;j<3;j++)place(u+random()/steps,side,(random()-.5)*.54,.009+random()*.021,2,.72);
      }
    }
    for(let i=-3;i<count*12+3;i++){
      const u=(i+.3)/(count*12), a=u*tau*count, ctr=center(u);
      const rod:Rod={...ctr,z:0,fx:0,fy:0,len:0,co:cos(a),si:sin(a),u};
      rods.push(rod);
      for(let j=0;j<4;j++)points.push({kind:3,z:0,rod,section:j,k:.75-.5*j});
    }
    for(let i=0;i<230;i++){
      const u=random(),ct=center(u);
      dust.push({...ct,u,v:random()*tau,d:(random()+.5)*1.15,a:.08+.50*random(),size:.35+random()**3*1.5});
    }
    cloud=makeSheet(canvas.width);cloud.height=canvas.height;
    const p=cloud.getContext('2d')!;p.scale(dpr,dpr);
    p.fillStyle=dark?'#51e4da':'#10a7ac';
    for(let i=0;i<155;i++) {
      const u=i/154;
      for(let j=-10;j<=10;j++) {
        const a=j/10;
        const x=W*(u+.026*a*sin(5.2*u+.44));
        const y=H*(.88-.18*u+.085*sin(tau*(1.54*u+.037*a))+.125*a*cos(5.2*u+.44));
        p.globalAlpha=.24*(1-a*a)*ease((u-.04)*2);
        p.beginPath();p.arc(x,y,.35+u*.4,0,tau);p.fill();
      }
    }
    texture={fwdX,fwdY};
  }
  function draw(angle:number){
    phase=angle;
    if(!W)return;
    const {fwdX,fwdY}=texture,c=cos(phase),s=sin(phase),rs=1;
    ctx.clearRect(0,0,W,H);
    ctx.globalAlpha=1;
    {
      ctx.drawImage(cloud,0,0,W,H);
      ctx.fillStyle=dark?'#8eeadd':'#0bb7be';
      for(const a of dust) {
        const b=phase+a.v,t=a.r*a.d*sin(b)*rs;
        ctx.globalAlpha=a.a*a.alpha*(.7+.3*cos(b))*ease((a.y+t*fwdY-116)/55+a.u*.4);
        ctx.beginPath();ctx.arc(a.x+t*fwdX+cos(b)*5,a.y+t*fwdY,a.size,0,tau);ctx.fill();
      }
    }
    for(const b of beads){
      const v=(b.si*c+b.co*s)*rs;
      b.z=(b.co*c-b.si*s);
      b.px=b.x+b.r*(v*fwdX-.117*b.z);
      b.py=b.y+b.r*(v*fwdY+.022*b.z);
    }
    for(const r of rods){
      const v=(r.si*c+r.co*s)*rs;
      r.z=r.co*c-r.si*s;
      const x=r.r*(v*fwdX-.117*r.z),y=r.r*(v*fwdY+.022*r.z);
      r.len=Math.hypot(x,y);r.fx=x/r.len;r.fy=y/r.len;
    }
    for(const item of points)if(item.kind===3)item.z=item.rod.z*item.k;
    points.sort((a,b)=>a.z-b.z);
    for(const b of points) {
      const f=clamp(.5+.5*b.z);
      if(b.kind===3){
        const r=b.rod;
        if(r.len<3)continue;
        ctx.setTransform(r.fy*dpr,-r.fx*dpr,r.fx*dpr,r.fy*dpr,r.x*dpr,r.y*dpr);
        ctx.globalAlpha=r.alpha*(.55+.4*f);
        const w=r.r*(.091+.030*f),length=r.len*.5;
        ctx.drawImage(sticks[b.section<2?0:1],-w*.5,(b.k-.25)*r.len,w,length+.25);
        ctx.setTransform(dpr,0,0,dpr,0,0);
      }else{
        const defocus=(1-b.alpha)*1.1+(.6-f)*.69+ease((b.u-.89)/.23)*.5;
        const blend=clamp((defocus-.15)/.63)*2,blur=Math.floor(blend),mix=blend-blur;
        const r=b.r*b.size*(.82+.35*f)*1.22;
        const opacity=clamp(b.alpha*b.opacity*(.52+.5*ease(f*1.45)));
        ctx.globalAlpha=opacity*(1-mix);
        ctx.drawImage(sprites[b.shade][blur],b.px-r,b.py-r,r*2,r*2);
        if(mix>0){
          ctx.globalAlpha=opacity*mix;
          ctx.drawImage(sprites[b.shade][blur+1],b.px-r,b.py-r,r*2,r*2);
        }
        if(b.kind===0&&f>.55){
          const shine=pow(max(0,cos(phase*2+b.jitter)),45);
          if(shine>.1){
            ctx.globalAlpha=clamp(shine*b.alpha);
            ctx.fillStyle='#fff';
            const x=b.px-r*.31,y=b.py-r*.42;
            ctx.beginPath();ctx.moveTo(x-r*.61,y);ctx.lineTo(x-r*.07,y-r*.075);
            ctx.lineTo(x,y-r*.76);ctx.lineTo(x+r*.055,y-r*.08);
            ctx.lineTo(x+r*.61,y);ctx.lineTo(x+r*.05,y+r*.075);
            ctx.lineTo(x,y+r*.76);ctx.lineTo(x-r*.065,y+r*.05);ctx.fill();
          }
        }
      }
    }
    ctx.globalAlpha=1;
  }
  return { resize: setup, draw };
}
