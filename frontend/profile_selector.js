/* Standalone profile browser. Selection never changes a vehicle adapter. */
(function(){
  "use strict";
  const select=document.getElementById("vehicleProfileSelect"),state=document.getElementById("vehicleProfileState");
  if(!select||!state||!Array.isArray(window.CRIMSON_PROFILES))return;
  for(const profile of window.CRIMSON_PROFILES){
    const option=document.createElement("option");
    option.value=profile.id;option.textContent=profile.model+" "+profile.years+(profile.enabled?"":" · EXPERIMENTAL");
    select.append(option);
  }
  const known=new Set(window.CRIMSON_PROFILES.map(p=>p.id));
  try{const saved=localStorage.getItem("fk8-profile-preview-v1");if(known.has(saved))select.value=saved;}catch(_){}
  function render(){
    const profile=window.CRIMSON_PROFILES.find(p=>p.id===select.value);
    state.textContent=profile.enabled?"DEVELOPMENT PROFILE · "+profile.engine+" · adapter definitions unchanged":
      "EXPERIMENTAL · no verified signal definitions or wiring · adapter definitions unchanged";
    state.dataset.status=profile.enabled?"development":"experimental";
    try{localStorage.setItem("fk8-profile-preview-v1",select.value);}catch(_){}
  }
  select.addEventListener("change",render);render();
})();
