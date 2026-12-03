/**
 * BILLI R-20 reference-ready face animation state machine.
 * Provider-free and renderer-agnostic: it exposes validated state only.
 */
(function(global){
  const MODES = Object.freeze(["calm","rugged"]);
  const EXPRESSIONS = Object.freeze(["IDLE","LISTENING","THINKING","SPEAKING","HAPPY","ERROR","SLEEPING","ANGRY"]);
  const DEFAULTS = Object.freeze({mode:"calm", expression:"IDLE", blink:false, intensity:0.5});
  const DEFAULT_ANIMATION = Object.freeze({fps:12, reducedMotion:false, loop:true, durationMs:1000});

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
  function createAnimationConfig(input){
    const src=input||{};
    const fps=Number.isFinite(src.fps) ? clamp(Math.round(src.fps),1,60) : DEFAULT_ANIMATION.fps;
    const durationMs=Number.isFinite(src.durationMs) ? clamp(Math.round(src.durationMs),50,60000) : DEFAULT_ANIMATION.durationMs;
    return {
      fps,
      reducedMotion:Boolean(src.reducedMotion),
      loop:src.loop===undefined ? DEFAULT_ANIMATION.loop : Boolean(src.loop),
      durationMs
    };
  }
  function nextFrame(frame, config){
    const cfg=createAnimationConfig(config);
    if(cfg.reducedMotion) return 0;
    const total=Math.max(1, Math.round(cfg.durationMs/(1000/cfg.fps)));
    const current=Number.isFinite(frame) ? Math.floor(frame) : 0;
    const next=current+1;
    return cfg.loop ? next%total : Math.min(next,total-1);
  }
  const DEFAULT_ASSET_CONFIG = Object.freeze({
    renderer:"css-preview",
    referenceAsset:null,
    calm:{accent:"cyan", eyeShape:"soft", mouthStyle:"rounded"},
    rugged:{accent:"red", eyeShape:"angular", mouthStyle:"sharp"}
  });
  function createAssetConfig(input){
    const src=input||{};
    const modeConfig=(mode)=>Object.assign({}, DEFAULT_ASSET_CONFIG[mode], src[mode]||{});
    return {
      renderer: typeof src.renderer==="string" && src.renderer.trim() ? src.renderer.trim() : DEFAULT_ASSET_CONFIG.renderer,
      referenceAsset: typeof src.referenceAsset==="string" && src.referenceAsset.trim() ? src.referenceAsset.trim() : null,
      calm: modeConfig("calm"),
      rugged: modeConfig("rugged")
    };
  }
  function createRendererAdapter(renderer, assetConfig){
    const cfg=createAssetConfig(assetConfig);
    const impl=renderer && typeof renderer.apply==="function" ? renderer : null;
    return Object.freeze({
      renderer: cfg.renderer,
      hasReferenceAsset: Boolean(cfg.referenceAsset),
      apply(state, frame){
        const safe=createState(state);
        if(!impl) return {state:safe, frame:Number.isFinite(frame)?Math.max(0,Math.floor(frame)):0, applied:false};
        impl.apply(safe, frame, cfg);
        return {state:safe, frame:Number.isFinite(frame)?Math.max(0,Math.floor(frame)):0, applied:true};
      }
    });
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
  global.BilliFaceEngine = Object.freeze({MODES, EXPRESSIONS, createState, transition, createAnimationConfig, nextFrame, createAssetConfig, createRendererAdapter, toCssTokens});
})(window);
