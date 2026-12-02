/* ===== GrowUp AI LMS — trainer dashboard ===== */
(function(){
'use strict';
var db=window.LMS_DB, TOTAL=LMS_CONFIG.totalDays;
var root=document.getElementById('tr-root');
var S={me:null,batches:[],batch:null,people:[],progress:[],quiz:[],subs:[],att:[],titles:{},tab:'roster',date:today(),subFilter:'pending'};

function today(){ return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Dhaka'}).format(new Date()); }
function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function bn(n){ return String(n).replace(/[0-9]/g,function(d){return '০১২৩৪৫৬৭৮৯'[d];}); }
function pad(n){ return (n<10?'0':'')+n; }
function toast(m){ var t=document.getElementById('lms-toast'); if(!t){t=document.createElement('div');t.id='lms-toast';document.body.appendChild(t);} t.textContent=m;t.classList.add('show');clearTimeout(t._h);t._h=setTimeout(function(){t.classList.remove('show');},2200); }
function fail(r){ if(r&&r.error){ toast('❌ '+r.error.message); return true; } return false; }

/* ---------- boot ---------- */
db.auth.getSession().then(function(r){
  var s=r.data.session;
  if(!s){ root.innerHTML='<div class="tr-msg">প্রথমে <a href="./">কোর্স সাইটে লগইন</a> করুন।</div>'; return; }
  return db.from('profiles').select('*').eq('id',s.user.id).single().then(function(p){
    if(!p.data||p.data.role!=='trainer'){ root.innerHTML='<div class="tr-msg">এই পাতাটি শুধু প্রশিক্ষকের জন্য। <a href="./">কোর্সে ফিরুন</a></div>'; return; }
    S.me=p.data;
    return Promise.all([fetch('data/nav.json').then(function(r){return r.json();}).catch(function(){return {titles:{}};}), loadBatches()])
      .then(function(x){ S.titles=x[0].titles||{}; return loadBatch(); });
  });
});

function loadBatches(){
  return db.from('batches').select('*').order('created_at').then(function(r){
    S.batches=r.data||[];
    var keep=S.batch&&S.batches.filter(function(b){return b.id===S.batch.id;})[0];
    S.batch=keep||S.batches.filter(function(b){return b.active;})[0]||S.batches[0]||null;
  });
}
function loadBatch(){
  if(!S.batch){ S.people=[]; return Promise.resolve(render()); }
  return db.from('profiles').select('*').eq('batch_id',S.batch.id).eq('role','trainee').order('full_name').then(function(r){
    S.people=r.data||[]; var ids=S.people.map(function(p){return p.id;});
    if(!ids.length){ S.progress=S.quiz=S.subs=S.att=[]; return render(); }
    return Promise.all([
      db.from('progress').select('user_id,day').in('user_id',ids),
      db.from('quiz_attempts').select('user_id,day,score,total').in('user_id',ids),
      db.from('submissions').select('*').in('user_id',ids).order('updated_at',{ascending:false}),
      db.from('attendance').select('*').in('user_id',ids)
    ]).then(function(x){ S.progress=x[0].data||[]; S.quiz=x[1].data||[]; S.subs=x[2].data||[]; S.att=x[3].data||[]; render(); });
  });
}

/* ---------- per-trainee stats ---------- */
function stats(uid){
  var done=S.progress.filter(function(x){return x.user_id===uid;}).length;
  var best={}; S.quiz.forEach(function(q){ if(q.user_id!==uid) return; var p=q.score/q.total; if(best[q.day]==null||p>best[q.day]) best[q.day]=p; });
  var qv=Object.keys(best).map(function(k){return best[k];});
  var sub=S.subs.filter(function(s){return s.user_id===uid;});
  var att=S.att.filter(function(a){return a.user_id===uid;});
  var present=att.filter(function(a){return a.status!=='absent';}).length;
  return { done:done, quiz:qv.length?Math.round(qv.reduce(function(a,b){return a+b;},0)/qv.length*100):null, quizN:qv.length,
    comp:sub.filter(function(s){return s.status==='competent';}).length, pend:sub.filter(function(s){return s.status==='pending';}).length,
    nyc:sub.filter(function(s){return s.status==='not_yet_competent';}).length, att:att.length?Math.round(present/att.length*100):null, attN:att.length, best:best, subs:sub };
}
function person(uid){ return S.people.filter(function(p){return p.id===uid;})[0]||{}; }

/* ---------- render ---------- */
function render(){
  var pend=S.subs.filter(function(s){return s.status==='pending';}).length;
  root.innerHTML=
   '<header class="tr-top"><div class="tr-brand">📋 ট্রেইনার ড্যাশবোর্ড <span>GrowUp AI LMS</span></div>'+
   '<div class="tr-batch">'+(S.batches.length?'<select id="tr-bsel">'+S.batches.map(function(b){return '<option value="'+b.id+'"'+(S.batch&&b.id===S.batch.id?' selected':'')+'>'+esc(b.name)+(b.active?'':' (বন্ধ)')+'</option>';}).join('')+'</select>':'')+
   '<a href="./" class="lu-btn">← কোর্স</a><a href="#" class="lu-btn" data-a="out">লগআউট</a></div></header>'+
   '<nav class="tr-tabs">'+tab('roster','👥 রোস্টার ও অগ্রগতি')+tab('att','📅 উপস্থিতি')+tab('review','📝 Job Sheet রিভিউ'+(pend?' <b>'+bn(pend)+'</b>':''))+tab('batch','⚙️ ব্যাচ সেটিংস')+'</nav>'+
   '<main class="tr-main">'+(S.batch?view():batchView())+'</main><div id="tr-modal"></div>';
}
function tab(k,l){ return '<a href="#" data-tab="'+k+'" class="'+(S.tab===k?'on':'')+'">'+l+'</a>'; }
function view(){ return S.tab==='att'?attView():S.tab==='review'?reviewView():S.tab==='batch'?batchView():rosterView(); }

function rosterView(){
  if(!S.people.length) return '<div class="tr-empty">এই ব্যাচে এখনো কোনো শিক্ষার্থী নেই। তাদের <b>'+esc(location.origin+location.pathname.replace(/trainer\.html$/,''))+'</b> লিংক আর ব্যাচ কোড <b>'+esc(S.batch.join_code)+'</b> দিন।</div>';
  var rows=S.people.map(function(p){ var s=stats(p.id);
    return '<tr><td><a href="#" data-a="detail" data-id="'+p.id+'"><b>'+esc(p.full_name||'(নাম নেই)')+'</b></a><div class="sm">'+esc(p.email)+' · '+esc(p.phone)+'</div></td>'+
      '<td><div class="mini"><span style="width:'+Math.round(s.done/TOTAL*100)+'%"></span></div>'+bn(s.done)+'/'+bn(TOTAL)+'</td>'+
      '<td>'+(s.quiz==null?'—':bn(s.quiz)+'%')+'</td><td class="ok">'+bn(s.comp)+'</td><td class="pend">'+bn(s.pend)+'</td><td class="nyc">'+bn(s.nyc)+'</td>'+
      '<td>'+(s.att==null?'—':bn(s.att)+'%')+'</td>'+
      '<td><a href="#" class="lu-btn" data-a="cert" data-id="'+p.id+'">🎓 সার্টিফিকেট</a></td></tr>'; }).join('');
  return '<div class="tr-bar"><div><b>'+bn(S.people.length)+'</b> জন শিক্ষার্থী · খোলা আছে Day '+bn(S.batch.unlocked_through)+' পর্যন্ত</div>'+
    '<div><a href="#" class="lu-btn" data-a="csv">⬇ CSV এক্সপোর্ট</a> <a href="#" class="lu-btn" data-a="reload">↻ রিফ্রেশ</a></div></div>'+
    '<div class="tr-scroll"><table class="tr-tbl"><thead><tr><th>শিক্ষার্থী</th><th>অগ্রগতি</th><th>কুইজ গড়</th><th>Competent</th><th>অপেক্ষায়</th><th>NYC</th><th>উপস্থিতি</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>';
}

function attView(){
  var map={}; S.att.forEach(function(a){ if(a.date===S.date) map[a.user_id]=a.status; });
  var c={present:0,late:0,absent:0}; Object.keys(map).forEach(function(k){c[map[k]]++;});
  return '<div class="tr-bar"><div>তারিখ: <input type="date" id="tr-date" value="'+S.date+'"> · উপস্থিত '+bn(c.present)+' · দেরি '+bn(c.late)+' · অনুপস্থিত '+bn(c.absent)+' · বাকি '+bn(S.people.length-Object.keys(map).length)+'</div>'+
    '<div><a href="#" class="lu-btn" data-a="allp">বাকি সবাই উপস্থিত</a></div></div>'+
    (S.people.length?'<div class="tr-att">'+S.people.map(function(p){ var st=map[p.id]||'';
      return '<div class="ta-row"><div><b>'+esc(p.full_name)+'</b><div class="sm">'+esc(p.phone)+'</div></div><div class="ta-btns">'+
        ['present','late','absent'].map(function(k){ return '<button data-a="att" data-id="'+p.id+'" data-s="'+k+'" class="'+k+(st===k?' on':'')+'">'+({present:'উপস্থিত',late:'দেরি',absent:'অনুপস্থিত'})[k]+'</button>'; }).join('')+
        '</div></div>'; }).join('')+'</div>':'<div class="tr-empty">কোনো শিক্ষার্থী নেই।</div>');
}

function reviewView(){
  var list=S.subs.filter(function(s){ return S.subFilter==='all'||s.status===S.subFilter; });
  var f=function(k,l){ return '<a href="#" data-a="sf" data-s="'+k+'" class="chip'+(S.subFilter===k?' on':'')+'">'+l+'</a>'; };
  return '<div class="tr-bar"><div>'+f('pending','⏳ অপেক্ষায়')+f('not_yet_competent','🔁 NYC')+f('competent','✅ Competent')+f('all','সব')+'</div><div>'+bn(list.length)+'টি</div></div>'+
   (list.length?list.map(function(s){ var p=person(s.user_id);
     return '<div class="rv-card '+s.status+'"><div class="rv-h"><div><b>'+esc(p.full_name)+'</b> · Day '+s.day+' — '+esc(S.titles[s.day]||'')+'</div><div class="sm">'+new Date(s.updated_at).toLocaleString('bn-BD',{timeZone:'Asia/Dhaka'})+'</div></div>'+
       '<div class="rv-l">🔗 <a href="'+esc(s.link)+'" target="_blank" rel="noopener noreferrer">'+esc(s.link)+'</a></div>'+
       (s.note?'<div class="rv-n">'+esc(s.note)+'</div>':'')+
       '<textarea id="fb-'+s.id+'" rows="2" placeholder="মন্তব্য / ফিডব্যাক (শিক্ষার্থী দেখতে পাবে)">'+esc(s.feedback)+'</textarea>'+
       '<div class="rv-b"><button data-a="rv" data-id="'+s.id+'" data-s="competent" class="ok">✅ Competent</button>'+
       '<button data-a="rv" data-id="'+s.id+'" data-s="not_yet_competent" class="nyc">🔁 Not Yet Competent</button>'+
       (s.status!=='pending'?'<button data-a="rv" data-id="'+s.id+'" data-s="pending">⏳ অপেক্ষায় ফেরত</button>':'')+'</div></div>';
   }).join(''):'<div class="tr-empty">এই ফিল্টারে কোনো জমা নেই।</div>');
}

function batchView(){
  var b=S.batch;
  return (b?'<div class="bs-card"><h3>'+esc(b.name)+'</h3>'+
    '<label>ব্যাচের নাম<input id="bs-name" value="'+esc(b.name)+'"></label>'+
    '<label>ব্যাচ কোড (শিক্ষার্থী সাইন-আপে দেবে)<input id="bs-code" value="'+esc(b.join_code)+'"></label>'+
    '<label>শুরুর তারিখ<input type="date" id="bs-start" value="'+esc(b.start_date||'')+'"></label>'+
    '<label>শিক্ষার্থীদের জন্য খোলা: Day <b id="bs-ulv">'+bn(b.unlocked_through)+'</b> পর্যন্ত<input type="range" id="bs-ul" min="0" max="'+TOTAL+'" value="'+b.unlocked_through+'"></label>'+
    '<label class="ck"><input type="checkbox" id="bs-active"'+(b.active?' checked':'')+'> সক্রিয় (নতুন সাইন-আপ নেওয়া হবে)</label>'+
    '<button class="lp-btn" data-a="bsave">সংরক্ষণ</button></div>':'')+
    '<div class="bs-card"><h3>＋ নতুন ব্যাচ</h3><label>নাম<input id="nb-name" placeholder="GrowUp AI Batch 02"></label><label>কোড<input id="nb-code" placeholder="GROWUP-B02"></label>'+
    '<button class="lp-btn" data-a="bnew">ব্যাচ তৈরি</button></div>';
}

/* ---------- detail + certificate ---------- */
function detail(uid){
  var p=person(uid), s=stats(uid), done={}; S.progress.forEach(function(x){ if(x.user_id===uid) done[x.day]=1; });
  var sub={}; s.subs.forEach(function(x){sub[x.day]=x.status;});
  var cells=''; for(var i=1;i<=TOTAL;i++){ var k=pad(i);
    cells+='<div class="dc'+(done[k]?' d':'')+(sub[k]?' '+sub[k]:'')+'" title="Day '+k+' — '+esc(S.titles[k]||'')+(s.best[k]!=null?' · কুইজ '+Math.round(s.best[k]*100)+'%':'')+'">'+k+'</div>'; }
  modal('<h3>'+esc(p.full_name)+'</h3><div class="sm">'+esc(p.email)+' · '+esc(p.phone)+'</div>'+
    '<div class="dgrid">'+cells+'</div><div class="sm legend"><span class="dc d">✓</span> সম্পন্ন <span class="dc competent">J</span> Competent <span class="dc pending">J</span> অপেক্ষায় <span class="dc not_yet_competent">J</span> NYC</div>'+
    '<p>সম্পন্ন '+bn(s.done)+' দিন · কুইজ গড় '+(s.quiz==null?'—':bn(s.quiz)+'%')+' · Competent '+bn(s.comp)+' · উপস্থিতি '+(s.att==null?'—':bn(s.att)+'% ('+bn(s.attN)+' দিন)')+'</p>');
}
function modal(h){ var m=document.getElementById('tr-modal'); m.innerHTML='<div class="md-ov" data-a="close"></div><div class="md-box"><a href="#" class="md-x" data-a="close">✕</a>'+h+'</div>'; }
function cert(uid){
  var p=person(uid), s=stats(uid), w=window.open('','_blank'); if(!w){ toast('পপ-আপ ব্লক হয়েছে — অনুমতি দিন'); return; }
  var date=new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'Asia/Dhaka'}).format(new Date());
  w.document.write('<!doctype html><html><head><meta charset="utf-8"><title>Certificate — '+esc(p.full_name)+'</title><style>'+
   '@page{size:A4 landscape;margin:0}body{margin:0;font-family:Georgia,"Noto Serif Bengali",serif;background:#eef1f8}'+
   '.c{width:297mm;height:210mm;box-sizing:border-box;padding:18mm;background:#fff;margin:0 auto;position:relative}'+
   '.f{border:3px solid #4f8cff;outline:1px solid #a06cf0;outline-offset:-10px;height:100%;box-sizing:border-box;padding:16mm 20mm;text-align:center}'+
   'h1{font-size:38px;letter-spacing:.06em;margin:8px 0 2px;color:#1f2340}.k{letter-spacing:.3em;font-size:13px;color:#6b6f88;text-transform:uppercase}'+
   '.n{font-size:40px;margin:22px 0 8px;color:#4f3bd1;font-style:italic}.t{font-size:16px;line-height:1.7;color:#37352f;max-width:200mm;margin:0 auto}'+
   '.st{display:flex;justify-content:center;gap:28px;margin:20px 0;font-family:system-ui;font-size:13px;color:#5b5f73}.st b{display:block;font-size:20px;color:#1f2340}'+
   '.sg{display:flex;justify-content:space-between;margin-top:26px;font-family:system-ui;font-size:13px;color:#37352f}.sg div{border-top:1px solid #999;padding-top:6px;min-width:60mm}'+
   '@media print{body{background:#fff}.np{display:none}}</style></head><body>'+
   '<div class="np" style="text-align:center;padding:10px;font-family:system-ui"><button onclick="print()">🖨 প্রিন্ট / PDF সংরক্ষণ</button></div>'+
   '<div class="c"><div class="f"><div class="k">GrowUp AI · Certificate of Completion</div><h1>AI Based Basic Technology Training</h1>'+
   '<div class="k" style="margin-top:6px">50-Day Programme · 228 Contact Hours · '+esc(S.batch.name)+'</div>'+
   '<div class="n">'+esc(p.full_name)+'</div>'+
   '<div class="t">has completed the GrowUp AI training programme covering AI essentials, AI productivity tools, and AI-assisted freelancing practice.</div>'+
   '<div class="st"><div><b>'+s.done+' / '+TOTAL+'</b>days completed</div><div><b>'+s.comp+'</b>job sheets competent</div><div><b>'+(s.quiz==null?'—':s.quiz+'%')+'</b>average quiz score</div><div><b>'+(s.att==null?'—':s.att+'%')+'</b>attendance</div></div>'+
   '<div class="sg"><div>Md Biplob<br>Trainer, GrowUp AI</div><div>Date: '+date+'</div></div></div></div></body></html>');
  w.document.close();
}

function csv(){
  var head=['Name','Email','Phone','Days completed','Quiz average %','Quizzes taken','Competent','Pending','Not yet competent','Attendance %','Attendance days'];
  var rows=S.people.map(function(p){ var s=stats(p.id); return [p.full_name,p.email,p.phone,s.done,s.quiz==null?'':s.quiz,s.quizN,s.comp,s.pend,s.nyc,s.att==null?'':s.att,s.attN]; });
  var txt='﻿'+[head].concat(rows).map(function(r){ return r.map(function(c){ c=String(c==null?'':c); if(/^[=+\-@]/.test(c)) c="'"+c; return '"'+c.replace(/"/g,'""')+'"'; }).join(','); }).join('\r\n');
  var a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([txt],{type:'text/csv;charset=utf-8'}));
  a.download=(S.batch.name||'batch').replace(/\s+/g,'-')+'-'+today()+'.csv'; a.click();
}

/* ---------- events ---------- */
document.addEventListener('click',function(e){
  var t=e.target.closest('[data-tab],[data-a]'); if(!t) return;
  if(t.dataset.tab){ e.preventDefault(); S.tab=t.dataset.tab; render(); return; }
  var a=t.dataset.a, id=t.dataset.id; if(t.tagName==='A') e.preventDefault();
  if(a==='out') db.auth.signOut().then(function(){ location.href='./'; });
  else if(a==='reload') loadBatch().then(function(){toast('↻ হালনাগাদ');});
  else if(a==='csv') csv();
  else if(a==='detail') detail(id);
  else if(a==='cert') cert(id);
  else if(a==='close') document.getElementById('tr-modal').innerHTML='';
  else if(a==='sf'){ S.subFilter=t.dataset.s; render(); }
  else if(a==='att') mark([id],t.dataset.s);
  else if(a==='allp'){ var have={}; S.att.forEach(function(x){ if(x.date===S.date) have[x.user_id]=1; });
    mark(S.people.filter(function(p){return !have[p.id];}).map(function(p){return p.id;}),'present'); }
  else if(a==='rv'){ var fb=document.getElementById('fb-'+id);
    db.from('submissions').update({status:t.dataset.s,feedback:fb?fb.value.trim():''}).eq('id',id).select().single().then(function(r){
      if(fail(r)) return; S.subs=S.subs.map(function(s){return s.id===r.data.id?r.data:s;}); toast('✅ রিভিউ সংরক্ষিত'); render(); }); }
  else if(a==='bsave'){ var g=function(i){return document.getElementById(i);};
    db.from('batches').update({name:g('bs-name').value.trim(),join_code:g('bs-code').value.trim().toUpperCase(),start_date:g('bs-start').value||null,
      unlocked_through:parseInt(g('bs-ul').value,10),active:g('bs-active').checked}).eq('id',S.batch.id).then(function(r){
      if(fail(r)) return; toast('✅ সংরক্ষিত'); loadBatches().then(render); }); }
  else if(a==='bnew'){ var n=document.getElementById('nb-name').value.trim(), c=document.getElementById('nb-code').value.trim().toUpperCase();
    if(!n||!c){ toast('নাম ও কোড দুটোই দিন'); return; }
    db.from('batches').insert({name:n,join_code:c}).select().single().then(function(r){ if(fail(r)) return; S.batch=r.data; loadBatches().then(loadBatch); toast('✅ ব্যাচ তৈরি হয়েছে'); }); }
});
document.addEventListener('change',function(e){
  if(e.target.id==='tr-bsel'){ S.batch=S.batches.filter(function(b){return b.id===e.target.value;})[0]; loadBatch(); }
  if(e.target.id==='tr-date'){ S.date=e.target.value||today(); render(); }
});
document.addEventListener('input',function(e){ if(e.target.id==='bs-ul') document.getElementById('bs-ulv').textContent=bn(e.target.value); });

function mark(ids,status){
  if(!ids.length) return;
  var rows=ids.map(function(u){return {user_id:u,date:S.date,status:status};});
  db.from('attendance').upsert(rows,{onConflict:'user_id,date'}).select().then(function(r){
    if(fail(r)) return;
    var keep=S.att.filter(function(a){ return !(a.date===S.date&&ids.indexOf(a.user_id)>-1); });
    S.att=keep.concat(r.data||[]); render();
  });
}
})();
