/* Node-free smoke checks for the browser face engine contract. */
(function(){
  if (typeof BilliFaceEngine !== "undefined") throw new Error("Run this file in a browser after face-engine.js");
})();
