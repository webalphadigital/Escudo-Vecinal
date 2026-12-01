(function(){ "use strict"; var KEY="ev_token";
 function getToken(){try{return sessionStorage.getItem(KEY)||""}catch(e){return ""}}
 function setToken(value){try{if(value)sessionStorage.setItem(KEY,value);else sessionStorage.removeItem(KEY)}catch(e){}}
 function clearToken(){setToken("")}
 window.EVAuth=Object.freeze({key:KEY,getToken:getToken,setToken:setToken,clearToken:clearToken});
})();