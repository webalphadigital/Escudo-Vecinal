(function(){
 "use strict";
 var $=function(id){return document.getElementById(id)};
 var panel=$("passwordResetPanel"), login=$("muniLogin");
 function setStatus(id,msg){var el=$(id);if(el)el.textContent=msg||""}
 function hashParams(){var raw=window.location.hash.replace(/^#/,"");return new URLSearchParams(raw)}
 function showReset(token){
  if(!panel)return;
  panel.hidden=false;login.hidden=true;
  $("metricsArea").hidden=true;
  panel.dataset.recoveryToken=token;
  setStatus("passwordResetStatus","El enlace fue validado. Elegí una contraseña nueva de al menos 8 caracteres.");
  panel.scrollIntoView({behavior:"smooth",block:"center"});
 }
 var params=hashParams();
 if(new URLSearchParams(location.search).get("reset")==="1"){
  var token=params.get("access_token");
  var type=params.get("type");
  if(token && type==="recovery"){showReset(token)}
  else {setStatus("loginError","El enlace de recuperación no es válido o ya venció. Solicitá uno nuevo.");}
 }
 var forgot=$("forgotPasswordLink");
 if(forgot)forgot.addEventListener("click",function(e){
  e.preventDefault();
  var email=$("email").value.trim();
  if(!email){setStatus("forgotPasswordStatus","Primero ingresá tu correo electrónico en el campo Email.");$("email").focus();return}
  if(!window.EVApi||typeof window.EVApi.request!=="function"){setStatus("forgotPasswordStatus","El servicio de recuperación no está disponible. Recargá la página e intentá nuevamente.");return}
  forgot.disabled=true;
  setStatus("forgotPasswordStatus","Enviando solicitud…");
  window.EVApi.request("/auth/forgot-password",{method:"POST",body:{email:email}})
   .then(function(r){setStatus("forgotPasswordStatus",r.message||"Si la cuenta existe, recibirás un correo con el enlace para restablecer la contraseña. Revisá también Spam.")})
   .catch(function(err){setStatus("forgotPasswordStatus","No pudimos enviar la solicitud: "+err.message)})
   .then(function(){forgot.disabled=false});
 });
 var form=$("passwordResetForm");
 if(form)form.addEventListener("submit",function(e){
  e.preventDefault();
  var token=panel.dataset.recoveryToken||"",p=$("newPassword").value,c=$("confirmPassword").value;
  if(p.length<8){setStatus("passwordResetStatus","La contraseña debe tener al menos 8 caracteres.");return}
  if(p!==c){setStatus("passwordResetStatus","Las contraseñas no coinciden.");return}
  $("passwordResetSubmit").disabled=true;
  setStatus("passwordResetStatus","Actualizando contraseña…");
  window.EVApi.request("/auth/reset-password",{method:"POST",body:{token:token,password:p}})
   .then(function(r){
    panel.dataset.recoveryToken="";
    history.replaceState(null,"",location.pathname);
    form.reset();
    setStatus("passwordResetStatus",(r.message||"Contraseña actualizada.")+" Ya podés iniciar sesión con tu nueva contraseña.");
    panel.hidden=true;login.hidden=false;
    setStatus("loginNote","Contraseña recuperada. Iniciá sesión con tu nueva contraseña.");
   })
   .catch(function(err){setStatus("passwordResetStatus",err.message||"No pudimos actualizar la contraseña. Solicitá un enlace nuevo.")})
   .then(function(){$("passwordResetSubmit").disabled=false});
 });
})();