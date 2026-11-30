(function(){ "use strict";
  var params=new URLSearchParams(window.location.search);
  var isAuthReturn=params.has("verified")||params.has("reset")||!!(params.get("c")||"").trim();
  if(!isAuthReturn)return;
  // Preserve query and hash, including provider tokens, when routing to the citizen portal.
  window.location.replace("vecinos.html"+window.location.search+window.location.hash);
})();