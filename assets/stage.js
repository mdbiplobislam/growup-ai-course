/* Classroom Stage — small helpers for teaching from a projector or Smart TV.
   - a reading-progress bar along the top
   - section headers: "৩. শিরোনাম" becomes a numeral tile + title
   - an on-this-page rail with a dot per section (wide screens)
   - projector mode (button in the top bar, or press P): hides the day list,
     widens the page and enlarges all text. Remembered on this device.
   Nothing here is needed for the content to work; if it fails, the page is still complete. */
(function(){
  var KEY='gu-stage';
  var BN='০১২৩৪৫৬৭৮৯';
  function bn(n){return String(n).replace(/\d/g,function(d){return BN[d];});}

  var bar=document.createElement('div'); bar.id='gu-prog'; document.body.appendChild(bar);

  function setStage(on){
    document.body.classList.toggle('stage',on);
    try{localStorage.setItem(KEY,on?'1':'0');}catch(e){}
    var b=document.querySelector('.gu-stagebtn');
    if(b){b.setAttribute('aria-pressed',on?'true':'false');b.querySelector('.lb').textContent=on?'প্রজেক্টর মোড বন্ধ':'প্রজেক্টর মোড';}
  }
  var saved=null; try{saved=localStorage.getItem(KEY);}catch(e){}
  if(saved==='1') document.body.classList.add('stage');

  function addButton(){
    var nb=document.querySelector('.topbar .nav-btns');
    if(!nb||nb.querySelector('.gu-stagebtn')) return;
    var b=document.createElement('button');
    b.type='button'; b.className='gu-stagebtn'; b.title='প্রজেক্টর মোড (কীবোর্ডে P)';
    b.innerHTML='<span aria-hidden="true">📽️</span><span class="lb"></span>';
    b.onclick=function(){setStage(!document.body.classList.contains('stage'));buildRail();};
    nb.insertBefore(b,nb.firstChild);
    setStage(document.body.classList.contains('stage'));
  }

  /* "৩. তিন প্রেক্ষাপটের যোগাযোগ" → tile "৩" + h2 text. Idempotent: an edited section that
     was saved with the wrapper is left as it is. */
  function decorate(page){
    var hs=page.querySelectorAll('.md-body h2'), total=bn(countNumbered(page));
    hs.forEach(function(h){
      if(h.parentNode.classList.contains('sec-t')) return;
      var m=/^\s*([০-৯0-9]{1,2})[.।)]\s*/.exec(h.textContent);
      if(!m) return;
      var tn=h.firstChild; // strip the number from the first text node only
      if(!tn||tn.nodeType!==3||tn.nodeValue.indexOf(m[1])<0) return;
      tn.nodeValue=tn.nodeValue.replace(/^\s*[০-৯0-9]{1,2}[.।)]\s*/,'');
      var head=document.createElement('div'); head.className='sec-head';
      head.innerHTML='<div class="sec-n" aria-hidden="true">'+m[1]+'</div><div class="sec-t"><div class="sec-k">অংশ '+m[1]+' / '+total+'</div></div>';
      h.parentNode.insertBefore(head,h);
      head.querySelector('.sec-t').appendChild(h);
    });
  }
  function countNumbered(page){
    var n=0; page.querySelectorAll('.md-body h2').forEach(function(h){
      if(/^\s*[০-৯0-9]{1,2}[.।)]/.test(h.textContent)||h.parentNode.classList.contains('sec-t')) n++; });
    return n;
  }

  var rail=null, links=[], targets=[];
  function buildRail(){
    var main=document.querySelector('.main'); if(!main) return;
    var page=document.querySelector('.day-page.active');
    if(!rail){ rail=document.createElement('nav'); rail.id='gu-rail'; rail.setAttribute('aria-label','এই পাতায়'); main.appendChild(rail); }
    links=[]; targets=[];
    if(!page){ document.body.classList.remove('has-rail'); rail.innerHTML=''; return; }
    var hs=[].slice.call(page.querySelectorAll('.md-body h2'));
    if(hs.length<2){ document.body.classList.remove('has-rail'); rail.innerHTML=''; return; }
    var html='<div class="rt">এই পাতায়</div>';
    hs.forEach(function(h,i){
      var n=h.closest('.sec-head'); var num=n?n.querySelector('.sec-n').textContent+'. ':'';
      html+='<a href="#" data-i="'+i+'"><span class="d"></span><span>'+num+h.textContent.replace(/^Day \d+ — /,'শুরু · ')+'</span></a>';
      targets.push(n||h);
    });
    rail.innerHTML=html;
    links=[].slice.call(rail.querySelectorAll('a'));
    links.forEach(function(a){a.onclick=function(e){e.preventDefault();targets[+a.dataset.i].scrollIntoView({behavior:'smooth',block:'start'});};});
    document.body.classList.add('has-rail');
    onScroll();
  }

  var ticking=false;
  function onScroll(){
    if(ticking) return; ticking=true;
    requestAnimationFrame(function(){
      ticking=false;
      var h=document.documentElement, max=h.scrollHeight-h.clientHeight;
      bar.style.width=(max>0?Math.min(100,h.scrollTop/max*100):0)+'%';
      if(!links.length) return;
      var cur=0, y=120;
      for(var i=0;i<targets.length;i++){ if(targets[i].getBoundingClientRect().top<y) cur=i; }
      links.forEach(function(a,i){a.classList.toggle('on',i===cur);});
      var on=links[cur]; if(on&&rail.scrollHeight>rail.clientHeight){
        var r=on.getBoundingClientRect(), rr=rail.getBoundingClientRect();
        if(r.top<rr.top||r.bottom>rr.bottom) on.scrollIntoView({block:'nearest'});
      }
    });
  }
  window.addEventListener('scroll',onScroll,{passive:true});
  window.addEventListener('resize',onScroll);

  window.addEventListener('nav-ready',addButton);
  /* cms.js wraps showDay on DOMContentLoaded and splits the page into sections after the day
     renders. Wrap after it (our listener is registered later), so headers are decorated last. */
  /* wide tables scroll inside their own box on a phone instead of pushing the whole page sideways */
  function wrapTables(page){
    page.querySelectorAll('table').forEach(function(t){
      var p=t.parentNode; if(!p||p.classList.contains('tbl-scroll')) return;
      for(var a=p;a&&a!==page;a=a.parentNode){ if(a.classList&&(a.classList.contains('tr-scroll')||a.classList.contains('tbl-scroll'))) return; }
      var w=document.createElement('div'); w.className='tbl-scroll'; w.tabIndex=0; w.setAttribute('role','region'); w.setAttribute('aria-label','টেবিল');
      p.insertBefore(w,t); w.appendChild(t);
    });
  }
  function afterDay(){
    addButton();
    var page=document.querySelector('.day-page.active');
    if(page){ decorate(page); wrapTables(page); }
    buildRail();
  }
  function hook(){
    var _sd=window.showDay, _sh=window.showHome;
    if(typeof _sd==='function') window.showDay=function(){ return Promise.resolve(_sd.apply(this,arguments)).then(function(r){ afterDay(); return r; }); };
    if(typeof _sh==='function') window.showHome=function(){ var r=_sh.apply(this,arguments); buildRail(); return r; };
    // a day opened from the URL may already be on screen
    setTimeout(function(){ if(document.querySelector('.day-page.active .cb-sec')) afterDay(); },0);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',hook); else hook();

  document.addEventListener('keydown',function(e){
    if(e.ctrlKey||e.metaKey||e.altKey) return;
    var t=e.target; if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    if(e.key==='p'||e.key==='P'){ setStage(!document.body.classList.contains('stage')); buildRail(); }
  });
})();
