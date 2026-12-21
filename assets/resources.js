/* Downloads block — "টেমপ্লেট, শিট ও স্লাইড" at the end of each day.
   The list lives in data/resources.json (made by tools/downloads/build.py);
   the files are in downloads/dayNN/. The block sits after the lesson, outside
   .md-body, so lesson text and edit mode are untouched. If anything fails,
   the lesson still shows as before. */
(function(){
  var LIST=null, loading=null;
  var LABEL={pptx:'PPTX',xlsx:'XLSX',docx:'DOCX',csv:'CSV'};
  function load(){
    if(LIST) return Promise.resolve(LIST);
    if(loading) return loading;
    loading=fetch('data/resources.json?v=1').then(function(r){ return r.ok?r.json():{}; })
      .catch(function(){ return {}; }).then(function(j){ LIST=j||{}; return LIST; });
    return loading;
  }
  function bn(n){ return String(n).replace(/\d/g,function(d){return '০১২৩৪৫৬৭৮৯'[d];}); }
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function build(k, items){
    var page=document.getElementById('page-'+k); if(!page||!items||!items.length) return;
    if(page.querySelector('.gu-dl')) return;
    var body=page.querySelector('.md-body'); if(!body) return;
    var id='d'+k+'-dl';
    var sec=document.createElement('section');
    sec.className='md gu-dl'; sec.id=id; sec.setAttribute('aria-labelledby',id+'-h');
    var html='<div class="sec-head"><div class="sec-n ic" aria-hidden="true">📥</div><div class="sec-t">'+
      '<div class="sec-k">ডাউনলোড · Day '+k+'</div><h2 id="'+id+'-h">টেমপ্লেট, শিট ও স্লাইড</h2></div></div>'+
      '<p class="gu-dl-intro">ফোনে Google Sheets, Docs, Slides বা Office অ্যাপে খুলবে; কম্পিউটারে Excel, Word, PowerPoint বা Google Drive-এ। '+
      'নিজের কপিতে কাজ করে লিংকটা নিচে "আমার কাজ"-এ জমা দিন।</p><ul class="gu-dl-list">';
    items.forEach(function(it){
      var name=it.f.split('/').pop();
      html+='<li><a class="gu-dl-card k-'+esc(it.k)+'" href="'+esc(it.f)+'" download="'+esc(name)+'">'+
        '<span class="gu-dl-ic" aria-hidden="true">'+(LABEL[it.k]||esc(it.k).toUpperCase())+'</span>'+
        '<span class="gu-dl-b"><span class="gu-dl-t">'+esc(it.t)+'</span><span class="gu-dl-d">'+esc(it.d)+'</span>'+
        '<span class="gu-dl-m">'+esc(it.m)+'</span></span><span class="gu-dl-go" aria-hidden="true">↓</span></a></li>';
    });
    sec.innerHTML=html+'</ul>';
    body.parentNode.insertBefore(sec, body.nextSibling);
    /* a link to it in the day's index at the top */
    var idx=page.querySelector('.day-index .idx-parts')||page.querySelector('.day-index');
    if(idx&&!idx.querySelector('.gu-dl-idx')){
      var p=document.createElement('div'); p.className='idx-part gu-dl-idx gu-single'; p.style.setProperty('--pc','#3FD4C6');
      p.innerHTML='<div class="idx-part-head" tabindex="0" role="button"><span class="idx-part-label">📥</span>'+
        '<span class="idx-part-title">ডাউনলোড — টেমপ্লেট, শিট ও স্লাইড ('+bn(items.length)+')</span></div>'+
        '<div class="idx-chips"><a href="#" class="idx-chip" aria-label="দেখুন">দেখুন →</a></div>';
      var go=function(e){ if(e) e.preventDefault(); sec.scrollIntoView({behavior:'smooth',block:'start'}); };
      p.querySelector('.idx-part-head').onclick=go; p.querySelector('.idx-chip').onclick=go;
      idx.appendChild(p);
    }
  }
  function onDay(e){
    var k=e&&e.detail; if(!k) return;
    load().then(function(L){ build(k, L[k]); });
  }
  window.addEventListener('day-ready', onDay);
  /* a day opened before this script ran */
  var active=document.querySelector('.day-page.active');
  if(active){ var m=/^page-(\d\d)$/.exec(active.id); if(m) onDay({detail:m[1]}); }
})();
