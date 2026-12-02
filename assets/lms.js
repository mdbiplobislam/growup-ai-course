/* ===== GrowUp AI LMS layer — login, progress, quiz scores, Job Sheet submission ===== */
(function(){
'use strict';
var db = window.LMS_DB, TOTAL = (window.LMS_CONFIG||{}).totalDays || 50;
var S = { user:null, profile:null, batch:null, done:{}, subs:{}, best:{}, att:{present:0,late:0,absent:0} };
window.LMS = S;

function $(s,r){ return (r||document).querySelector(s); }
function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
function bn(n){ return String(n).replace(/[0-9]/g,function(d){return '০১২৩৪৫৬৭৮৯'[d];}); }
function toast(m){ var t=$('#lms-toast'); if(!t){t=document.createElement('div');t.id='lms-toast';document.body.appendChild(t);} t.textContent=m; t.classList.add('show'); clearTimeout(t._h); t._h=setTimeout(function(){t.classList.remove('show');},2400); }
function isTrainer(){ return S.profile && S.profile.role==='trainer'; }
function unlocked(){ return isTrainer() ? TOTAL : (S.batch ? S.batch.unlocked_through : 0); }
function dayNum(k){ return parseInt(k,10); }
var STATUS = { pending:['⏳ রিভিউর অপেক্ষায় · Awaiting review','pend'], competent:['✅ Competent · সফল','ok'], not_yet_competent:['🔁 Not Yet Competent — আবার জমা দিন · Please resubmit','nyc'] };

/* ---------------- gate (login / signup / join batch) ---------------- */
function gate(mode, msg){
  document.body.classList.add('lms-locked');
  var g=$('#lms-gate'); if(!g){ g=document.createElement('div'); g.id='lms-gate'; document.body.appendChild(g); }
  var head='<div class="lg-brand"><div class="lg-logo">🚀</div><div><div class="lg-t">AI Based Basic Technology Training</div><div class="lg-s">GrowUp AI · ৫০ দিনের LMS · 50-Day LMS · প্রশিক্ষক / Trainer: Md Biplob</div></div></div>';
  var body='';
  if(mode==='join'){
    body='<h2>ব্যাচে যোগ দিন <span class="en">Join your batch</span></h2><p class="lg-p">আপনার অ্যাকাউন্ট তৈরি হয়েছে, কিন্তু কোনো ব্যাচে যুক্ত নেই। প্রশিক্ষকের দেওয়া ব্যাচ কোড দিন।<span class="en">Your account is ready but not in a batch yet. Enter the batch code from your trainer.</span></p>'+
      '<form data-f="join"><label>ব্যাচ কোড / Batch code<input name="code" required placeholder="যেমন / e.g. GROWUP-B01" autocomplete="off"></label>'+
      '<button class="lg-btn">যোগ দিন · Join</button></form><a href="#" class="lg-link" data-act="out">অন্য অ্যাকাউন্টে লগইন · Use another account</a>';
  } else if(mode==='signup'){
    body='<h2>নতুন অ্যাকাউন্ট <span class="en">Create account</span></h2><form data-f="signup">'+
      '<label>পূর্ণ নাম / Full name<input name="full_name" required maxlength="120"></label>'+
      '<label>মোবাইল নম্বর / Mobile number<input name="phone" required maxlength="30" inputmode="tel"></label>'+
      '<label>ইমেইল / Email<input name="email" type="email" required autocomplete="email"></label>'+
      '<label>পাসওয়ার্ড / Password (কমপক্ষে ৬ অক্ষর · min 6 characters)<input name="password" type="password" minlength="6" required autocomplete="new-password"></label>'+
      '<label>ব্যাচ কোড / Batch code<input name="join_code" required autocomplete="off" placeholder="প্রশিক্ষকের কাছ থেকে নিন · Get it from your trainer"></label>'+
      '<button class="lg-btn">অ্যাকাউন্ট খুলুন · Sign up</button></form>'+
      '<a href="#" class="lg-link" data-act="login">আগে থেকেই অ্যাকাউন্ট আছে? লগইন করুন · Already registered? Log in</a>';
  } else if(mode==='reset'){
    body='<h2>পাসওয়ার্ড ভুলে গেছেন? <span class="en">Forgot password?</span></h2><form data-f="reset"><label>ইমেইল / Email<input name="email" type="email" required></label>'+
      '<button class="lg-btn">রিসেট লিংক পাঠান · Send reset link</button></form><a href="#" class="lg-link" data-act="login">← লগইনে ফিরুন · Back to login</a>';
  } else if(mode==='newpass'){
    body='<h2>নতুন পাসওয়ার্ড দিন <span class="en">Set a new password</span></h2><form data-f="newpass"><label>নতুন পাসওয়ার্ড / New password<input name="password" type="password" minlength="6" required autocomplete="new-password"></label>'+
      '<button class="lg-btn">সংরক্ষণ · Save</button></form>';
  } else if(mode==='loading'){
    body='<div class="lg-load">লোড হচ্ছে… · Loading…</div>';
  } else {
    body='<h2>লগইন <span class="en">Log in</span></h2><form data-f="login">'+
      '<label>ইমেইল / Email<input name="email" type="email" required autocomplete="email"></label>'+
      '<label>পাসওয়ার্ড / Password<input name="password" type="password" required autocomplete="current-password"></label>'+
      '<button class="lg-btn">প্রবেশ করুন · Log in</button></form>'+
      '<a href="#" class="lg-link" data-act="signup">নতুন শিক্ষার্থী? অ্যাকাউন্ট খুলুন · New trainee? Sign up</a>'+
      '<a href="#" class="lg-link sm" data-act="reset">পাসওয়ার্ড ভুলে গেছেন? · Forgot password?</a>';
  }
  g.innerHTML='<div class="lg-card">'+head+(msg?'<div class="lg-msg">'+msg+'</div>':'')+body+'</div>';
}

document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('#lms-gate [data-act], [data-lms]');
  if(!a) return;
  e.preventDefault();
  var act=a.dataset.act||a.dataset.lms;
  if(act==='out'||act==='logout'){ db.auth.signOut().then(function(){ location.hash=''; location.reload(); }); }
  else if(act==='complete') toggleComplete(a.dataset.day);
  else gate(act);
});

