(function(){ "use strict"; var KEY="ev_token";
 function getToken(){try{return localStorage.getItem(KEY)||""}catch(e){return ""}}
 function setToken(value){try{if(value)localStorage.setItem(KEY,value);else localStorage.removeItem(KEY)}catch(e){}}
 function clearToken(){setToken("")}
 window.EVAuth=Object.freeze({key:KEY,getToken:getToken,setToken:setToken,clearToken:clearToken});
})();