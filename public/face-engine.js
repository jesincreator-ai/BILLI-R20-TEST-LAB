/**
 * BILLI R-20 reference-ready face animation state machine.
 * Provider-free and renderer-agnostic: it exposes validated state only.
 */
(function(global){
  const MODES = Object.freeze(["calm","rugged"]);
  const EXPRESSIONS = Object.freeze(["IDLE","LISTENING","THINKING","SPEAKING","HAPPY","ERROR","SLEEPING","ANGRY"]);
  const DEFAULTS = Object.freeze({mode:"calm", expression:"IDLE", blink:false, intensity:0.5});

  function clamp(value,min,max){ return Math.min(max, Math.max(min, value)); }
  function createState(input){
    const src=input||{};
    return {
      mode: MODES.includes(src.mode) ? src.mode : DEFAULTS.mode,
      expression: EXPRESSIONS.includes(src.expression) ? src.expression : DEFAULTS.expression,
      blink: Boolean(src.blink),
      intensity: Number.isFinite(src.intensity) ? clamp(src.intensity,0,1) : DEFAULTS.intensity
    };
  }
  function transition(state, patch){
    return createState(Object.assign({}, state, patch||{}));
  }
  function toCssTokens(state){
    const s=createState(state);
    return {
      "data-face-mode": s.mode,
      "data-face-expression": s.expression,
      "data-face-blink": String(s.blink),
      "--face-intensity": String(s.intensity)
    };
  }
  global.BilliFaceEngine = Object.freeze({MODES, EXPRESSIONS, createState, transition, toCssTokens});
})(window);
