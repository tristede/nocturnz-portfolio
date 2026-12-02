/* Lit, perspective-projected ribbons. The low resolution depth-sorted surface
   is converted to a screen-space halftone, keeping every dot on a stable grid. */
(function () {
  'use strict';
  var motion = matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('.point-wave').forEach(function(canvas) {
    var ctx = canvas.getContext('2d');
    if (!ctx) return;
    var surface = document.createElement('canvas'), raster = surface.getContext('2d', {willReadFrequently:true});
    var width=0, height=0, visible=false, frame=0, last=0, phase=0;
    var variant=Number(canvas.dataset.wave||0), cols=0, rows=0, step=7;
    var dpr=Math.min(devicePixelRatio||1,2), nu=100, nv=22;
    var clamp=function(x){return Math.max(0,Math.min(1,x));};

    function point(u,v,time) {
      var angle=u*5.7-1.1 + Math.sin(time*.16)*.2 + variant*.35;
      var cross=v*.73;
      // A curved cross section and a changing twist make the front and back
      // physically overlap; they are shaded from their geometric normals.
      var arch=.24*(1-v*v);
      var x=(u-.5)*3.8;
      var y=.12*Math.sin(u*6+time*.12)+cross*Math.cos(angle)-arch*Math.sin(angle);
      var z=.18*Math.sin(u*5)+cross*Math.sin(angle)+arch*Math.cos(angle);
      var tilt=-.47 + variant*.1, c=Math.cos(tilt), s=Math.sin(tilt);
      return {x:x*c-y*s,y:x*s+y*c,z:z};
    }
    function project(p) {
      var perspective=3.8/(3.8-p.z);
      var mobile=width<761;
      var scale=cols*(mobile?.39:.33);
      return {x:cols*.58+p.x*scale*perspective,
        y:rows*(variant? .5:.40)+p.y*scale*perspective,z:p.z};
    }
    function draw() {
      if(!cols||!rows)return;
      raster.clearRect(0,0,cols,rows);
      var vertices=[],triangles=[];
      for(var i=0;i<=nu;i++){
        vertices[i]=[];
        for(var j=0;j<=nv;j++){
          var u=i/nu, v=j/nv*2-1;
          var p=point(u,v,phase), pu=point(u+.001,v,phase), pv=point(u,v+.001,phase);
          var ax=pu.x-p.x,ay=pu.y-p.y,az=pu.z-p.z;
          var bx=pv.x-p.x,by=pv.y-p.y,bz=pv.z-p.z;
          var nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx;
          var length=Math.hypot(nx,ny,nz)||1;
          nx/=length;ny/=length;nz/=length;
          // Two-sided material, strong ambient occlusion near the fold.
          if(nz<0){nx=-nx;ny=-ny;nz=-nz;}
          var lightAngle=phase*.24;
          var light=clamp(nx*(-.45+Math.sin(lightAngle)*.18)+ny*-.48+nz*.74);
          var shade=clamp(.07+Math.pow(1-light,.85)*.93);
          var fade=Math.pow(Math.sin(Math.PI*u),.3) * Math.pow(Math.max(0,1-v*v),.35);
          vertices[i][j]={p:project(p),shade:shade,fade:fade};
        }
      }
      function triangle(a,b,c){triangles.push({a:a,b:b,c:c,z:(a.p.z+b.p.z+c.p.z)/3});}
      for(var a=0;a<nu;a++)for(var b=0;b<nv;b++){
        triangle(vertices[a][b],vertices[a+1][b],vertices[a][b+1]);
        triangle(vertices[a+1][b],vertices[a+1][b+1],vertices[a][b+1]);
      }
      triangles.sort(function(a,b){return a.z-b.z;});
      triangles.forEach(function(t){
        var intensity=Math.round((t.a.shade+t.b.shade+t.c.shade)/3*255);
        raster.fillStyle='rgba('+intensity+','+intensity+','+intensity+','+((t.a.fade+t.b.fade+t.c.fade)/3)+')';
        raster.beginPath();raster.moveTo(t.a.p.x,t.a.p.y);raster.lineTo(t.b.p.x,t.b.p.y);raster.lineTo(t.c.p.x,t.c.p.y);raster.closePath();raster.fill();
      });
      var pixels=raster.getImageData(0,0,cols,rows).data;
      ctx.clearRect(0,0,width,height);
      for(var y=0;y<rows;y++)for(var x=0;x<cols;x++){
        var k=(y*cols+x)*4;
        var alpha=pixels[k+3]/255;
        if(alpha<.04)continue;
        var tone=clamp((pixels[k]/255-.1)/.72);
        tone=tone*tone*(3-2*tone);
        var fade=(variant?1:clamp((height*.89-y*step)/(height*.18))) * Math.min(1,x/8,(cols-1-x)/8);
        var centre=Math.exp(-Math.pow((x/cols-.5)/.35,4)-Math.pow((y/rows-.50)/.20,4));
        var legibility=1-centre*.62;
        var size=step*(.07+Math.pow(tone,.78)*.86)*Math.sqrt(alpha)*fade*Math.sqrt(legibility);
        if(size<.3)continue;
        ctx.fillStyle='rgba(105,16,245,'+(.14+tone*.86)*alpha*fade*legibility+')';
        ctx.fillRect(x*step-size/2,y*step-size/2,size,size);
      }
    }
    function tick(now){
      frame=0;
      if(!visible||document.hidden||motion.matches)return;
      if(now-last>80){phase+=Math.min(now-(last||now),120)/1000;draw();last=now;}
      frame=requestAnimationFrame(tick);
    }
    function resume(){cancelAnimationFrame(frame);frame=0;last=0;draw();if(visible&&!document.hidden&&!motion.matches)frame=requestAnimationFrame(tick);}
    new ResizeObserver(function(){
      width=canvas.clientWidth;height=canvas.clientHeight;step=width<600?5:7;
      canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
      cols=Math.ceil(width/step);rows=Math.ceil(height/step);surface.width=cols;surface.height=rows;resume();
    }).observe(canvas);
    new IntersectionObserver(function(entries){visible=entries[0].isIntersecting;resume();}).observe(canvas);
    document.addEventListener('visibilitychange',resume);motion.addEventListener('change',resume);
  });
})();

