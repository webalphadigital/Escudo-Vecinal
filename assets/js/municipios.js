(function(){ "use strict";
 var $=function(id){return document.getElementById(id)},user=null,lastData=null;
 function esc(v){return String(v==null?"":v).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
 function fmt(v){return Number(v).toLocaleString("es-AR")}
 function showLogin(note){$("muniLogin").hidden=false;$("metricsArea").hidden=true;if(note)$("loginNote").textContent=note}
 function showMetrics(){ $("muniLogin").hidden=true;$("metricsArea").hidden=false;$("accountName").textContent=user&&user.name?user.name:"Cuenta institucional"; }
 function authMe(){return window.EVApi.request("/auth/me").then(function(r){user=r.user||r;return user})}
 function login(email,password){return window.EVApi.request("/auth/login",{method:"POST",body:{email:email,password:password}}).then(function(r){if(!r.token)throw new Error("El servidor no devolvió una sesión.");window.EVAuth.setToken(r.token);user=r.user||null;return user?user:authMe()})}
 function signOut(){window.EVApi.request("/auth/logout",{method:"POST"}).catch(function(){}).then(function(){window.EVAuth.clearToken();user=null;lastData=null;showLogin("Sesión cerrada.")})}
 $("loginForm").addEventListener("submit",function(e){e.preventDefault();var email=$("email").value.trim(),pw=$("password").value;
  $("loginError").textContent="";$("loginSubmit").disabled=true;
  if(!email||!pw){$("loginError").textContent="Ingresá email y contraseña.";$("loginSubmit").disabled=false;return}
  login(email,pw).then(function(){showMetrics();loadMetrics()}).catch(function(err){if(err.status===403)$("loginError").textContent="La cuenta todavía no está verificada. Revisá el correo de confirmación.";else $("loginError").textContent=err.status===401?"Email o contraseña incorrectos.":err.message}).then(function(){$("loginSubmit").disabled=false});
 });
 $("logout").addEventListener("click",signOut);
 $("showForgot").addEventListener("click",function(){$("loginForm").hidden=true;$("forgotForm").hidden=false;$("recoveryEmail").value=$("email").value.trim();$("recoveryMessage").textContent=""});
 $("recoveryCancel").addEventListener("click",function(){$("forgotForm").hidden=true;$("loginForm").hidden=false});
 $("forgotForm").addEventListener("submit",function(e){e.preventDefault();var email=$("recoveryEmail").value.trim();$("recoverySubmit").disabled=true;$("recoveryMessage").textContent="";
  window.EVApi.request("/auth/forgot-password",{method:"POST",body:{email:email,portal:"institution"}}).then(function(r){$("recoveryMessage").textContent=r.message||"Si la cuenta existe, recibirás un enlace de recuperación."}).catch(function(err){$("recoveryMessage").textContent="No se pudo solicitar la recuperación: "+err.message}).then(function(){$("recoverySubmit").disabled=false});
 });
 function periodDates(){var v=$("period").value;if(v==="all")return null;var now=new Date(),utcDay=now.getUTCDay(),daysSinceMonday=(utcDay+6)%7;var to=new Date(Date.UTC(now.getUTCFullYear(),now.getUTCMonth(),now.getUTCDate()-daysSinceMonday));var from=new Date(to.getTime()-7*86400000);return{from:from.toISOString(),to:to.toISOString()}}
 function setStatus(message){$("metricsStatus").textContent=message||""}
 function chart(title,rows){if(!rows.length)return "";var max=Math.max.apply(null,rows.map(function(x){return Number(x.value)||0}));return '<section class="chart"><h3>'+esc(title)+'</h3>'+rows.map(function(x){var n=Number(x.value)||0,w=max?Math.max(2,n/max*100):0;return '<div class="hbar"><span>'+esc(x.name)+'</span><div class="t"><i style="width:'+w+'%"></i></div><b>'+fmt(n)+'</b></div>'}).join("")+'</section>'}
 function comparison(data){var c=data.comparison||{},labels={simulations:"Simulaciones",verifications:"Verificaciones",detection_rate:"Tasa de aciertos"},html="";
 Object.keys(labels).forEach(function(k){var x=c[k];if(!x||x.current==null||x.previous==null)return;var delta=Number(x.change)||0,sign=delta>0?"+":"";html+='<div class="comparison-item"><strong>'+sign+fmt(delta)+(k==="detection_rate"?" puntos":"")+'</strong><span>'+labels[k]+': período actual '+fmt(x.current)+' · anterior '+fmt(x.previous)+'</span></div>'});
 return html?'<h3>Comparación con el período anterior</h3><div class="comparison-grid">'+html+'</div>':""}
 function render(data){lastData=data||{};var h="",cards=[];
 [["Simulaciones realizadas",data.simulations],["Verificaciones realizadas",data.verifications],["Tasa de aciertos",data.detection_rate==null?null:data.detection_rate+"%"]].forEach(function(x){if(x[1]==null)return;cards.push('<div class="kpi"><b>'+esc(typeof x[1]==="number"?fmt(x[1]):x[1])+'</b><span>'+esc(x[0])+'</span></div>')});
 if(cards.length)h+='<div class="kpis">'+cards.join("")+'</div>';
 var scams=Array.isArray(data.scam_types)?data.scam_types.map(function(x){return{name:x.name,value:x.value}}):[];
 if(scams.length)h+=chart("Categorías de consultas agregadas",scams);
 var modules=Array.isArray(data.modules)?data.modules.map(function(x){return{name:x.title||x.id,value:x.completed}}):[];
 if(modules.length)h+=chart("Módulos completados (datos agregados)",modules);
 h+=comparison(data);
 if(!h)h='<div class="metric-empty"><strong>No hay datos suficientes para mostrar indicadores en este período.</strong><p>Los grupos que no alcanzan el umbral de privacidad K_MIN se ocultan. No se muestran mensajes individuales ni información identificable.</p></div>';
 $("metricsContent").innerHTML=h;
 $("metricsMunicipality").textContent=data.municipality?"Indicadores agregados de "+data.municipality:"Indicadores institucionales";
 setStatus("Los indicadores se reciben ya agregados desde la API. No se descargan mensajes individuales.");
 }
 function loadMetrics(){setStatus("Cargando indicadores agregados…");$("metricsContent").innerHTML="";
 var d=periodDates(),query=d?"?from="+encodeURIComponent(d.from)+"&to="+encodeURIComponent(d.to):"";
 window.EVApi.request("/municipality/metrics"+query).then(render).catch(function(err){
  if(err.status===401){window.EVAuth.clearToken();showLogin("Tu sesión venció. Iniciá sesión nuevamente.");return}
  if(err.status===403){showMetrics();$("metricsContent").innerHTML='<div class="metric-empty"><strong>Esta cuenta todavía no tiene habilitación institucional.</strong><p>Podés solicitar acceso a Alpha Digital mediante el canal institucional. El acceso se habilita para cuentas autorizadas.</p><p><a class="btn" href="https://wa.me/5493884967704?text=Hola%2C%20quiero%20solicitar%20la%20habilitaci%C3%B3n%20institucional%20de%20Escudo%20Vecinal" target="_blank" rel="noopener noreferrer">Solicitar habilitación por WhatsApp</a></p></div>';$("metricsMunicipality").textContent="Acceso institucional pendiente";setStatus("");return}
  setStatus("No se pudieron cargar los indicadores: "+err.message);
 });
 }
 $("period").addEventListener("change",loadMetrics);
 $("refreshMetrics").addEventListener("click",loadMetrics);
 $("exportCsv").addEventListener("click",function(){if(!lastData)return;var rows=[["Indicador","Valor"]];
 if(lastData.municipality)rows.push(["Municipio",lastData.municipality]);
 ["simulations","verifications","detection_rate"].forEach(function(k){if(lastData[k]!=null)rows.push([k,lastData[k]])});
 (lastData.scam_types||[]).forEach(function(x){rows.push(["Categoría: "+(x.name||""),x.value])});
 (lastData.modules||[]).forEach(function(x){rows.push(["Módulo completado: "+(x.title||x.id||""),x.completed])});
 Object.keys(lastData.comparison||{}).forEach(function(k){var x=lastData.comparison[k];if(x)rows.push(["Comparación "+k,"actual="+x.current+"; anterior="+x.previous+"; cambio="+x.change])});
 var csv=rows.map(function(row){return row.map(function(v){return '"'+String(v==null?"":v).replace(/"/g,'""')+'"'}).join(",")}).join("\r\n");
 var blob=new Blob(["\uFEFF"+csv],{type:"text/csv;charset=utf-8"}),url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="reporte-escudo-vecinal.csv";a.click();URL.revokeObjectURL(url);
 });
 $("printReport").addEventListener("click",function(){window.print()});
 if(/[?&]reset=1/.test(window.location.search)){
  var recoveryParams=new URLSearchParams(window.location.hash.slice(1)),recoveryToken=recoveryParams.get("access_token"),recoveryRefresh=recoveryParams.get("refresh_token");
  if(recoveryToken&&recoveryRefresh){
   $("muniLogin").innerHTML='<div class="auth-card"><h2>Restablecer contraseña institucional</h2><p class="note" id="loginNote" role="status"></p><form id="institutionResetForm"><label class="lbl" for="institutionNewPassword">Nueva contraseña (mínimo 8 caracteres)</label><input class="field" id="institutionNewPassword" type="password" minlength="8" autocomplete="new-password" required><p class="note" id="institutionResetMessage" role="alert"></p><div class="row"><button class="btn" id="institutionResetSubmit" type="submit">Guardar contraseña</button></div></form></div>';
   $("institutionResetForm").addEventListener("submit",function(e){e.preventDefault();var password=$("institutionNewPassword").value;if(password.length<8){$("institutionResetMessage").textContent="La contraseña debe tener al menos 8 caracteres.";return}
    $("institutionResetSubmit").disabled=true;window.EVApi.request("/auth/reset-password",{method:"POST",body:{access_token:recoveryToken,refresh_token:recoveryRefresh,password:password}}).then(function(){window.history.replaceState(null,"",window.location.pathname);showLogin("Contraseña actualizada. Ya podés iniciar sesión.")}).catch(function(err){$("institutionResetMessage").textContent=err.message;$("institutionResetSubmit").disabled=false});
   });
  }else showLogin("El enlace no contiene un token de recuperación válido. Solicitá uno nuevo.");
 }else if(window.EVAuth.getToken()){authMe().then(function(){showMetrics();loadMetrics()}).catch(function(){window.EVAuth.clearToken();showLogin()})}else showLogin();
})();