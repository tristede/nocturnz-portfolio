(function(){
  'use strict';
  var reduce=matchMedia('(prefers-reduced-motion: reduce)');

  // A decorative editor selection frames the portfolio word.
  var headline=document.getElementById('folio-title');
  var selection=headline&&headline.querySelector('.folio-selection');
  if(selection){
    var targets=Array.from(headline.querySelectorAll('[data-folio-selection]'));
    var label=selection.querySelector('.selection-label');
    var active=targets.length-1,selectionTimer=0,selectionVisible=false;
    function placeSelection(instant){
      var skipTransition=instant===true||!selection.classList.contains('is-ready');
      if(skipTransition)selection.style.transition='none';
      var bounds=headline.getBoundingClientRect();
      var target=targets[active].getBoundingClientRect();
      selection.style.width=(target.width+12)+'px';
      selection.style.height=(target.height+8)+'px';
      selection.style.transform='translate3d('+(target.left-bounds.left-6)+'px,'+(target.top-bounds.top-4)+'px,0)';
      label.textContent=targets[active].dataset.folioSelection;
      selection.classList.add('is-ready');
      if(skipTransition)requestAnimationFrame(function(){requestAnimationFrame(function(){selection.style.transition='';});});
    }
    function scheduleSelection(){
      clearTimeout(selectionTimer);
      if(targets.length<2||reduce.matches||!selectionVisible||document.hidden)return;
      selectionTimer=setTimeout(function(){active=(active+1)%targets.length;placeSelection();scheduleSelection();},3800);
    }
    targets.forEach(function(target,index){target.addEventListener('pointerenter',function(){active=index;placeSelection();scheduleSelection();});});
    new ResizeObserver(function(){placeSelection(true);}).observe(headline);
    new IntersectionObserver(function(entries){selectionVisible=entries[0].isIntersecting;placeSelection(true);scheduleSelection();}).observe(headline);
    if(document.fonts)document.fonts.ready.then(function(){placeSelection(true);});
    reduce.addEventListener('change',scheduleSelection);
    document.addEventListener('visibilitychange',scheduleSelection);
  }
  var frame=document.getElementById('live-preview');
  var open=document.getElementById('preview-open');
  var caption=document.getElementById('preview-caption');
  var views={
    site:{src:'../demo/?v=20261201',title:'Portfolio de démonstration Nocturnz',caption:'Explorez le site ou passez côté édition.'},
    editor:{src:'../demo/admin.html?v=20261201-blue',title:'Éditeur visuel du sandbox Nocturnz',caption:'Essayez l’éditeur. Les changements restent dans cet onglet.'}
  };
  document.querySelectorAll('[data-preview]').forEach(function(button){
    button.addEventListener('click',function(){
      if(button.getAttribute('aria-pressed')==='true')return;
      var view=views[button.dataset.preview];
      document.querySelectorAll('[data-preview]').forEach(function(item){item.setAttribute('aria-pressed',String(item===button));});
      frame.src=view.src;frame.title=view.title;open.href=view.src;caption.textContent=view.caption;
    });
  });

  var cfg={email:'',formulaire:''};
  var form=document.getElementById('portfolio-request');
  var status=document.getElementById('request-status');
  var submit=document.getElementById('request-submit');
  var configuration=fetch('../config.json',{cache:'no-cache'}).then(function(response){if(!response.ok)throw new Error('Configuration indisponible');return response.json();}).then(function(data){
    cfg=data;if(cfg.formulaire)submit.textContent='Envoyer mon message';
  }).catch(function(){status.textContent='Le formulaire est temporairement indisponible. Réessayez en rechargeant la page.';submit.disabled=true;});
  form.addEventListener('submit',async function(event){
    event.preventDefault();await configuration;
    if(!cfg.email&&!cfg.formulaire)return;
    var data={nom:form.elements.nom.value.trim(),email:form.elements.email.value.trim(),message:form.elements.message.value.trim()};
    if(!data.nom||!data.email||!data.message){status.textContent='Complétez votre nom, votre adresse et votre message.';return;}
    if(!cfg.formulaire){
      var subject='Demande de portfolio — '+data.nom;
      var body='Nom : '+data.nom+'\nEmail : '+data.email+'\n\n'+data.message;
      location.href='mailto:'+cfg.email+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(body);
      status.textContent='Votre messagerie s’ouvre avec le message prêt à envoyer.';return;
    }
    submit.disabled=true;status.textContent='Envoi en cours…';
    try{
      var result=await fetch(cfg.formulaire,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
      if(!result.ok)throw new Error('Envoi refusé');form.reset();status.textContent='Message envoyé. Adam vous répondra pour en discuter.';
    }catch(error){status.textContent='Le message n’a pas pu être envoyé. Réessayez dans quelques instants.';}
    finally{submit.disabled=false;}
  });

  // Slow water contours: a lightweight line drawing, stopped offscreen.
  var canvas=document.querySelector('.water-field');
  var ctx=canvas&&canvas.getContext('2d');
  if(!ctx)return;
  var w=0,h=0,raf=0,visible=false,last=0,phase=0;
  function draw(){
    if(!w||!h)return;
    ctx.clearRect(0,0,w,h);
    var scale=Math.min(w,h);
    for(var family=0;family<2;family++){
      var cx=w*(family?.12:.87),cy=h*(family?.86:.22);
      for(var line=0;line<42;line++){
        var radius=scale*(.13+line*.014);
        var alpha=.025+Math.pow(Math.sin(line*.095),2)*.085;
        ctx.strokeStyle='rgba(137,216,218,'+alpha+')';ctx.lineWidth=.65;
        ctx.beginPath();
        for(var step=0;step<=140;step++){
          var angle=step/140*Math.PI*2;
          var ripple=1+.09*Math.sin(angle*3+line*.1+phase*.12)+.045*Math.sin(angle*7-phase*.08);
          var x=cx+Math.cos(angle)*radius*ripple*(family?1.25:1.55);
          var y=cy+Math.sin(angle)*radius*ripple*.65;
          var tilt=family?.15:-.32;
          var rx=cx+(x-cx)*Math.cos(tilt)-(y-cy)*Math.sin(tilt);
          var ry=cy+(x-cx)*Math.sin(tilt)+(y-cy)*Math.cos(tilt);
          if(step===0)ctx.moveTo(rx,ry);else ctx.lineTo(rx,ry);
        }
        ctx.closePath();ctx.stroke();
      }
    }
  }
  function tick(now){raf=0;if(!visible||document.hidden||reduce.matches)return;
    if(now-last>65){phase+=Math.min(now-(last||now),100)/1000;draw();last=now;}raf=requestAnimationFrame(tick);
  }
  function resume(){cancelAnimationFrame(raf);raf=0;last=0;draw();if(visible&&!document.hidden&&!reduce.matches)raf=requestAnimationFrame(tick);}
  new ResizeObserver(function(){w=canvas.clientWidth;h=canvas.clientHeight;var dpr=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);resume();}).observe(canvas);
  new IntersectionObserver(function(entries){visible=entries[0].isIntersecting;resume();}).observe(canvas);
  reduce.addEventListener('change',resume);document.addEventListener('visibilitychange',resume);
})();
