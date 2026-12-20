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

  /* Every part of the day gets the same header card, numbered the way the
     "এই দিনের সূচিপত্র" index numbers it (Part 1, Part 2 …):
     - "৩. তিন প্রেক্ষাপটের যোগাযোগ" → tile "৩" + title
     - a part with no number ("আজকের ল্যাব ও কাজ") → an icon tile, still counted
     - the reference list at the end → a link tile, labelled "আরও শিখুন"
     Idempotent: a section that was edited and saved with the wrapper is left as it is. */
  var ICONS=[[/রেফারেন্স/,'🔗'],[/প্রম্পট/,'💬'],[/ল্যাব|হাতে-কলমে|অনুশীলন/,'🧪'],[/যাচাই|কুইজ|পরীক্ষা/,'✅'],
    [/পাঁচটা কথা|মূল কথা|সারসংক্ষেপ|সারাংশ/,'💡'],[/পর্যালোচনা|চেকলিস্ট/,'📋'],[/ভুল/,'⚠️']];
  function iconFor(t){ for(var i=0;i<ICONS.length;i++){ if(ICONS[i][0].test(t)) return ICONS[i][1]; } return '✦'; }
  function isRef(t){ return /^\s*রেফারেন্স/.test(t); }
  var NUM=/^\s*([০-৯0-9]{1,2})[.।)]\s*/;
  function decorate(page){
    var hs=[].slice.call(page.querySelectorAll('.md-body h2'));
    var parts=hs.filter(function(h){ return !isRef(h.textContent); });
    var total=bn(parts.length);
    hs.forEach(function(h){
      if(h.parentNode.classList.contains('sec-t')) return;
      var txt=h.textContent, ref=isRef(txt), m=NUM.exec(txt), tile, kick, num;
      if(ref){ tile='🔗'; kick='আরও শিখুন'; num='';
        var sec=h.closest('.cb-sec'); if(sec) sec.classList.add('gu-refs'); }
      else{
        num=bn(parts.indexOf(h)+1);
        if(m){ var tn=h.firstChild;
          if(tn&&tn.nodeType===3&&tn.nodeValue.indexOf(m[1])>=0){ tn.nodeValue=tn.nodeValue.replace(NUM,''); num=m[1]; } else m=null; }
        tile=m?num:iconFor(txt); kick='অংশ '+num+' / '+total;
      }
      var head=document.createElement('div'); head.className='sec-head';
      head.innerHTML='<div class="sec-n'+(m?'':' ic')+'" aria-hidden="true"></div><div class="sec-t"><div class="sec-k"></div></div>';
      head.querySelector('.sec-n').textContent=tile; head.dataset.n=num;
      head.querySelector('.sec-k').textContent=kick;
      h.parentNode.insertBefore(head,h);
      head.querySelector('.sec-t').appendChild(h);
    });
    /* a part whose only link is the generic "দেখুন →" gets a compact arrow (theme.css) */
    page.querySelectorAll('.idx-part').forEach(function(p){
      var c=p.querySelectorAll('.idx-chip');
      if(c.length===1&&/^\s*দেখুন\s*→?\s*$/.test(c[0].textContent)){ p.classList.add('gu-single'); c[0].setAttribute('aria-label','দেখুন'); }
    });
    /* the lesson opens with "Day NN — title", the same words as the hero right above it */
    var h1=page.querySelector('.md-body h1');
    if(h1&&/^\s*Day\s*\d+\s*[—–-]/.test(h1.textContent)) h1.classList.add('gu-dup');
    /* the key/value table under it has an empty header row */
    page.querySelectorAll('.md-body table').forEach(function(t){
      var th=t.querySelectorAll('thead th');
      if(th.length&&[].every.call(th,function(c){return !c.textContent.trim();})) t.classList.add('gu-meta');
    });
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
      var n=h.closest('.sec-head'); var sn=n?(n.dataset.n||n.querySelector('.sec-n').textContent):''; var num=/^[০-৯0-9]{1,2}$/.test(sn)?sn+'. ':'';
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
