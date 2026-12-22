/* Crimson FK8 conceptual WebGL twin. Geometry is hand drawn, not OEM CAD. */
(function () {
  "use strict";
  const canvas = document.getElementById("twinCanvas");
  const label = document.getElementById("twinStatus");
  if (!canvas || !label) return;
  let gl;
  try { gl = canvas.getContext("webgl", {alpha:true, antialias:false, preserveDrawingBuffer:true}); } catch (_) {}
  if (!gl) {
    label.textContent = "WEBGL UNAVAILABLE · 2D SCHEMATIC FALLBACK";
    window.crimsonTwin = {available:false, render(state){label.style.display=state&&state.active?"block":"none";}};
    return;
  }
  const vertex = `attribute vec3 position; attribute vec4 color; uniform float yaw;
    uniform float zoom; uniform float aspect; varying vec4 tint;
    void main(){float c=cos(yaw),s=sin(yaw);vec3 p=vec3(position.x*c+position.z*s,
    position.y,-position.x*s+position.z*c);float pz=p.z; p=vec3(p.x,p.y*.87-pz*.49,p.y*.49+pz*.87);
    float d=8.5+zoom-p.z;gl_Position=vec4(p.x*3.4/aspect,p.y*3.4,d-0.6,d);
    tint=color;}`;
  const fragment = `precision mediump float; varying vec4 tint;
    void main(){gl_FragColor=tint;}`;
  function shader(type, source){const s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;}
  let program;
  try {program=gl.createProgram();gl.attachShader(program,shader(gl.VERTEX_SHADER,vertex));
    gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fragment));gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));}
  catch(_){label.textContent="WEBGL SHADER UNAVAILABLE · 2D FALLBACK";
    window.crimsonTwin={available:false,render(state){label.style.display=state&&state.active?"block":"none";}};return;}
  gl.useProgram(program);
  const position=gl.getAttribLocation(program,"position"),color=gl.getAttribLocation(program,"color");
  const yawUniform=gl.getUniformLocation(program,"yaw"),zoomUniform=gl.getUniformLocation(program,"zoom"),aspectUniform=gl.getUniformLocation(program,"aspect");
  const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  gl.enableVertexAttribArray(position);gl.vertexAttribPointer(position,3,gl.FLOAT,false,28,0);
  gl.enableVertexAttribArray(color);gl.vertexAttribPointer(color,4,gl.FLOAT,false,28,12);
  const C={red:[.95,.045,.105,1],dark:[.045,.05,.075,1],glass:[.14,.20,.25,1],bronze:[.63,.36,.12,1],
    lamp:[1,.10,.15,1],cool:[.07,.8,.9,1],engine:[.50,.55,.62,1],grid:[.18,.18,.24,1]};
  const verts=[];
  function triangle(a,b,c,col){for(const p of [a,b,c])verts.push(...p,...col);}
  function quad(a,b,c,d,col){triangle(a,b,c,col);triangle(a,c,d,col);}
  function box(x,y,z,w,h,l,col){let a=[x-w/2,y-h/2,z-l/2],b=[x+w/2,y-h/2,z-l/2],c=[x+w/2,y+h/2,z-l/2],d=[x-w/2,y+h/2,z-l/2],
    e=[x-w/2,y-h/2,z+l/2],f=[x+w/2,y-h/2,z+l/2],g=[x+w/2,y+h/2,z+l/2],q=[x-w/2,y+h/2,z+l/2];
    quad(a,b,c,d,col);quad(f,e,q,g,col);quad(e,a,d,q,col);quad(b,f,g,c,col);quad(d,c,g,q,col);quad(e,f,b,a,col);}
  function wheel(x,z,col){const n=16,r=.39,width=.22;
    for(let i=0;i<n;i++){let a=i*2*Math.PI/n,b=(i+1)*2*Math.PI/n;
      let p=[x-width/2,.44+r*Math.cos(a),z+r*Math.sin(a)],q=[x-width/2,.44+r*Math.cos(b),z+r*Math.sin(b)],
      u=[x+width/2,p[1],p[2]],v=[x+width/2,q[1],q[2]];
      quad(p,q,v,u,C.dark);triangle([x-width/2,.44,z],q,p,col);triangle([x+width/2,.44,z],u,v,col);
    }}
  let explode=false,transparent=false,layer="all",zoom=0,lastDraw=0,bodyVertices=0;
  function build(snapshot){verts.length=0;let e=explode?0.75:0;
    const active=type=>layer==="all"||layer===type;
    if(active("body")){
      const body=transparent?[.9,.07,.12,.27]:C.red;
      box(0,.85,0,1.78,.29,4.15,body);box(0,1.18,-.42,1.47,.42,1.95,body);
      box(0,1.40,-.45,1.43,.08,1.35,C.glass);
      box(0,1.53,-1.66,1.82,.08,.28,C.dark);box(0,1.37,-1.67,.08,.35,.13,C.dark);
      box(0,.65,2.06,1.83,.14,.27,C.dark);box(0,.66,-2.08,1.83,.14,.27,C.dark);
      for(const x of [-.67,.67])box(x,.97,2.08,.28,.08,.05,C.lamp);
    }
    bodyVertices=verts.length/7;
    if(active("drivetrain")||active("engine")){
      box(0,.78,1.02+e,1.05,.45,.82,C.engine);box(0,.67,.12+e*.5,.41,.23,1.7,C.dark);
      box(0,.82,1.4+e,.34,.35,.3,C.cool);box(0,.42,-1.15-e,.8,.18,.5,C.engine);
    }
    if(active("suspension")||active("brakes")||active("tires")){
      for(const x of [-.95,.95])for(const z of [-1.37,1.37]){
        wheel(x*(1+e*.45),z+(z>0?e:-e),C.bronze);
        box(x*.74,.48,z,.15,.20,.20,C.engine);
      }
    }
    if(active("cooling")){
      box(0,.58,1.82+e,.92,.47,.12,C.cool);
      box(-.48,.79,1.20+e,.09,.09,1.05,C.cool);
    }
    if(active("exhaust"))box(.35,.39,-.9-e,.10,.10,2.35,C.bronze);
    if(active("electrical")){
      box(-.51,.88,1.15+e,.28,.20,.38,C.bronze);
      box(-.55,.89,.67+e,.04,.04,.58,C.lamp);
    }
    const indicators=[];
    for(const [key,name,unit] of [["rpm","RPM",""],["boost","BOOST"," psi"],["coolant","COOLANT"," °F"],["voltage","VOLTAGE"," V"]]){
      const value=snapshot.frame[key],quality=snapshot.quality[key];
      if(Number.isFinite(value)&&["MEASURED","DERIVED","SIMULATED"].includes(quality))
        indicators.push(name+" "+value.toFixed(key==="rpm"?0:1)+unit+" ["+quality+"]");
    }
    label.textContent="CONCEPTUAL GEOMETRY · BRAKE TEMP UNAVAILABLE · "+
      (transparent?"TRANSPARENT":"BODY")+(explode?" · EXPLODED":"")+" · "+(indicators.join(" · ")||"TELEMETRY UNAVAILABLE");
    gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(verts),gl.DYNAMIC_DRAW);
  }
  function render(state){
    if(!state||!state.active){canvas.style.display="none";label.style.display="none";return;}
    canvas.style.display="block";label.style.display="block";
    let interval=state.lowPower?100:33,now=performance.now();if(now-lastDraw<interval)return;lastDraw=now;
    const r=canvas.getBoundingClientRect(),d=Math.min(window.devicePixelRatio||1,state.lowPower?1:1.5);
    const w=Math.max(1,Math.round(r.width*d)),h=Math.max(1,Math.round(r.height*d));
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}gl.viewport(0,0,w,h);
    build({frame:state.frame||{},quality:state.quality||{}});
    gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
    gl.disable(gl.BLEND);
    gl.uniform1f(yawUniform,state.yaw);gl.uniform1f(zoomUniform,zoom);
    gl.uniform1f(aspectUniform,w/h);
    if(transparent){
      gl.drawArrays(gl.TRIANGLES,bodyVertices,verts.length/7-bodyVertices);
      gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);gl.drawArrays(gl.TRIANGLES,0,bodyVertices);gl.depthMask(true);
    }else gl.drawArrays(gl.TRIANGLES,0,verts.length/7);
  }
  canvas.addEventListener("wheel",ev=>{ev.preventDefault();zoom=Math.max(-3,Math.min(5,zoom+Math.sign(ev.deltaY)*.35));},{passive:false});
  let pointer=null;
  canvas.addEventListener("pointerdown",ev=>{pointer=[ev.pointerId,ev.clientX];canvas.setPointerCapture(ev.pointerId);});
  canvas.addEventListener("pointermove",ev=>{if(pointer&&pointer[0]===ev.pointerId){
    const delta=ev.clientX-pointer[1];pointer[1]=ev.clientX;
    if(window.crimsonTwin.onRotate)window.crimsonTwin.onRotate(delta*.011);}});
  canvas.addEventListener("pointerup",()=>{pointer=null;});
  document.getElementById("twinExplode").onclick=ev=>{explode=!explode;ev.currentTarget.classList.toggle("active",explode);};
  document.getElementById("twinTransparent").onclick=ev=>{transparent=!transparent;ev.currentTarget.classList.toggle("active",transparent);};
  document.getElementById("twinLayer").onchange=ev=>{layer=ev.target.value;};
  window.crimsonTwin={available:true,render,onRotate:null};
})();
