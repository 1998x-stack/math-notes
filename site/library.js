"use strict";
document.addEventListener("DOMContentLoaded",()=>{
  const form=document.getElementById("filters");if(!form)return;
  const items=Array.from(document.querySelectorAll("[data-topic]"));
  const q=document.getElementById("q"),stage=document.getElementById("stage"),grade=document.getElementById("grade"),domain=document.getElementById("domain"),status=document.getElementById("status"),count=document.getElementById("match-count");
  const params=new URLSearchParams(location.search);
  for(const el of [q,stage,grade,domain,status]){const v=params.get(el.id);if(v!==null)el.value=v;}
  function filter(){
    const words=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let shown=0;
    for(const el of items){const ok=words.every(w=>el.dataset.search.includes(w))&&(!stage.value||el.dataset.stage===stage.value)&&(!grade.value||el.dataset.grade===grade.value)&&(!domain.value||el.dataset.domain===domain.value)&&(!status.value||el.dataset.status===status.value);el.hidden=!ok;if(ok)shown++;}
    count.textContent="显示 "+shown+" / "+items.length+" 个知识点";
  }
  form.addEventListener("input",filter);form.addEventListener("change",filter);
  form.addEventListener("submit",e=>{e.preventDefault();filter();});
  form.addEventListener("reset",()=>setTimeout(filter,0));filter();
});
