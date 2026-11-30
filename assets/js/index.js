(function(){ "use strict";var q=new URLSearchParams(location.search);
 if(q.has("verified")||q.has("reset")||(q.get("c")||"").trim()){location.replace("vecinos.html"+location.search+location.hash)}
})();