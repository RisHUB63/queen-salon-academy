<?php
declare(strict_types=1);
require __DIR__ . '/session.php';
admin_session_start();
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('X-Frame-Options: DENY');

$error = '';
$configured = cfg('admin_password') !== '';

if (($_GET['logout'] ?? '') === '1') {
    $_SESSION = [];
    session_destroy();
    header('Location: /admin/');
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST' && !admin_logged_in()) {
    $pw = (string) ($_POST['password'] ?? '');
    if ($configured && hash_equals(cfg('admin_password'), $pw)) {
        session_regenerate_id(true);
        $_SESSION['admin'] = true;
        $_SESSION['csrf'] = bin2hex(random_bytes(16));
        header('Location: /admin/');
        exit;
    }
    sleep(1); // slow down guessing
    $error = $configured ? 'Wrong password.' : 'Admin password is not set in private/config.php.';
}
?><!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bookings | Queen's Salon Admin</title><meta name="robots" content="noindex,nofollow">
<link rel="icon" href="/img/favicon.png">
<style>
body{font-family:system-ui,-apple-system,sans-serif;margin:0;background:#faf6ee;color:#3a342b}
header{background:#14110d;color:#f1da8e;padding:14px 24px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
header a{color:#f1da8e;font-size:14px}header small{color:#bbb}
main{padding:20px;overflow-x:auto}
.bar{display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap}
.bar button{padding:7px 16px;border:1px solid #9c7424;background:#fff;cursor:pointer;border-radius:20px;font-size:14px}.bar button.on{background:#d4a94c;color:#1b1408;border-color:#d4a94c}
table{border-collapse:collapse;width:100%;background:#fff}th,td{padding:10px 12px;border-bottom:1px solid #eee;text-align:left;font-size:14px;white-space:nowrap}th{background:#f3e7d3}
a{color:#9c7424}tr.new{background:#fff8e6;font-weight:500}tr.cancelled{opacity:.5}.st{appearance:none;-webkit-appearance:none;font:600 13px system-ui,sans-serif;text-transform:capitalize;padding:7px 32px 7px 26px;border:1px solid #d9c9a3;border-radius:999px;cursor:pointer;color:#3a342b;
background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%239c7424' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E") no-repeat right 11px center;transition:border-color .15s,box-shadow .15s}
.stw{position:relative;display:inline-block}.stw i{position:absolute;left:11px;top:50%;width:8px;height:8px;margin-top:-4px;border-radius:50%;pointer-events:none;background:var(--c)}
.stw.new{--c:#d4a94c}.stw.contacted{--c:#4a90d9}.stw.confirmed{--c:#2e9d5b}.stw.cancelled{--c:#9a9a9a}
.st:hover{border-color:#d4a94c}.st:focus{outline:0;border-color:#d4a94c;box-shadow:0 0 0 3px rgba(212,169,76,.25)}
#toasts{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);display:flex;flex-direction:column;gap:8px;z-index:60;pointer-events:none;width:max-content;max-width:calc(100vw - 32px)}
.toast{display:flex;align-items:center;gap:10px;background:#14110d;color:#f6ecd2;border:1px solid #d4a94c;border-radius:12px;padding:11px 18px 11px 12px;font:500 14px system-ui,sans-serif;box-shadow:0 10px 30px rgba(20,17,13,.35);animation:tin .25s ease-out}
.toast svg{flex:none;width:22px;height:22px}.toast.out{opacity:0;transform:translateY(8px);transition:.25s}
@keyframes tin{from{opacity:0;transform:translateY(12px)}}
.dlg{position:fixed;inset:0;background:rgba(20,17,13,.55);display:flex;align-items:center;justify-content:center;z-index:70;padding:16px;animation:fin .15s}
@keyframes fin{from{opacity:0}}
.dlg>div{background:#fffdf8;border:1px solid #eadcc3;border-radius:16px;padding:26px 26px 20px;max-width:380px;width:100%;box-shadow:0 20px 50px rgba(0,0,0,.3);text-align:center}
.dlg .ic{width:48px;height:48px;border-radius:50%;background:#fdecee;display:flex;align-items:center;justify-content:center;margin:0 auto 12px}
.dlg h3{margin:0 0 6px;font:600 18px Georgia,serif}.dlg p{margin:0 0 20px;font-size:14px;color:#6b6254;white-space:pre-line}
.dlg .row{display:flex;gap:10px}.dlg button{flex:1;padding:10px;border-radius:10px;font:600 14px system-ui,sans-serif;cursor:pointer;border:1px solid #d9c9a3;background:#fff;color:#3a342b}
.dlg button.go{background:#b00020;border-color:#b00020;color:#fff}.dlg button:hover{filter:brightness(.96)}
.views{display:flex;gap:8px;margin-bottom:14px}.views button{padding:7px 18px;border:1px solid #9c7424;background:#fff;cursor:pointer;border-radius:20px;font-size:14px;font-weight:600}.views button.on{background:#14110d;color:#f1da8e;border-color:#14110d}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:16px}.card{background:#fff;border:1px solid #eadcc3;border-radius:12px;padding:14px 16px}.card b{display:block;font:600 26px Georgia,serif}.card small{color:#6b6254}
.chart{background:#fff;border:1px solid #eadcc3;border-radius:12px;padding:14px 16px 8px;margin-bottom:16px}.bars{display:flex;align-items:flex-end;gap:3px;height:120px}.bars i{flex:1;background:#d4a94c;border-radius:3px 3px 0 0;min-height:2px;position:relative}.bars i:hover{background:#9c7424}
.lists{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}.list{background:#fff;border:1px solid #eadcc3;border-radius:12px;padding:12px 16px}.list h4{margin:0 0 8px;font:600 14px system-ui}.list div{display:flex;justify-content:space-between;gap:10px;padding:5px 0;border-bottom:1px solid #f3ece0;font-size:14px}.list div:last-child{border:0}.list span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.del,.dangerbtn{padding:5px 12px;border:1px solid #b00020;background:#fff;color:#b00020;cursor:pointer;border-radius:6px;font-size:13px}.del:hover,.dangerbtn:hover{background:#b00020;color:#fff}
.flash{animation:f 2s}@keyframes f{from{background:#ffe29a}}
.login{max-width:340px;margin:12vh auto;background:#fff;padding:32px;border:1px solid #eadcc3;text-align:center}
.login input{width:100%;padding:12px;margin:14px 0;border:1px solid #ccc;font-size:16px;box-sizing:border-box}
.login button{width:100%;padding:12px;background:#d4a94c;border:0;font-size:15px;cursor:pointer}
.err{color:#b00020;font-size:14px}
.evform{background:#fff;border:1px solid #eadcc3;border-radius:12px;padding:16px;margin-bottom:16px;display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}
.evform label{font-size:12px;color:#6b6254;display:flex;flex-direction:column;gap:4px;font-weight:600}
.evform input,.evform select,.evform textarea{font:400 14px system-ui,sans-serif;padding:9px 10px;border:1px solid #d9c9a3;border-radius:8px;background:#fffdf8;color:#3a342b}
.evform .wide{grid-column:1/-1}.evform textarea{min-height:80px;resize:vertical}
.pbtn{padding:10px 20px;border:0;border-radius:8px;background:#d4a94c;color:#1b1408;font:600 14px system-ui,sans-serif;cursor:pointer}.pbtn:hover{filter:brightness(.95)}
.msgbox{background:#14110d;color:#f6ecd2;border:1px solid #d4a94c;border-radius:12px;padding:14px 16px;margin-bottom:16px}
.msgbox h4{margin:0 0 8px;font:600 14px system-ui;color:#f1da8e}.msgbox textarea{width:100%;box-sizing:border-box;min-height:170px;background:#1d1913;color:#f6ecd2;border:1px solid #4a3d22;border-radius:8px;padding:10px;font:400 13px/1.5 system-ui,sans-serif}
.msgbox .pbtn{margin-top:10px}.past{opacity:.6}.tag{display:inline-block;padding:2px 9px;border-radius:999px;background:#f3e7d3;font-size:12px;font-weight:600}
</style></head><body>
<?php if (!admin_logged_in()): ?>
<form class="login" method="post">
  <h2 style="font-family:Georgia,serif;margin:0 0 4px">Queen's Salon &amp; Academy</h2>
  <small>Admin login</small>
  <input type="password" name="password" placeholder="Password" autofocus required>
  <button type="submit">Log in</button>
  <?php if ($error): ?><p class="err"><?= htmlspecialchars($error) ?></p><?php endif; ?>
</form>
<?php else: ?>
<header><b>Queen's Salon &amp; Academy · Enquiries &amp; requests</b><span><small id="upd"></small> &nbsp; <a href="?logout=1">Log out</a></span></header>
<main><div class="views"><button id="vEnq" class="on">Enquiries</button><button id="vStat">Visitors</button><button id="vEvt">Events</button></div>
<div id="stats" hidden></div>
<div id="evt" hidden>
<div id="msgbox" class="msgbox" hidden><h4>Ready to post: copy this into your WhatsApp Channel</h4><textarea id="msgtxt" readonly></textarea><button class="pbtn" id="msgcopy" type="button">Copy message</button></div>
<form class="evform" id="evform" autocomplete="off">
<label class="wide">Event title<input name="title" maxlength="120" required placeholder="e.g. Grand Makeup Seminar"></label>
<label>Type<select name="type"><option>Seminar</option><option>Class</option><option>Workshop</option><option>Photoshoot</option><option>Offer day</option><option>Other</option></select></label>
<label>Date<input type="date" name="date" required></label>
<label>Time<input name="time" maxlength="40" placeholder="e.g. 11 AM to 4 PM"></label>
<label>Place<input name="place" maxlength="160" required placeholder="e.g. Naubasta branch"></label>
<label>Fee<input name="fee" maxlength="80" placeholder="e.g. Free, or Rs 500 pay at venue"></label>
<label>Seats (0 = unlimited)<input type="number" name="seats" min="0" max="500" value="0"></label>
<label class="wide">Description<textarea name="description" maxlength="900" placeholder="What will happen, who it is for, what to bring"></textarea></label>
<div class="wide"><button class="pbtn" type="submit">Publish event</button></div>
</form>
<h3 style="font-family:Georgia,serif">Events</h3>
<table><thead><tr><th>Date</th><th>Event</th><th>Type</th><th>Place</th><th>Registered</th><th></th></tr></thead><tbody id="evrows"></tbody></table>
<h3 style="font-family:Georgia,serif">Registrations</h3>
<table><thead><tr><th>Received</th><th>Event</th><th>Name</th><th>Phone</th><th>Seats</th><th></th></tr></thead><tbody id="regrows"></tbody></table>
</div>
<div id="enq"><div class="bar" id="tabs"></div><div class="bar"><button id="delc" class="dangerbtn">Delete all cancelled</button></div>
<table><thead><tr><th>Status</th><th>Received</th><th>Name</th><th>Phone</th><th>Type</th><th>Request</th><th>Date</th><th>Notes</th><th></th></tr></thead><tbody id="rows"></tbody></table></div></main>
<div id="toasts" aria-live="polite"></div>
<script>
const CSRF=<?= json_encode($_SESSION['csrf'] ?? '') ?>;
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const ST=['new','contacted','confirmed','cancelled'];let data=[],filter='all',seen=null;
const $=id=>document.getElementById(id);
function render(){
 const cnt=k=>k=='all'?data.length:data.filter(b=>(b.status||'new')==k).length;
 $('tabs').innerHTML=['all',...ST].map(k=>`<button class="${k==filter?'on':''}" data-k="${k}">${k} (${cnt(k)})</button>`).join('');
 $('rows').innerHTML=data.filter(b=>filter=='all'||(b.status||'new')==filter).map(b=>{const s=b.status||'new';
 return `<tr class="${s} ${seen&&!seen.has(b.id)?'flash':''}"><td><span class="stw ${s}"><i></i><select class="st" data-id="${esc(b.id)}" aria-label="Status">${ST.map(x=>`<option ${x==s?'selected':''}>${x}</option>`).join('')}</select></span></td><td>${esc((b.created_at||'').replace('T',' '))}</td><td>${esc(b.name)}</td><td><a href="tel:${esc(b.phone)}">${esc(b.phone)}</a> · <a href="https://wa.me/${esc((b.phone||'').replace(/\D/g,''))}" target="_blank" rel="noopener">WhatsApp</a></td><td>${b.type=='learning'?'Learning / Internship':b.type=='service'?'Service':'Appointment'}</td><td>${esc(b.service)}${b.branch?' · '+esc(b.branch):''}</td><td>${esc(((b.date||'')+' '+(b.time||'')).trim())||'—'}</td><td style="white-space:normal">${esc(b.notes)}</td><td><button class="del" data-del="${esc(b.id)}" title="Delete this request">Delete</button></td></tr>`}).join('');
}
async function load(){
 try{const r=await fetch('api.php',{credentials:'same-origin'});
  if(r.status===401){location.reload();return}
  const d=(await r.json()).bookings;
  const fresh=seen?d.filter(b=>!seen.has(b.id)).length:0;
  data=d;render();seen=new Set(d.map(b=>b.id));
  document.title=(fresh?'('+fresh+' new) ':'')+"Bookings | Queen's Salon Admin";
  $('upd').textContent='Updated '+new Date().toLocaleTimeString()+' · auto-refresh 20s';
 }catch(e){$('upd').textContent='Could not load'}
}
$('tabs').onclick=e=>{if(e.target.dataset.k){filter=e.target.dataset.k;render()}};
const CHECK='<svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="11" fill="#d4a94c"/><path d="m7 12.5 3.2 3.2L17 9" stroke="#14110d" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const TRASH='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#b00020" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14M10 11v5M14 11v5"/></svg>';
function toast(t){const el=document.createElement('div');el.className='toast';el.innerHTML=CHECK+'<span>'+esc(t)+'</span>';$('toasts').appendChild(el);
 setTimeout(()=>{el.classList.add('out');setTimeout(()=>el.remove(),300)},2600)}
function ask(title,text,yes){return new Promise(res=>{const d=document.createElement('div');d.className='dlg';
 d.innerHTML='<div role="dialog" aria-modal="true"><div class="ic">'+TRASH+'</div><h3>'+esc(title)+'</h3><p>'+esc(text)+'</p><div class="row"><button type="button" data-r="0">Cancel</button><button type="button" class="go" data-r="1">'+esc(yes)+'</button></div></div>';
 const done=v=>{d.remove();document.removeEventListener('keydown',k);res(v)};
 const k=e=>{if(e.key==='Escape')done(false)};document.addEventListener('keydown',k);
 d.onclick=e=>{if(e.target===d)done(false);if(e.target.dataset.r)done(e.target.dataset.r==='1')};
 document.body.appendChild(d);d.querySelector('.go').focus()})}
const post=b=>fetch('api.php',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF':CSRF},body:JSON.stringify(b)});
$('rows').onchange=async e=>{const id=e.target.dataset.id;if(!id)return;
 const r=await post({id,status:e.target.value});toast(r.ok?'Status set to '+e.target.value:'Could not update');load()};
$('rows').onclick=async e=>{const id=e.target.dataset.del;if(!id)return;
 const b=data.find(x=>x.id===id);
 if(!await ask('Delete this request?',(b?b.name+' · '+b.phone+'\n\n':'')+'This cannot be undone.','Delete'))return;
 await post({action:'delete',id});toast('Request deleted');load()};
$('delc').onclick=async()=>{const n=data.filter(b=>b.status=='cancelled').length;
 if(!n){toast('No cancelled requests');return}
 if(!await ask('Delete all cancelled?',n+' cancelled request'+(n>1?'s':'')+' will be removed.\n\nThis cannot be undone.','Delete all'))return;
 await post({action:'delete_cancelled'});toast(n+' cancelled request'+(n>1?'s':'')+' deleted');load()};
const statsHtml=s=>{
 const t=s.totals,max=Math.max(1,...s.days.map(d=>d.visitors));
 const card=(l,x)=>`<div class="card"><small>${l}</small><b>${x.visitors}</b><small>${x.views} page views</small></div>`;
 const list=(h,a,f=x=>x)=>`<div class="list"><h4>${h}</h4>${a.length?a.map(x=>`<div><span>${esc(f(x.name))}</span><b>${x.n}</b></div>`).join(''):'<small>No data yet</small>'}</div>`;
 const ev=s.events,E=(k)=>ev[k]||0;
 return `<div class="cards">${card('Visitors today',t.today)}${card('Last 7 days',t.d7)}${card('Last 30 days',t.d30)}
 <div class="card"><small>Actions, last 30 days</small><b>${E('call')+E('whatsapp')+E('enquiry')}</b><small>${E('call')} calls · ${E('whatsapp')} WhatsApp · ${E('enquiry')} enquiries</small></div></div>
 <div class="chart"><small>Visitors per day, last 30 days${s.since?' (counting since '+esc(s.since)+')':''}</small><div class="bars" style="margin-top:10px">${s.days.map(d=>`<i title="${d.d}: ${d.visitors} visitors, ${d.views} views" style="height:${Math.round(d.visitors/max*100)}%"></i>`).join('')}</div></div>
 <div class="lists">${list('Top pages',s.pages,p=>p==='/'?'Home':p)}${list('Where visitors come from',s.sources,x=>x==='direct'?'Direct / unknown':x)}
 ${list('Devices',Object.entries(s.devices).map(([name,n])=>({name,n})))}
 ${list('Button taps',[['call','Call'],['whatsapp','WhatsApp'],['instagram','Instagram'],['directions','Directions'],['enquiry','Enquiry sent']].map(([k,n])=>({name:n,n:E(k)})))}</div>
 <p><small>Anonymous and cookie-free. Your own visits while logged in are not counted. Bots are filtered out. A visitor is counted once per day.</small></p>`};
async function loadStats(){try{const r=await fetch('api.php?stats=1',{credentials:'same-origin'});if(r.status===401){location.reload();return}$('stats').innerHTML=statsHtml(await r.json())}catch(e){$('stats').innerHTML='<p>Could not load visitor stats.</p>'}}
let evData={events:[],regs:[],today:''};
async function loadEvents(){try{const r=await fetch('api.php?events=1',{credentials:'same-origin'});if(r.status===401){location.reload();return}evData=await r.json();renderEvents()}catch(e){toast('Could not load events')}}
function renderEvents(){
 $('evrows').innerHTML=evData.events.length?evData.events.map(e=>`<tr class="${e.date<evData.today?'past':''}"><td>${esc(e.date)}</td><td style="white-space:normal"><b>${esc(e.title)}</b><br><small>${esc(e.time)}</small></td><td><span class="tag">${esc(e.type)}</span></td><td>${esc(e.place)}</td><td>${e.registered}${e.seats?' / '+e.seats:''}</td><td><button class="pbtn" data-msg="${esc(e.id)}" style="padding:5px 12px;font-size:13px">Channel message</button> <button class="del" data-evdel="${esc(e.id)}">Delete</button></td></tr>`).join(''):'<tr><td colspan="6">No events yet. Publish your first one above.</td></tr>';
 $('regrows').innerHTML=evData.regs.length?evData.regs.map(r=>`<tr><td>${esc((r.created_at||'').replace('T',' '))}</td><td style="white-space:normal">${esc(r.event_title)}</td><td>${esc(r.name)}</td><td><a href="tel:${esc(r.phone)}">${esc(r.phone)}</a> · <a href="https://wa.me/${esc((r.phone||'').replace(/\D/g,''))}" target="_blank" rel="noopener">WhatsApp</a></td><td>${esc(r.seats)}</td><td><button class="del" data-regdel="${esc(r.id)}">Delete</button></td></tr>`).join(''):'<tr><td colspan="6">No registrations yet.</td></tr>';
}
function showMsg(t){$('msgtxt').value=t;$('msgbox').hidden=false;$('msgbox').scrollIntoView({behavior:'smooth',block:'center'})}
$('evform').onsubmit=async e=>{e.preventDefault();const f=Object.fromEntries(new FormData(e.target));
 const r=await post({action:'event_save',...f});const j=await r.json().catch(()=>({}));
 if(!j.ok){toast(j.error||'Could not save');return}
 e.target.reset();toast('Event published');showMsg(j.msg);loadEvents()};
$('msgcopy').onclick=async()=>{try{await navigator.clipboard.writeText($('msgtxt').value)}catch(_){$('msgtxt').select();document.execCommand('copy')}toast('Message copied')};
$('evrows').onclick=async e=>{
 if(e.target.dataset.msg){const ev=evData.events.find(x=>x.id===e.target.dataset.msg);if(ev)showMsg(ev.msg);return}
 const id=e.target.dataset.evdel;if(!id)return;const ev=evData.events.find(x=>x.id===id);
 if(!await ask('Delete this event?',(ev?ev.title+'\n\n':'')+'Its registrations will also be deleted. This cannot be undone.','Delete'))return;
 await post({action:'event_delete',id});toast('Event deleted');loadEvents()};
$('regrows').onclick=async e=>{const id=e.target.dataset.regdel;if(!id)return;const r=evData.regs.find(x=>x.id===id);
 if(!await ask('Delete this registration?',(r?r.name+' · '+r.phone+'\n\n':'')+'This cannot be undone.','Delete'))return;
 await post({action:'reg_delete',id});toast('Registration deleted');loadEvents()};
function view(v){$('enq').hidden=v!=='enq';$('stats').hidden=v!=='stat';$('evt').hidden=v!=='evt';$('vEnq').classList.toggle('on',v==='enq');$('vStat').classList.toggle('on',v==='stat');$('vEvt').classList.toggle('on',v==='evt');if(v==='stat')loadStats();if(v==='evt')loadEvents();location.hash=v==='stat'?'visitors':v==='evt'?'events':''}
$('vEnq').onclick=()=>view('enq');$('vStat').onclick=()=>view('stat');$('vEvt').onclick=()=>view('evt');if(location.hash==='#visitors')view('stat');if(location.hash==='#events')view('evt');
load();setInterval(load,20000);
</script>
<?php endif; ?>
</body></html>
