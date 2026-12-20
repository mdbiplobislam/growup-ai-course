/* DESIGN PREVIEW ONLY — fake Supabase client with a demo learner. Never merge. */
(function(){
  var D={
    profiles:{id:'demo',full_name:'Demo Learner',role:'trainee',batch_id:1},
    batches:{id:1,name:'Batch 01',unlocked_through:50},
    progress:['01','02','03','04','05','06','07','08','09','10','11','12'].map(function(d){return {day:d};}),
    submissions:[{day:'01',link:'https://example.com',note:'',status:'reviewed'},{day:'02',link:'https://example.com',note:'',status:'submitted'}],
    quiz_attempts:[{day:'01',score:4,total:5}],
    attendance:[{status:'present'},{status:'present'},{status:'late'}]
  };
  function q(t){ var single=false;
    var o={select:function(){return o;},eq:function(){return o;},order:function(){return o;},
      single:function(){single=true;return o;},upsert:function(){return o;},insert:function(){return o;},delete:function(){return o;},
      then:function(res,rej){ var v=D[t]; if(single&&Array.isArray(v)) v=v[0]; return Promise.resolve({data:v===undefined?null:v,error:null}).then(res,rej);} };
    return o; }
  var sess={user:{id:'demo',email:'demo@example.com'}};
  window.supabase={createClient:function(){return {
    auth:{getSession:function(){return Promise.resolve({data:{session:sess}});},onAuthStateChange:function(){return {data:{subscription:{unsubscribe:function(){}}}};},
      signOut:function(){return Promise.resolve({});}},
    from:q, rpc:function(){return Promise.resolve({data:null,error:null});}
  };}};
})();