document.addEventListener('submit',function(e){
  var f=e.target.closest('#lms-gate form, form.lms-sub-form'); if(!f) return;
  e.preventDefault();
  var v={}; [].forEach.call(f.elements,function(el){ if(el.name) v[el.name]=el.value.trim(); });
  var btn=f.querySelector('button'); if(btn){btn.disabled=true;}
  var done=function(){ if(btn) btn.disabled=false; };
  var kind=f.dataset.f || 'sub';
  if(kind==='login'){
    db.auth.signInWithPassword({email:v.email,password:v.password}).then(function(r){
      done(); if(r.error) return gate('login', r.error.message.indexOf('confirm')>-1 ? 'ইমেইলটি এখনো নিশ্চিত করা হয়নি — ইনবক্সে পাঠানো লিংকে ক্লিক করুন।<span class="en">Email not confirmed yet — click the link we sent to your inbox.</span>' : 'ইমেইল বা পাসওয়ার্ড ভুল।<span class="en">Wrong email or password.</span>');
      start(r.data.session);
    });
  } else if(kind==='signup'){
    db.auth.signUp({email:v.email,password:v.password,options:{
      data:{full_name:v.full_name,phone:v.phone,join_code:v.join_code},
      emailRedirectTo: location.origin+location.pathname }}).then(function(r){
      done();
      if(r.error) return gate('signup', esc(r.error.message));
      if(r.data.session) return start(r.data.session);
      gate('login','✅ অ্যাকাউন্ট তৈরি হয়েছে। <b>'+esc(v.email)+'</b>-এ একটা নিশ্চিতকরণ লিংক গেছে — ক্লিক করে তারপর লগইন করুন।<span class="en">Account created. Confirm via the link sent to your email, then log in.</span>');
    });
  } else if(kind==='reset'){
    db.auth.resetPasswordForEmail(v.email,{redirectTo: location.origin+location.pathname}).then(function(r){
      done(); gate('login', r.error ? esc(r.error.message) : 'রিসেট লিংক পাঠানো হয়েছে — ইমেইল দেখুন।<span class="en">Reset link sent — check your email.</span>');
    });
  } else if(kind==='newpass'){
    db.auth.updateUser({password:v.password}).then(function(r){
      done(); if(r.error) return gate('newpass', esc(r.error.message));
      db.auth.getSession().then(function(s){ start(s.data.session); });
    });
  } else if(kind==='join'){
    db.rpc('join_batch',{code:v.code}).then(function(r){
      done(); if(r.error||!r.data) return gate('join','কোডটি সঠিক নয় — প্রশিক্ষকের কাছ থেকে আবার নিন।<span class="en">Invalid code — please check with your trainer.</span>');
      db.auth.getSession().then(function(s){ start(s.data.session); });
    });
  } else if(kind==='sub'){
    var day=f.dataset.day;
    db.from('submissions').upsert({user_id:S.user.id,day:day,link:v.link||'',note:v.note||''},{onConflict:'user_id,day'})
      .select().single().then(function(r){
        done(); if(r.error){ toast('❌ জমা হয়নি / Not submitted: '+r.error.message); return; }
        S.subs[day]=r.data; toast('✅ Job Sheet জমা হয়েছে · Submitted'); renderPanel(day); renderHome();
      });
  }
},true);

