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
    $error = $configured ? 'Wrong password.' : 'Admin password is not set in api/config.php.';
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
a{color:#9c7424}tr.new{background:#fff8e6;font-weight:500}tr.cancelled{opacity:.5}select{padding:5px}
.del,.dangerbtn{padding:5px 12px;border:1px solid #b00020;background:#fff;color:#b00020;cursor:pointer;border-radius:6px;font-size:13px}.del:hover,.dangerbtn:hover{background:#b00020;color:#fff}
.flash{animation:f 2s}@keyframes f{from{background:#ffe29a}}
.login{max-width:340px;margin:12vh auto;background:#fff;padding:32px;border:1px solid #eadcc3;text-align:center}
.login input{width:100%;padding:12px;margin:14px 0;border:1px solid #ccc;font-size:16px;box-sizing:border-box}
.login button{width:100%;padding:12px;background:#d4a94c;border:0;font-size:15px;cursor:pointer}
.err{color:#b00020;font-size:14px}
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
<main><div class="bar" id="tabs"></div><div class="bar"><button id="delc" class="dangerbtn">Delete all cancelled</button></div>
<table><thead><tr><th>Status</th><th>Received</th><th>Name</th><th>Phone</th><th>Type</th><th>Request</th><th>Date</th><th>Notes</th><th></th></tr></thead><tbody id="rows"></tbody></table></main>
<script>
const CSRF=<?= json_encode($_SESSION['csrf'] ?? '') ?>;
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const ST=['new','contacted','confirmed','cancelled'];let data=[],filter='all',seen=null;
const $=id=>document.getElementById(id);
function render(){
 const cnt=k=>k=='all'?data.length:data.filter(b=>(b.status||'new')==k).length;
 $('tabs').innerHTML=['all',...ST].map(k=>`<button class="${k==filter?'on':''}" data-k="${k}">${k} (${cnt(k)})</button>`).join('');
 $('rows').innerHTML=data.filter(b=>filter=='all'||(b.status||'new')==filter).map(b=>{const s=b.status||'new';
 return `<tr class="${s} ${seen&&!seen.has(b.id)?'flash':''}"><td><select data-id="${esc(b.id)}">${ST.map(x=>`<option ${x==s?'selected':''}>${x}</option>`).join('')}</select></td><td>${esc((b.created_at||'').replace('T',' '))}</td><td>${esc(b.name)}</td><td><a href="tel:${esc(b.phone)}">${esc(b.phone)}</a> · <a href="https://wa.me/${esc((b.phone||'').replace(/\D/g,''))}" target="_blank" rel="noopener">WhatsApp</a></td><td>${b.type=='learning'?'Learning / Internship':b.type=='service'?'Service':'Appointment'}</td><td>${esc(b.service)}${b.branch?' · '+esc(b.branch):''}</td><td>${esc(((b.date||'')+' '+(b.time||'')).trim())||'—'}</td><td style="white-space:normal">${esc(b.notes)}</td><td><button class="del" data-del="${esc(b.id)}" title="Delete this request">Delete</button></td></tr>`}).join('');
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
$('rows').onchange=async e=>{const id=e.target.dataset.id;if(!id)return;
 await fetch('api.php',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF':CSRF},body:JSON.stringify({id,status:e.target.value})});load()};
const post=b=>fetch('api.php',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF':CSRF},body:JSON.stringify(b)});
$('rows').onclick=async e=>{const id=e.target.dataset.del;if(!id)return;
 const b=data.find(x=>x.id===id);
 if(!confirm('Delete this request permanently?\n\n'+(b?b.name+' · '+b.phone:'')+'\n\nThis cannot be undone.'))return;
 await post({action:'delete',id});load()};
$('delc').onclick=async()=>{const n=data.filter(b=>b.status=='cancelled').length;
 if(!n){alert('No cancelled requests.');return}
 if(!confirm('Permanently delete all '+n+' cancelled request(s)?\n\nThis cannot be undone.'))return;
 await post({action:'delete_cancelled'});load()};
load();setInterval(load,20000);
</script>
<?php endif; ?>
</body></html>
