/* Browser smoke checks for the face engine contract. */
(function(){
  if (typeof BilliFaceEngine === "undefined") throw new Error("face-engine.js must load first");
  const state=BilliFaceEngine.createState({mode:"rugged",expression:"ANGRY",intensity:2});
  if(state.mode!=="rugged" || state.expression!=="ANGRY" || state.intensity!==1) throw new Error("state validation failed");
  const cfg=BilliFaceEngine.createAnimationConfig({fps:24,reducedMotion:false,durationMs:1000});
  if(cfg.fps!==24 || BilliFaceEngine.nextFrame(0,cfg)!==1) throw new Error("timing progression failed");
  if(BilliFaceEngine.nextFrame(5,{reducedMotion:true})!==0) throw new Error("reduced motion failed");
  const asset=BilliFaceEngine.createAssetConfig({renderer:"future-3d",referenceAsset:"assets/reference-placeholder.json"});
  if(asset.renderer!=="future-3d" || !asset.referenceAsset) throw new Error("asset config failed");
  const adapter=BilliFaceEngine.createRendererAdapter(null,asset);
  const applied=adapter.apply(state,2);
  if(applied.applied!==false || applied.frame!==2) throw new Error("renderer boundary failed");
})();