/* ---------------- session start ---------------- */
var started=false;
function start(session){
  if(!session){ return gate('login'); }
  S.user=session.user;
  gate('loading');
  db.from('profiles').select('*').eq('id',S.user.id).single().then(function(r){
    if(r.error||!r.data){ return gate('login','প্রোফাইল পাওয়া যায়নি। আবার লগইন করুন।<span class="en">Profile not found. Please log in again.</span>'); }
    S.profile=r.data;
    if(!S.profile.batch_id && !isTrainer()) return gate('join');
    var q=[
      S.profile.batch_id ? db.from('batches').select('*').eq('id',S.profile.batch_id).single() : Promise.resolve({data:null}),
      db.from('progress').select('day').eq('user_id',S.user.id),
      db.from('submissions').select('*').eq('user_id',S.user.id),
      db.from('quiz_attempts').select('day,score,total').eq('user_id',S.user.id),
      db.from('attendance').select('status').eq('user_id',S.user.id)
    ];
    return Promise.all(q).then(function(res){
      S.batch=res[0].data;
      S.done={}; (res[1].data||[]).forEach(function(x){S.done[x.day]=1;});
      S.subs={}; (res[2].data||[]).forEach(function(x){S.subs[x.day]=x;});
      S.best={}; (res[3].data||[]).forEach(function(x){ var p=x.score/x.total, b=S.best[x.day]; if(!b||p>b.score/b.total) S.best[x.day]=x; });
      S.att={present:0,late:0,absent:0}; (res[4].data||[]).forEach(function(x){S.att[x.status]++;});
      enter();
    });
  });
}

function enter(){
  document.body.classList.remove('lms-locked');
  document.body.classList.toggle('lms-trainer', isTrainer());
  document.body.classList.toggle('lms-trainee', !isTrainer());
  if(!isTrainer()){ document.body.classList.remove('trainer-on','ed-mode'); }
  var g=$('#lms-gate'); if(g) g.remove();
  started=true;
  whenNav(function(){ renderUser(); renderSidebar(); renderHome(); var k=currentKey(); if(k) onDay(k); });
}

