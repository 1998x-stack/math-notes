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
  function updateUrl(){
    const u=new URL(location.href);
    for(const el of [q,stage,grade,domain,status]){if(el.value)u.searchParams.set(el.id,el.value);else u.searchParams.delete(el.id);}
    history.replaceState(null,"",u);
  }
  const onFilter=()=>{filter();updateUrl();};
  form.addEventListener("input",onFilter);form.addEventListener("change",onFilter);
  form.addEventListener("submit",e=>{e.preventDefault();onFilter();});
  form.addEventListener("reset",()=>setTimeout(onFilter,0));
  window.addEventListener("popstate",()=>{const p=new URLSearchParams(location.search);for(const el of [q,stage,grade,domain,status])el.value=p.get(el.id)||"";filter();});
  filter();
});

document.addEventListener("DOMContentLoaded",()=>{
  const picker=document.querySelector("[data-variant-picker]");if(!picker)return;
  const result=document.querySelector("[data-variant-results]");
  const decks=[...result.querySelectorAll("[data-note-deck]")], empty=result.querySelector("[data-variant-empty]");
  const labels={"zh-CN":"中文","en":"英文",xiaohongshu:"小红书",douyin:"抖音",wechat:"微信"};
  const params=new URLSearchParams(location.search);
  for(const [key,name,allowed] of [["language","note-language",["zh-CN","en"]],["platform","note-platform",["xiaohongshu","douyin","wechat"]]]){
    const value=params.get(key);if(allowed.includes(value))picker.querySelector('input[name="'+name+'"][value="'+value+'"]').checked=true;
  }
  function select(updateUrl){
    const l=picker.querySelector('input[name="note-language"]:checked').value,p=picker.querySelector('input[name="note-platform"]:checked').value;
    let found=0;for(const deck of decks){const ok=deck.dataset.language===l&&deck.dataset.platform===p;deck.hidden=!ok;if(ok)found++;}
    empty.hidden=found>0;
    for(const slot of picker.querySelectorAll("[data-slot-language]"))slot.classList.toggle("selected",slot.dataset.slotLanguage===l&&slot.dataset.slotPlatform===p);
    picker.querySelector("[data-variant-status]").textContent=labels[l]+" · "+labels[p]+"："+(found?"已发布，可浏览和下载（审核状态见下方）":"尚未发布");
    if(updateUrl){const u=new URL(location.href);u.searchParams.set("language",l);u.searchParams.set("platform",p);history.replaceState(null,"",u);}
  }
  picker.addEventListener("change",()=>select(true));select(false);
});
