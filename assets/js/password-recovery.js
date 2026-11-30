(function(){
 "use strict";
 var $=function(id){return document.getElementById(id)};
 var panel=$("passwordResetPanel"), login=$("muniLogin");
 function setStatus(id,msg){var el=$(id);if(el)el.textContent=msg||""}
 function showOtp(email){
  if(!panel)return;
  panel.hidden=false;login.hidden=true;
  $("metricsArea").hidden=true;
  $("recoveryEmail").value=email||$("email").value.trim();
  setStatus("passwordResetStatus","Ingresá el código del correo y una contraseña nueva de al menos 8 caracteres.");
  panel.scrollIntoView({behavior:"smooth",block:"center"});
 }
 var query=new URLSearchParams(location.search);
 if(query.get("reset")==="1"){
  setStatus("loginError","Ingresá el código de recuperación que recibiste por correo para continuar.");
  showOtp("");
  history.replaceState(null,"",location.pathname);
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
   .then(function(r){
    setStatus("forgotPasswordStatus",r.message||"Si la cuenta existe, recibirás un código por correo.");
    showOtp(email);
   })
   .catch(function(err){setStatus("forgotPasswordStatus","No pudimos procesar la solicitud: "+err.message)})
   .then(function(){forgot.disabled=false});
 });
 var form=$("passwordResetForm");
 if(form)form.addEventListener("submit",function(e){
  e.preventDefault();
  var email=$("recoveryEmail").value.trim(),token=$("recoveryCode").value.trim();
  var p=$("newPassword").value,c=$("confirmPassword").value;
  if(!email||!token){setStatus("passwordResetStatus","Completá el email y el código recibido.");return}
  if(p.length<8){setStatus("passwordResetStatus","La contraseña debe tener al menos 8 caracteres.");return}
  if(p!==c){setStatus("passwordResetStatus","Las contraseñas no coinciden.");return}
  $("passwordResetSubmit").disabled=true;
  setStatus("passwordResetStatus","Verificando código y actualizando contraseña…");
  window.EVApi.request("/auth/verify-recovery-otp",{method:"POST",body:{email:email,token:token,password:p}})
   .then(function(r){
    form.reset();
    panel.hidden=true;login.hidden=false;
    $("email").value=email;
    setStatus("loginNote",(r.message||"Contraseña actualizada.")+" Iniciá sesión con tu nueva contraseña.");
    setStatus("loginError","");
    setStatus("forgotPasswordStatus","");
    login.scrollIntoView({behavior:"smooth",block:"center"});
   })
   .catch(function(err){setStatus("passwordResetStatus",err.message||"El código no es válido o venció. Solicitá uno nuevo.")})
   .then(function(){$("passwordResetSubmit").disabled=false});
 });
})();