function whenNav(fn){ if($('.topbar')) fn(); else window.addEventListener('nav-ready',function(){ setTimeout(fn,0); },{once:true}); }
function currentKey(){ var m=/^#day-(\d\d)$/.exec(location.hash||''); return m?m[1]:null; }

/* ---------------- topbar user chip ---------------- */
function pct(){ return Math.round(Object.keys(S.done).length/TOTAL*100); }
function renderUser(){
  var tb=$('.topbar'); if(!tb) return;
  var u=$('#lms-user'); if(!u){ u=document.createElement('div'); u.id='lms-user'; tb.appendChild(u); }
  var name=(S.profile.full_name||S.user.email||'').split(' ')[0];
  u.innerHTML='<div class="lu-prog" title="কোর্স অগ্রগতি / Course progress"><span style="width:'+pct()+'%"></span></div>'+
    '<span class="lu-pc">'+bn(pct())+'%</span>'+
    (isTrainer()?'<a class="lu-btn tr" href="trainer.html">📋 ট্রেইনার ড্যাশবোর্ড · Trainer</a>':'')+
    '<span class="lu-name">👤 '+esc(name)+'</span><a href="#" class="lu-btn" data-lms="logout">লগআউট · Logout</a>';
}

/* ---------------- sidebar ticks / locks ---------------- */
function renderSidebar(){
  var lim=unlocked();
  document.querySelectorAll('.day-link').forEach(function(a){
    var k=a.dataset.day, n=dayNum(k);
    a.classList.toggle('lms-done', !!S.done[k]);
    a.classList.toggle('lms-lock', n>lim);
    var s=S.subs[k]; a.dataset.sub = s ? s.status : '';
  });
  document.querySelectorAll('.toc-card').forEach(function(c){
    var m=/showDay\('(\d\d)'\)/.exec(c.getAttribute('onclick')||c.innerHTML); if(!m) return;
    c.classList.toggle('lms-done', !!S.done[m[1]]); c.classList.toggle('lms-lock', dayNum(m[1])>lim);
  });
}

/* ---------------- home dashboard ---------------- */
function renderHome(){
  var home=$('#home-page'); if(!home||!started) return;
  var box=$('#lms-home'); if(!box){ box=document.createElement('div'); box.id='lms-home'; var hero=home.querySelector('.hero'); if(hero) hero.insertAdjacentElement('afterend',box); else home.prepend(box); }
  var doneN=Object.keys(S.done).length, subs=Object.keys(S.subs).map(function(k){return S.subs[k];});
  var comp=subs.filter(function(s){return s.status==='competent';}).length,
      pend=subs.filter(function(s){return s.status==='pending';}).length,
      nyc=subs.filter(function(s){return s.status==='not_yet_competent';}).length;
  var qs=Object.keys(S.best).map(function(k){return S.best[k].score/S.best[k].total;});
  var qavg=qs.length?Math.round(qs.reduce(function(a,b){return a+b;},0)/qs.length*100):null;
  var attT=S.att.present+S.att.late+S.att.absent, attP=attT?Math.round((S.att.present+S.att.late)/attT*100):null;
  var next=null; for(var i=1;i<=unlocked();i++){ var k=(i<10?'0':'')+i; if(!S.done[k]){ next=k; break; } }
  var T=(typeof NAV!=='undefined'&&NAV&&NAV.titles)||{};
  box.innerHTML='<div class="lh-head"><div><div class="lh-k">'+(isTrainer()?'ট্রেইনার অ্যাকাউন্ট · Trainer account':'আমার ড্যাশবোর্ড · My dashboard')+(S.batch?' · '+esc(S.batch.name):'')+'</div>'+
    '<div class="lh-t">স্বাগতম / Welcome, '+esc(S.profile.full_name||'')+'</div></div>'+
    (next?'<a href="#" class="lh-go" onclick="showDay(\''+next+'\');return false;">'+(doneN?'চালিয়ে যান · Continue':'শুরু করুন · Start')+' → Day '+next+(T[next]?' · '+esc(T[next]):'')+'</a>':'')+'</div>'+
    '<div class="lh-bar"><span style="width:'+pct()+'%"></span></div>'+
    '<div class="lh-stats">'+
      stat('📗', bn(doneN)+' / '+bn(TOTAL), 'দিন সম্পন্ন · Days completed','#4f8cff')+
      stat('🧠', qavg==null?'—':bn(qavg)+'%', 'কুইজ গড় · Quiz average ('+bn(qs.length)+')','#a06cf0')+
      stat('✅', bn(comp), 'Competent Job Sheet · সফল','#14a800')+
      stat('⏳', bn(pend), 'রিভিউর অপেক্ষায় · Awaiting review','#f0a13d')+
      stat('🔁', bn(nyc), 'আবার জমা দিতে হবে · Resubmit','#e35d8a')+
      stat('📅', attP==null?'—':bn(attP)+'%', 'উপস্থিতি · Attendance','#3ec6a8')+
    '</div>'+
    (!isTrainer() && unlocked()<TOTAL ? '<div class="lh-note">🔒 প্রশিক্ষক এখন পর্যন্ত Day '+bn(unlocked())+' পর্যন্ত খুলে দিয়েছেন।<span class="en">Your trainer has opened lessons up to Day '+unlocked()+'.</span></div>':'');
}
function stat(i,v,l,c){ return '<div class="lh-stat" style="--sc:'+c+'"><div class="i">'+i+'</div><div class="v">'+v+'</div><div class="l">'+l+'</div></div>'; }

/* ---------------- per-day panel ---------------- */
function onDay(k){
  if(!started) return;
  var page=$('#page-'+k); if(!page) return;
  var lim=unlocked(), lock=page.querySelector('.lms-lockwall');
  page.classList.toggle('lms-page-locked', dayNum(k)>lim);
  if(dayNum(k)>lim){
    if(!lock){ lock=document.createElement('div'); lock.className='lms-lockwall';
      lock.innerHTML='<div class="i">🔒</div><h2>Day '+bn(dayNum(k))+' এখনো খোলা হয়নি<span class="en">This lesson is not open yet</span></h2><p>প্রশিক্ষক ক্লাসের দিন এই পাঠটি খুলে দেবেন। ততক্ষণ আগের দিনগুলো রিভিশন করুন।<span class="en">Your trainer will unlock it on class day. Revise earlier days meanwhile.</span></p>';
      page.insertBefore(lock, page.querySelector('.md-body')); }
    return;
  } else if(lock) lock.remove();
  renderPanel(k);
  watchQuizzes(page,k);
}
function renderPanel(k){
  var page=$('#page-'+k); if(!page) return;
  var p=page.querySelector('.lms-panel');
  if(!p){ p=document.createElement('div'); p.className='lms-panel'; var f=$('#footer-'+k); if(f) page.insertBefore(p,f); else page.appendChild(p); }
  var s=S.subs[k], st=s?STATUS[s.status]:null, b=S.best[k], done=!!S.done[k];
  var canEdit=!s || s.status!=='competent';
  p.innerHTML='<div class="lp-head">📌 Day '+k+' — আমার কাজ <span class="en">My work</span></div>'+
    '<div class="lp-grid">'+
    '<div class="lp-card"><div class="lp-k">১. Job Sheet জমা · Submit (JS-'+k+')</div>'+
      (st?'<div class="lp-status '+st[1]+'">'+st[0]+'</div>':'')+
      (s&&s.feedback?'<div class="lp-fb"><b>প্রশিক্ষকের মন্তব্য / Trainer feedback:</b> '+esc(s.feedback)+'</div>':'')+
      (canEdit?'<form class="lms-sub-form" data-day="'+k+'">'+
        '<label>কাজের লিংক / Work link (Google Drive / Docs / Canva / স্ক্রিনশট ফোল্ডার · screenshot folder)<input name="link" type="url" required placeholder="https://..." value="'+esc(s?s.link:'')+'"></label>'+
        '<label>সংক্ষিপ্ত নোট / Short note (ঐচ্ছিক · optional)<textarea name="note" rows="2" maxlength="1000">'+esc(s?s.note:'')+'</textarea></label>'+
        '<button class="lp-btn">'+(s?'আপডেট করে আবার জমা দিন · Update & resubmit':'জমা দিন · Submit')+'</button></form>'
       :'<div class="lp-link">🔗 <a href="'+esc(s.link)+'" target="_blank" rel="noopener">জমা দেওয়া কাজ · Submitted work</a></div>')+
    '</div>'+
    '<div class="lp-card"><div class="lp-k">২. আজকের কুইজ · Today\'s quiz</div>'+
      (b?'<div class="lp-q">সেরা স্কোর / Best score: <b>'+bn(b.score)+' / '+bn(b.total)+'</b></div>':'<div class="lp-q muted">'+(page.querySelector('.ls-quiz')?'উপরের কুইজটি শেষ করলে স্কোর এখানে সংরক্ষিত হবে।<span class="en">Finish the quiz above and your score is saved here.</span>':'এই দিনে আলাদা কুইজ নেই।<span class="en">No quiz for this day.</span>')+'</div>')+
    '<div class="lp-k" style="margin-top:16px">৩. দিনটি সম্পন্ন · Mark day complete</div>'+
      '<button class="lp-done'+(done?' on':'')+'" data-lms="complete" data-day="'+k+'">'+(done?'✓ সম্পন্ন · Completed':'☐ এই দিনটি সম্পন্ন করেছি · I have completed this day')+'</button>'+
    '</div></div>';
}
function toggleComplete(k){
  var on=!!S.done[k];
  var r = on ? db.from('progress').delete().eq('user_id',S.user.id).eq('day',k)
             : db.from('progress').upsert({user_id:S.user.id,day:k},{onConflict:'user_id,day'});
  r.then(function(x){
    if(x.error){ toast('❌ '+x.error.message); return; }
    if(on) delete S.done[k]; else { S.done[k]=1; toast('🎉 Day '+k+' সম্পন্ন · Completed!'); }
    renderPanel(k); renderSidebar(); renderUser(); renderHome();
  });
}

/* ---------------- quiz capture ---------------- */
function watchQuizzes(page,k){
  page.querySelectorAll('.ls-quiz').forEach(function(q){
    if(q._lms) return; q._lms=1;
    new MutationObserver(function(){
      if(q.classList.contains('finished')){
        if(q.dataset.lmsSaved) return; q.dataset.lmsSaved='1';
        var qs=q.querySelectorAll('.qz-q'), right=0; qs.forEach(function(x){ if(x.dataset.got==='1') right++; });
        if(!qs.length) return;
        db.from('quiz_attempts').insert({user_id:S.user.id,day:k,score:right,total:qs.length}).then(function(r){
          if(r.error){ toast('❌ স্কোর সংরক্ষণ হয়নি · Score not saved'); return; }
          var b=S.best[k]; if(!b||right/qs.length>b.score/b.total) S.best[k]={day:k,score:right,total:qs.length};
          toast('📊 কুইজ স্কোর সংরক্ষিত · Score saved: '+bn(right)+'/'+bn(qs.length)); renderPanel(k); renderHome();
        });
      } else { delete q.dataset.lmsSaved; }
    }).observe(q,{attributes:true,attributeFilter:['class']});
  });
}

/* ---------------- wiring ---------------- */
window.addEventListener('day-ready',function(e){ onDay(e.detail); setTimeout(function(){ onDay(e.detail); },400); });
var _rt=null;
new MutationObserver(function(){ clearTimeout(_rt); _rt=setTimeout(function(){ if(started){ if(!$('#lms-home')) renderHome(); if(!$('#lms-user')) renderUser(); } },250); })
  .observe(document.documentElement,{childList:true,subtree:true});

db.auth.onAuthStateChange(function(ev,session){
  if(ev==='PASSWORD_RECOVERY') gate('newpass');
  else if(ev==='SIGNED_OUT'){ started=false; gate('login'); }
});
gate('loading');
db.auth.getSession().then(function(r){
  if(/type=recovery/.test(location.hash)) return;
  start(r.data.session);
});
})();
