
var $=function(i){return document.getElementById(i)};
function esc(x){return String(x==null?"":x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function pick(o,ks){if(!o)return;for(var i=0;i<ks.length;i++)if(o[ks[i]]!=null)return o[ks[i]]}
function arr(x,ks){return Array.isArray(x)?x:(pick(x,ks)||[])}
function fmt(v){return Number(v).toLocaleString("es-AR")}
var TOKEN=null,USER=null,certIssued=false;
var CAMPAIGN_CODE=(new URLSearchParams(location.search).get("c")||"").trim().slice(0,100);
function campaignQuery(){return CAMPAIGN_CODE?"?campaign="+encodeURIComponent(CAMPAIGN_CODE):""}
function campaignBody(extra){var d=extra||{};if(CAMPAIGN_CODE)d.campaign_code=CAMPAIGN_CODE;return JSON.stringify(d)}

TOKEN=window.EVAuth.getToken();
function saveToken(t){TOKEN=t;window.EVAuth.setToken(t)}
function api(path,opt){return window.EVApi.request(path,opt)}
var retry={};
function errHtml(msg,id){return'<div class="err"><p>'+esc(msg)+'</p><button class="btn ghost" data-retry="'+id+'">Reintentar</button></div>'}
document.addEventListener("click",function(e){var b=e.target.closest("[data-retry]");if(b&&retry[b.dataset.retry])retry[b.dataset.retry]()});

/* ---- Simulaciones ---- */
var sims=[],si=0,answered=false;
function normSim(x){var op=pick(x,["options","opciones","choices"])||[];
 return{id:x.id,from:pick(x,["from","sender","channel","title"])||"Mensaje de práctica",msg:pick(x,["message","text","mensaje","body"])||"",
 o:op.map(function(p){return typeof p==="string"?p:(p.text||p.label||p.title||"")})}}
function showS(){answered=false;$("sFb").innerHTML="";$("sNext").hidden=true;var h=$("sOpts");h.innerHTML="";
 if(!sims.length){$("sHead").textContent="";$("sMsg").textContent="No hay simulaciones disponibles por ahora.";$("sCount").textContent="";return}
 var s=sims[si];$("sHead").textContent=s.from;$("sMsg").textContent=s.msg;$("sCount").textContent="Mensaje "+(si+1)+" de "+sims.length;
 s.o.forEach(function(t,i){var b=document.createElement("button");b.type="button";b.innerHTML='<span class="opt-key" aria-hidden="true">'+String.fromCharCode(65+i)+'</span><span class="opt-text"></span>';b.lastChild.textContent=t;b.onclick=function(){ans(i,b)};h.appendChild(b)})}
function ans(i,b){if(answered)return;answered=true;var s=sims[si],bs=$("sOpts").children;
 [].forEach.call(bs,function(x){x.disabled=true});
 api("/simulations/"+encodeURIComponent(s.id)+"/answer",{method:"POST",body:campaignBody({option:i})}).then(function(r){
  var ok=pick(r,["correct","is_correct"]);if(ok==null&&typeof r.result==="string")ok=/correct|bien|ok/i.test(r.result)&&!/incorrect/i.test(r.result);
  var ci=pick(r,["correct_option","correctOption","correct_index"]),fb=pick(r,["feedback","explanation","message"])||"";
  if(ok!=null)b.className=ok?"ok":"no";if(typeof ci==="number"&&bs[ci])bs[ci].className="ok";
  $("sFb").innerHTML='<div class="fb '+(ok==null?"":ok?"fb-ok":"fb-no")+'"><strong>'+(ok==null?"Respuesta registrada":ok?"¡Bien!":"Cuidado")+"</strong>"+esc(fb)+"</div>";
  $("sNext").hidden=false;$("sNext").textContent=si<sims.length-1?"Siguiente mensaje":"Volver a empezar"}).catch(function(e){
  answered=false;[].forEach.call(bs,function(x){x.disabled=false});$("sFb").innerHTML='<div class="fb"><strong>No se pudo registrar tu respuesta</strong>'+esc(e.message)+'. Probá de nuevo.</div>'})}
$("sNext").onclick=function(){si=(si+1)%sims.length;showS()};
function loadSims(){$("sMsg").textContent="Cargando simulaciones…";$("sHead").textContent="";$("sOpts").innerHTML="";$("sCount").textContent="";
 api("/simulations").then(function(l){sims=arr(l,["simulations","items","data"]).map(normSim);si=0;showS()}).catch(function(e){$("sMsg").innerHTML="";$("sFb").innerHTML=errHtml(e.message,"sims")})}
retry.sims=loadSims;

/* ---- Módulos ---- */
var mods=[],curMod=null;
function tipList(tp){
 if(typeof tp==="string")tp=[tp];
 return(tp||[]).map(function(x){
  if(typeof x==="string")return{title:x,content:"",details:[]};
  return{title:x.title||"",content:x.content||x.text||"",details:Array.isArray(x.details)?x.details:[]};
 });
}
function normMod(m){var sp=pick(m,["sponsor_label","sponsor","seal"]);if(sp&&typeof sp==="object")sp=sp.name||sp.label||"";
 var rf=pick(m,["ref","reference","official_channel"])||"";if(rf&&typeof rf==="object")rf=rf.label||rf.name||rf.url||"";
 return{id:m.id,e:pick(m,["icon","emoji"])||"📘",t:pick(m,["title","name"])||"Módulo",s:sp||"",tips:tipList(pick(m,["tips","content","lessons","points"])),ref:rf,done:!!pick(m,["completed","done","is_completed"])};
}
var MODULE_FILES=[
 "modulo_fraudes_bancarios.json","modulo_estafas_whatsapp_sms.json","modulo_compras_seguras_marketplace.json",
 "modulo_ciberacoso_cuentas_falsas.json","modulo_billeteras_qr.json","modulo_proteccion_identidad_cuentas.json",
 "modulo_correos_fraudulentos.json","modulo_ofertas_laborales_falsas.json","modulo_enlaces_sospechosos.json"
 ];
function loadExpandedModules(base){
 return Promise.all(MODULE_FILES.map(function(file){
  return fetch(file,{cache:"no-cache"}).then(function(r){if(!r.ok)throw new Error("No se pudo cargar "+file);return r.json()}).catch(function(){return null});
 })).then(function(files){
  var expanded=files.filter(function(x){return x&&x.id}).map(function(raw){
   var old=base.find(function(m){return String(m.id)===String(raw.id)})||{};
   return{id:raw.id,e:raw.icon||old.e||"📘",t:raw.title||old.t||"Módulo",s:old.s||raw.sponsor_label||raw.sponsor||"",tips:tipList(raw.tips||raw.lessons||raw.content),ref:raw.ref||raw.reference||old.ref||"",done:!!old.done};
  });
  if(!expanded.length)return base;
  var ids=expanded.map(function(m){return String(m.id)});
  return expanded.concat(base.filter(function(m){return ids.indexOf(String(m.id))<0}));
 });
}
function moduleArtwork(id){var map={banco:"modulo-banco.svg",wapp:"modulo-whatsapp.svg",compras:"modulo-compras.svg",acoso:"modulo-ciberacoso.svg",billeteras_qr:"modulo-billeteras-qr.svg",identidad_digital:"modulo-identidad-digital.svg",correos_fraudulentos:"modulo-correos.svg",ofertas_laborales_falsas:"modulo-ofertas.svg",enlaces_sospechosos:"modulo-enlaces.svg"};return "assets/photos/"+(map[String(id||"").toLowerCase()]||"hero-comunidad.svg")}
function renderMods(){var h=$("mods");h.innerHTML="";
 if(!mods.length)h.innerHTML='<p class="note">No hay módulos disponibles por ahora.</p>';
 mods.forEach(function(m,ix){var b=document.createElement("button");b.className="mod"+(m.done?" is-done":"");b.type="button";b.setAttribute("aria-label",m.t+(m.done?", módulo completado":", abrir módulo"));
 b.innerHTML='<span class="mod-media"><img class="mod-art" src="'+moduleArtwork(m.id)+'" alt="" loading="lazy" width="480" height="300"><span class="mod-num">Módulo '+(ix+1)+'</span>'+(m.done?'<span class="mod-done"><svg class="i" aria-hidden="true"><use href="#i-check"/></svg>Completado</span>':'')+'</span><span class="mod-body"><h3>'+esc(m.t)+'</h3>'+(m.s?'<span class="seal">'+esc(m.s)+'</span>':'')+'<span class="mod-meta"><span class="t"><svg class="i" aria-hidden="true"><use href="#i-clock"/></svg>5 min</span><span class="go">'+(m.done?"Repasar":"Comenzar")+'<svg class="i" aria-hidden="true"><use href="#i-arrow"/></svg></span></span></span>';
 b.onclick=function(){openL(m)};h.appendChild(b)});
 var n=mods.filter(function(m){return m.done}).length,t=mods.length;
 $("pfill").style.width=(t?n/t*100:0)+"%";$("pbar").setAttribute("aria-valuenow",n);$("pbar").setAttribute("aria-valuemax",t);
 $("ptxt").textContent=n+" de "+t+" módulos completados"}
function loadModules(){$("mods").innerHTML='<div class="skel" role="status" aria-label="Cargando módulos"></div><div class="skel"></div><div class="skel"></div>';
 api("/modules"+campaignQuery()).then(function(l){var base=arr(l,["modules","items","data"]).map(normMod);return loadExpandedModules(base)}).then(function(list){mods=list;renderMods();loadCert()}).catch(function(e){$("mods").innerHTML=errHtml(e.message,"mods")})}
retry.mods=loadModules;
function relatedSimulation(m){var patterns={
 banco:/banco|token|cuenta bancaria|transferencia/i,wapp:/whatsapp|sms|mensaje|n[uú]mero nuevo|familiar/i,
 compras:/compra|marketplace|vendedor|producto|env[ií]o/i,acoso:/acoso|hostig|cuenta falsa|perfil falso/i,
 billeteras_qr:/billetera|qr|alias|comprobante|pago|transferencia/i,identidad_digital:/identidad|cuenta|contrase[nñ]a|dni|suplantaci[oó]n/i,
 correos_fraudulentos:/correo|email|remitente|factura|adjunto|cuenta bloqueada/i,
 ofertas_laborales_falsas:/oferta laboral|empleo|trabajo|vacante|curr[ií]culum|postul/i,
 enlaces_sospechosos:/enlace|link|url|dominio|paquete|entrega|seguimiento|https?:|bit\\.ly|\\.net|\\.info/i};
 var rx=patterns[String(m.id||"").toLowerCase()];if(!rx)return -1;
 for(var i=0;i<sims.length;i++){var s=sims[i];var text=[s.from,s.msg].concat(s.o||[]).join(" ");if(rx.test(text))return i}
 return -1;
}
function showLesson(m,msg){var l=$("lesson");
 var lessonHtml=m.tips.length?'<ol class="tips">'+m.tips.map(function(t){
  if(typeof t==="string")t={title:t,content:"",details:[]};
  var title=t.title||"Lección",content=t.content||"",details=Array.isArray(t.details)?t.details:[];
  return '<li><div class="tip-copy">'+(title?'<h4>'+esc(title)+'</h4>':'')+(content?'<p>'+esc(content)+'</p>':'')+(details.length?'<ul class="tip-details">'+details.map(function(d){return'<li>'+esc(d)+'</li>'}).join("")+'</ul>':'')+'</div></li>';
 }).join("")+'</ol>':'<p>Este módulo todavía no tiene contenido.</p>';
 var related=relatedSimulation(m);
 var practice=related>=0?'<div class="row"><button class="btn ghost" id="practiceRelated" type="button">Practicar una situación relacionada</button></div>':"";
 l.innerHTML='<div class="lesson"><div class="lesson-head"><img class="lesson-img" src="'+moduleArtwork(m.id)+'" alt="" width="480" height="300" loading="lazy"><div><span class="eyebrow">Módulo de 5 minutos</span><h3>'+esc(m.t)+'</h3></div></div><div class="lesson-body">'+lessonHtml
 +(m.ref?'<div class="ref"><svg class="i" aria-hidden="true"><use href="#i-info"/></svg><div>'+esc(m.ref)+'</div></div>':'')+(msg?'<p class="note" role="alert">'+esc(msg)+'</p>':'')+practice
 +'<div class="row"><button class="btn" id="mk">'+(m.done?"Ya completado":"Marcar como completado")+'</button><button class="btn ghost" id="cl">Cerrar</button></div></div></div>';
 if(related>=0){$("practiceRelated").onclick=function(){si=related;showS();$("practica").scrollIntoView({behavior:"smooth",block:"start"})}}
 var mk=$("mk");mk.disabled=m.done;
 mk.onclick=function(){if(!USER){showView("auth");authScreen("log",{note:"Iniciá sesión para guardar tu progreso."});return}mk.disabled=true;api("/modules/"+encodeURIComponent(m.id)+"/complete",{method:"POST",body:campaignBody({})}).then(function(){m.done=true;renderMods();showLesson(m);loadCert()}).catch(function(e){showLesson(m,"No se pudo marcar como completado: "+e.message)})};
 $("cl").onclick=function(){l.innerHTML=""};l.scrollIntoView({behavior:"smooth",block:"nearest"})}
function openL(m){curMod=m;showLesson(m)}
retry.lesson=function(){if(curMod)openL(curMod)};

/* ---- Verificador ---- */
function showRes(d){var lv=String(d.risk||"").toLowerCase();if(["alto","medio","bajo"].indexOf(lv)<0)lv="medio";
 var sg=Array.isArray(d.signals)?d.signals:[];
 var acts={bloquear_y_denunciar:"Bloqueá el contacto y denunciá ante los canales oficiales de tu jurisdicción.",verificar_canal_oficial:"Verificá por el canal oficial.",ignorar:"Ignorá el mensaje."};
 var ac=d.action?(acts[d.action]||esc(String(d.action).replace(/_/g," "))):"";
 var ic={alto:"alert",medio:"alert",bajo:"shield-check"}[lv];
 $("vres").innerHTML='<div class="res '+lv+'"><div class="res-head"><span class="res-ic"><svg class="i" aria-hidden="true"><use href="#i-'+ic+'"/></svg></span><div><span class="res-level">Riesgo: '+lv+'</span>'+(d.title?'<h3>'+esc(d.title)+'</h3>':'')+'</div></div>'
 +(sg.length?'<h4>Señales detectadas</h4><ul class="signals">'+sg.map(function(g){return"<li>"+esc(g)+"</li>"}).join("")+"</ul>":"<p>Sin señales detectadas.</p>")
 +(d.advice?'<h4>Recomendación</h4><p class="advice">'+esc(d.advice)+'</p>':"")
 +(ac?'<p class="todo"><b>Qué hacer:</b> '+ac+'</p>':"")
 +'<div class="ref">Si ya te estafaron, contactá a tu banco o proveedor por sus canales oficiales y realizá la denuncia ante la autoridad competente de tu jurisdicción.</div></div>'}
function check(){var t=$("vt").value.trim(),r=$("vres");
 if(!t){r.innerHTML='<div class="res"><h3>Falta el mensaje</h3>Pegá el texto o link que recibiste para analizarlo.</div>';$("vt").focus();return}
 r.innerHTML='<div class="res"><h3>Analizando…</h3></div>';$("vgo").disabled=true;
 api("/analyze",{method:"POST",body:campaignBody({text:t,channel:$("vch").value})}).then(function(d){
  if(!d||!d.risk)throw new Error("El servidor devolvió una respuesta inesperada");showRes(d)}).catch(function(e){
  r.innerHTML='<div class="err"><p>No pudimos analizar el mensaje. '+esc(e.message)+'.</p></div>'}).then(function(){$("vgo").disabled=false})}
$("vgo").onclick=check;
$("vex").onclick=function(){$("vt").value="Hola, soy del Banco X. Detectamos un movimiento sospechoso. Para cancelarlo, pasame el código que te acabamos de enviar.";check()};
$("vt").addEventListener("input",function(){var n=$("vt").value.length;$("vcounter").textContent=n+" / 3000 caracteres";$("vcounter").classList.toggle("limit",n>=2800)});

/* ---- Certificado ---- */
function loadCert(){if(!USER)return;var c=$("certBox");api("/certificate").then(renderCert).catch(function(e){c.innerHTML=errHtml(e.message,"cert")})}
retry.cert=loadCert;
$("certVerifyButton").onclick=function(){
 var code=$("certVerifyCode").value.trim().toUpperCase(),out=$("certVerifyResult");
 if(!code){out.textContent="Ingresá el código del certificado.";return}
 $("certVerifyButton").disabled=true;out.textContent="Consultando el registro…";
 api("/certificate/verify/"+encodeURIComponent(code)).then(function(r){
  if(!r.valid){out.innerHTML='<span class="fb fb-no">No encontramos un certificado válido con ese código.</span>';return}
  var date=r.issued_at?new Date(r.issued_at).toLocaleDateString("es-AR"):"";
  out.innerHTML='<span class="fb fb-ok"><strong>Certificado válido</strong><br>Emitido a nombre de '+esc(r.name||"Titular")+'.'+(date?' Fecha de emisión: '+esc(date)+'.':'')+' Tipo: '+esc(r.type||"participación")+'.</span>';
 }).catch(function(e){out.textContent="No se pudo consultar el certificado: "+e.message}).then(function(){$("certVerifyButton").disabled=false});
};
function certCard(name,code){return'<div class="cert"><div class="cert-in"><svg class="seal-svg" viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1478F0"/><stop offset="1" stop-color="#031451"/></linearGradient></defs><path d="M16 2 4 7v8c0 7.5 5 13 12 15 7-2 12-7.5 12-15V7z" fill="url(#cg)"/><path d="M10.5 16.5l4 4 7.5-8.5" fill="none" stroke="#22D3EE" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="eyebrow">Certificado</span><h3>Participación en Prevención Digital</h3><p>Se certifica que</p><div class="name">'+esc(name||"")+'</div><p>completó la formación de prevención de estafas digitales.</p><p>Formación en prevención de estafas digitales</p>'+(code?'<span class="code">Código: '+esc(code)+'</span>':'')+'</div></div>'}
function renderCert(st){var c=$("certBox");st=st||{};if(st.certificate&&typeof st.certificate==="object")st=Object.assign({},st,st.certificate);
 var issued=!!pick(st,["issued","emitido","has_certificate"])||st.status==="issued",el=!!pick(st,["eligible","can_issue","unlocked","elegible"]);
 if(issued){if(!certIssued){certIssued=true;renderUser()}c.innerHTML=certCard(pick(st,["name","holder"]),pick(st,["code","certificate_id","id"]));return}
 if(el){c.innerHTML='<label for="nm" class="lbl">Nombre y apellido para el certificado</label><input class="field" id="nm" autocomplete="name"><div class="row"><button class="btn" id="gen">Generar certificado</button></div><p class="note" id="cerr" role="alert"></p>';
  $("gen").onclick=function(){var v=$("nm").value.trim();if(!v){$("nm").focus();return}$("gen").disabled=true;$("cerr").textContent="";
   api("/certificate",{method:"POST",body:JSON.stringify({name:v})}).then(function(r){var x=(r&&r.certificate)||r||{};renderCert({issued:true,name:pick(x,["name","holder"])||v,code:pick(x,["code","certificate_id","id"])})}).catch(function(e){$("gen").disabled=false;$("cerr").textContent="No se pudo emitir el certificado: "+e.message})};return}
 var n=mods.filter(function(m){return m.done}).length;
 c.innerHTML='<p class="note">'+(mods.length?"Te faltan "+(mods.length-n)+" módulos para desbloquear el certificado.":"Completá los módulos para desbloquear el certificado.")+'</p>'}

/* ---- Cuenta ---- */
var pendEmail="";
function normUser(r){var u=(r&&(r.user||r.data))||r||{};return{name:u.name||u.full_name||"",email:u.email||"",verified:pick(u,["verified","email_verified"])!==false}}
function renderUser(){var u=$("uarea"),vb=$("vbanner");vb.innerHTML="";
 if(!USER){u.innerHTML='<button class="btn ghost" id="uIn">Ingresar</button>';$("uIn").onclick=function(){showView("auth");authScreen("log")};return}
 var st=certIssued?["Certificado obtenido","cert"]:USER.verified?["Cuenta activa","ok"]:["Verificando","pend"];
 u.innerHTML='<span class="chip '+st[1]+'">'+st[0]+'</span><span class="avatar" aria-hidden="true">'+esc((USER.name||USER.email||"?").trim().charAt(0).toUpperCase())+'</span><span class="uname">'+esc(USER.name)+'</span><button class="btn ghost" id="uOut">Salir</button>';
 $("uOut").onclick=logout;
 if(!USER.verified){vb.innerHTML='<div class="err"><p>Verificá tu email para activar la cuenta. Te enviamos un link a <b>'+esc(USER.email)+'</b>.</p><button class="btn ghost" id="uRe">Reenviar email</button> <span class="note" id="uReMsg" role="status"></span></div>';
  $("uRe").onclick=function(){resend(USER.email,$("uRe"),$("uReMsg"))}}}
function applyGate(){$("gate").hidden=!!USER;$("mine").hidden=!USER}
function resend(email,btn,out){btn.disabled=true;out.textContent="";
 api("/auth/resend-verification",{method:"POST",body:JSON.stringify({email:email})}).then(function(r){out.textContent=pick(r,["message"])||"Te reenviamos el email."}).catch(function(e){out.textContent="No se pudo reenviar: "+e.message}).then(function(){btn.disabled=false})}
function endSession(expired){saveToken(null);USER=null;certIssued=false;renderUser();applyGate();loadModules();
 if(expired){showView("auth");authScreen("log",{note:"Tu sesión venció. Iniciá sesión de nuevo."})}else showView("vecino")}
function logout(){api("/auth/logout",{method:"POST"}).catch(function(){}).then(function(){endSession()})}
function setErr(t){var e=$("aErr");if(e)e.textContent=t||""}
function authScreen(n,o){o=o||{};var b=$("aBody");
 if(n==="reg"){$("aTitle").textContent="Crear cuenta";
  b.innerHTML='<form id="fReg" novalidate><label class="lbl" for="rn">Nombre</label><input class="field" id="rn" autocomplete="name"><label class="lbl" for="re">Email</label><input class="field" id="re" type="email" autocomplete="email"><label class="lbl" for="rp">Contraseña (mínimo 8 caracteres)</label><input class="field" id="rp" type="password" autocomplete="new-password"><label class="lbl" for="rm">Municipio</label><input class="field" id="rm" autocomplete="off" placeholder="Ingresá tu municipio"><p class="note" id="aErr" role="alert"></p><div class="row"><button class="btn" id="aGo" type="submit">Crear cuenta</button><button class="btn ghost" type="button" id="aSw">Ya tengo cuenta</button></div></form>';
  $("aSw").onclick=function(){authScreen("log")};
  $("fReg").onsubmit=function(ev){ev.preventDefault();
   var d={name:$("rn").value.trim(),email:$("re").value.trim(),password:$("rp").value,municipality:$("rm").value.trim()};
   if(!d.name||!d.municipality){setErr("Completá tu nombre y tu municipio.");return}
   if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(d.email)){setErr("Ingresá un email válido.");return}
   if(d.password.length<8){setErr("La contraseña debe tener al menos 8 caracteres.");return}
   setErr("");$("aGo").disabled=true;
   api("/auth/register",{method:"POST",body:JSON.stringify(d)}).then(function(r){if(r.ok===false)throw new Error(r.message||"No se pudo crear la cuenta");
    pendEmail=(r.user&&r.user.email)||d.email;authScreen("check",{message:r.message})}).catch(function(x){$("aGo").disabled=false;setErr(x.message)})};
  return}
 if(n==="forgot"){$("aTitle").textContent="Recuperar contraseña";
 b.innerHTML='<form id="fForgot" novalidate><label class="lbl" for="fe">Email de tu cuenta</label><input class="field" id="fe" type="email" autocomplete="email" value="'+esc(o.email||"")+'"><p class="note" id="aErr" role="alert"></p><div class="row"><button class="btn" id="aGo" type="submit">Enviar enlace</button><button class="btn ghost" type="button" id="aBack">Volver</button></div></form>';
 $("aBack").onclick=function(){authScreen("log",{email:o.email})};
 $("fForgot").onsubmit=function(ev){ev.preventDefault();var email=$("fe").value.trim();if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){setErr("Ingresá un email válido.");return}
 $("aGo").disabled=true;api("/auth/forgot-password",{method:"POST",body:JSON.stringify({email:email,portal:"citizen"})}).then(function(r){pendEmail=email;authScreen("forgotSent",{email:email,message:r.message||"Si la cuenta existe, recibirás un enlace de recuperación."})}).catch(function(e){$("aGo").disabled=false;setErr(e.message)})};return}
 if(n==="forgotSent"){$("aTitle").textContent="Revisá tu email";
 b.innerHTML='<div class="lesson"><div class="lesson-body"><h3 style="margin-bottom:10px">Enlace de recuperación solicitado</h3><p>'+esc(o.message||"Si la cuenta existe, recibirás un enlace para restablecer tu contraseña.")+'</p><p><b>'+esc(o.email||"")+'</b></p><p class="note">Abrí el enlace de recuperación del correo. Si no aparece, revisá spam y correo no deseado.</p><p class="note" id="aMsg" role="status"></p><div class="row"><button class="btn" id="aAgain">Enviar de nuevo</button><button class="btn ghost" id="aLg">Volver a iniciar sesión</button></div></div></div>';
 $("aAgain").onclick=function(){$("aAgain").disabled=true;api("/auth/forgot-password",{method:"POST",body:JSON.stringify({email:o.email,portal:"citizen"})}).then(function(r){$("aMsg").textContent=r.message||"Si la cuenta existe, recibirás otro enlace."}).catch(function(e){$("aMsg").textContent=e.message}).then(function(){$("aAgain").disabled=false})};
 $("aLg").onclick=function(){authScreen("log",{email:o.email})};return}
 if(n==="reset"){$("aTitle").textContent="Restablecer contraseña";
 b.innerHTML='<form id="fReset" novalidate><label class="lbl" for="rpw">Nueva contraseña (mínimo 8 caracteres)</label><input class="field" id="rpw" type="password" autocomplete="new-password"><p class="note" id="aErr" role="alert"></p><div class="row"><button class="btn" id="aGo" type="submit">Guardar contraseña</button></div></form>';
 $("fReset").onsubmit=function(ev){ev.preventDefault();var pw=$("rpw").value;if(pw.length<8){setErr("La contraseña debe tener al menos 8 caracteres.");return}
 $("aGo").disabled=true;api("/auth/reset-password",{method:"POST",body:JSON.stringify({access_token:o.token,refresh_token:o.refresh,password:pw})}).then(function(){window.history.replaceState(null,"",window.location.pathname);authScreen("log",{note:"Contraseña actualizada. Ya podés iniciar sesión."})}).catch(function(e){$("aGo").disabled=false;setErr(e.message)})};return}
 if(n==="check"){$("aTitle").textContent="Revisá tu email";
  b.innerHTML='<div class="lesson"><div class="lesson-body"><h3 style="margin-bottom:10px">Te enviamos un email</h3><p>'+esc(o.message||"Te enviamos un email para confirmar tu cuenta.")+'</p><p><b>'+esc(pendEmail)+'</b></p><p class="note">Abrí el link del mail para verificar tu cuenta. Si no lo ves, mirá en la carpeta de spam.</p><p class="note" id="aMsg" role="status"></p><div class="row"><button class="btn" id="aRe">Reenviar email</button><button class="btn ghost" id="aLg">Ya verifiqué mi cuenta</button></div></div></div>';
  $("aRe").onclick=function(){resend(pendEmail,$("aRe"),$("aMsg"))};$("aLg").onclick=function(){authScreen("log",{email:pendEmail})};return}
 $("aTitle").textContent="Iniciar sesión";
 b.innerHTML=(o.note?'<div class="fb" style="margin-bottom:6px" role="status">'+esc(o.note)+'</div>':'')+'<form id="fLog" novalidate><label class="lbl" for="le">Email</label><input class="field" id="le" type="email" autocomplete="email" value="'+esc(o.email||"")+'"><label class="lbl" for="lp">Contraseña</label><input class="field" id="lp" type="password" autocomplete="current-password"><p class="note" id="aErr" role="alert"></p><div class="row"><button class="btn" id="aGo" type="submit">Iniciar sesión</button><button class="btn ghost" type="button" id="aSw">Crear cuenta</button></div><p class="note"><button class="text-link" id="aForgot" type="button">Olvidé mi contraseña</button></p></form>';
 $("aSw").onclick=function(){authScreen("reg")};$("aForgot").onclick=function(){authScreen("forgot",{email:$("le").value.trim()})};
 $("fLog").onsubmit=function(ev){ev.preventDefault();var email=$("le").value.trim(),pw=$("lp").value;
  if(!email||!pw){setErr("Ingresá tu email y tu contraseña.");return}
  setErr("");$("aGo").disabled=true;
  api("/auth/login",{method:"POST",body:JSON.stringify({email:email,password:pw})}).then(function(r){var t=pick(r,["token","access_token"]);if(!t)throw new Error("El servidor no devolvió una sesión");saveToken(t);
   if(r.user){USER=normUser(r);return}return api("/auth/me").then(function(m){USER=normUser(m)})}).then(function(){renderUser();applyGate();loadModules();showView("vecino")}).catch(function(x){
   if(!USER)saveToken(null);$("aGo").disabled=false;
   if(x.status===403||/verific|confirm/i.test(x.message)){pendEmail=email;authScreen("check",{message:"Tu cuenta todavía no está verificada. Revisá tu email o pedí que te lo reenviemos."})}
   else setErr(x.status===401?"Email o contraseña incorrectos.":x.message)})}}
function showView(v){$("vecino").hidden=v!=="vecino";$("auth").hidden=v!=="auth";window.scrollTo(0,0)}
$("gReg").onclick=function(){showView("auth");authScreen("reg")};$("gLog").onclick=function(){showView("auth");authScreen("log")};
renderUser();applyGate();loadSims();
if(TOKEN){api("/auth/me").then(function(m){USER=normUser(m)}).catch(function(e){if(e.status===401)saveToken(null)}).then(function(){renderUser();applyGate();loadModules()})}else loadModules();
if(/[?&]verified=(1|true)/.test(location.search)){showView("auth");authScreen("log",{note:"¡Cuenta verificada! Ya podés iniciar sesión."})}
 if(/[?&]reset=1/.test(location.search)){var recoveryParams=new URLSearchParams(location.hash.slice(1)),recoveryToken=recoveryParams.get("access_token"),recoveryRefresh=recoveryParams.get("refresh_token");showView("auth");if(recoveryToken&&recoveryRefresh)authScreen("reset",{token:recoveryToken,refresh:recoveryRefresh});else authScreen("log",{note:"El enlace de recuperación está incompleto o venció. Solicitá uno nuevo desde esta pantalla."})}