/* The same square halftone material for lettering and editorial diagrams. */
(function(){
  'use strict';
  var motion=matchMedia('(prefers-reduced-motion: reduce)');
  var clamp=function(x){return Math.max(0,Math.min(1,x));};
  document.querySelectorAll('.pixel-art').forEach(function(canvas){
    var ctx=canvas.getContext('2d');
    if(!ctx)return;
    var word=canvas.dataset.pixel==='word', kind=Number(canvas.dataset.pixel);
    var mask=document.createElement('canvas'),m=mask.getContext('2d',{willReadFrequently:true});
    var w=0,h=0,maskPixels=null,visible=false,raf=0,last=0,phase=0;
    function prepare(){
      if(!word)return;
      mask.width=Math.ceil(w);mask.height=Math.ceil(h);
      m.clearRect(0,0,w,h);
      var text='nocturnz',fontSize=100,spacing=-6;
      m.font='500 '+fontSize+'px Manrope, sans-serif';
      var length=Array.from(text).reduce(function(total,c){return total+m.measureText(c).width;},0)+spacing*(text.length-1);
      fontSize=Math.min((w*.975/length)*100,h*1.35); spacing=-fontSize*.06;
      m.font='500 '+fontSize+'px Manrope, sans-serif';
      length=Array.from(text).reduce(function(total,c){return total+m.measureText(c).width;},0)+spacing*(text.length-1);
      var x=(w-length)/2;
      m.fillStyle='#fff';m.textBaseline='alphabetic';
      Array.from(text).forEach(function(c){m.fillText(c,x,h*.91);x+=m.measureText(c).width+spacing;});
      maskPixels=m.getImageData(0,0,mask.width,mask.height).data;
      canvas.parentElement.classList.add('is-rendered');
    }
    function field(x,y){
      // Signed distance to three original diagrams: a soft frame, an ordered
      // signal, and independent paths around a shared centre.
      var a=x-.5,b=y-.5,r=Math.hypot(a,b),angle=Math.atan2(b,a);
      if(kind===1){
        var c=Math.cos(.65),s=Math.sin(.65),u=a*c-b*s,v=a*s+b*c;
        var qx=Math.abs(u)-.25,qy=Math.abs(v)-.31;
        var d=Math.hypot(Math.max(qx,0),Math.max(qy,0))+Math.min(Math.max(qx,qy),0)-.055;
        return Math.exp(-Math.pow(d/.022,2))*(.55+.45*Math.sin(angle+phase*.18));
      }
      if(kind===2){
        var line=Math.round((y-.1)/.115),center=.1+line*.115;
        var offset=Math.sin(line*3.7)*.12;
        var lineY=Math.exp(-Math.pow((y-center)/.009,2));
        var rhythm=.5+.5*Math.sin(x*49+line*4.3+phase*.25);
        var edge=clamp((x-.08-offset)*8)*clamp((.9+offset-x)*8);
        return lineY*rhythm*edge;
      }
      var ellipse=Math.sqrt(Math.pow(a*1.05,2)+Math.pow(b*.82,2));
      var ring=Math.exp(-Math.pow((ellipse-.29)/.03,2));
      var inner=Math.exp(-Math.pow((r-.13)/.024,2));
      return (ring+inner*.65)*(.3+.7*Math.pow(.5+.5*Math.sin(angle*2+phase*.16),2));
    }
    function draw(){
      ctx.clearRect(0,0,w,h);
      var step=word?Math.max(3,Math.min(8,w/152)):6;
      for(var y=step/2;y<h;y+=step)for(var x=step/2;x<w;x+=step){
        var tone;
        if(word){
          var k=(Math.floor(y)*mask.width+Math.floor(x))*4;
          var coverage=maskPixels?maskPixels[k+3]/255:0;
          var light=.5+.5*Math.sin(x/w*13-y/h*3+phase*.85+Math.sin(y/h*4-phase*.3)*.65);
          tone=coverage*(.1+.9*Math.pow(light,.7));
        }else tone=clamp(field(x/w,y/h));
        var size=step*(.12+Math.pow(tone,.65)*.75);
        var opacity=.1+tone*.9;
        ctx.fillStyle='rgba(112,35,241,'+opacity+')';
        ctx.fillRect(x-size/2,y-size/2,size,size);
      }
    }
    function tick(now){raf=0;if(!visible||document.hidden||motion.matches)return;
      if(now-last>66){phase+=Math.min(now-(last||now),100)/1000;draw();last=now;}raf=requestAnimationFrame(tick);}
    function resume(){cancelAnimationFrame(raf);raf=0;last=0;draw();if(visible&&!document.hidden&&!motion.matches)raf=requestAnimationFrame(tick);}
    function resize(){w=canvas.clientWidth;h=canvas.clientHeight;if(!w||!h)return;
      var dpr=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);prepare();resume();}
    new ResizeObserver(resize).observe(canvas);
    new IntersectionObserver(function(entries){visible=entries[0].isIntersecting;resume();}).observe(canvas);
    document.fonts.ready.then(resize);
    document.addEventListener('visibilitychange',resume);motion.addEventListener('change',resume);
  });
})();
