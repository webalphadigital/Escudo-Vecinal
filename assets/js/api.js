(function(){ "use strict";
 function request(path,options){options=options||{};var controller=new AbortController();var timer=setTimeout(function(){controller.abort()},12000);
 var headers=new Headers(options.headers||{});var body=options.body;
 if(body&&typeof body!=="string"){body=JSON.stringify(body);headers.set("Content-Type","application/json")}
 if(body&&!headers.has("Content-Type"))headers.set("Content-Type","application/json");
 var token=window.EVAuth&&window.EVAuth.getToken();if(token)headers.set("Authorization","Bearer "+token);
 return fetch(window.EV_CONFIG.API_BASE+path,Object.assign({},options,{headers:headers,body:body,signal:controller.signal}))
 .then(function(response){clearTimeout(timer);return response.text().then(function(raw){var data={};try{data=raw?JSON.parse(raw):{}}catch(e){}
 if(!response.ok){var error=new Error(data.message||data.error||data.detail||("El servidor respondió con error "+response.status));error.status=response.status;throw error}
 return data})},function(error){clearTimeout(timer);throw new Error(error&&error.name==="AbortError"?"El servidor tardó demasiado en responder":"No hay conexión con el servidor")});
 }
 window.EVApi=Object.freeze({request:request});
})();