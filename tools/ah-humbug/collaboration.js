const el=(tag,text,cls)=>{const x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(cls)x.className=cls;return x;};
const project=await fetch('/api/project').then(r=>r.json());
let dirty=0;
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue='';}});
function editor(id,label){
 const box=el('div',undefined,'collab');const saved=project.saved[id];
 const fieldId=`prompt-${id}`,metaId=`details-${id}`;
 const labelEl=el('label',label);labelEl.htmlFor=fieldId;box.append(labelEl);
 const input=el('textarea');input.id=fieldId;input.value=saved.prompt;input.placeholder='Paste the exact prompt you actually submitted, including your changes.';box.append(input);
 const metaLabel=el('label','Model / settings / generation date / reference images used (optional)');metaLabel.htmlFor=metaId;box.append(metaLabel);
 const details=el('textarea',undefined,'details');details.id=metaId;details.value=saved.details;details.placeholder='Record what you know; leave hidden settings unknown.';box.append(details);
 let changed=false;
 const message=el('span',saved.updatedAt?`Saved ${new Date(saved.updatedAt).toLocaleString()}`:'Not supplied yet','message');
 for(const control of [input,details])control.addEventListener('input',()=>{if(!changed){dirty++;changed=true;}message.textContent='Unsaved changes';});
 const button=el('button','Save prompt');button.type='button';button.addEventListener('click',async()=>{
  button.disabled=true;input.disabled=true;details.disabled=true;message.textContent='Saving…';
  try{const response=await fetch(`/api/notes/${id}`,{method:'PUT',headers:{'Content-Type':'application/json','X-Collab-Token':window.COLLAB_TOKEN},body:JSON.stringify({prompt:input.value,details:details.value,revision:saved.revision})});const result=await response.json();if(!response.ok)throw Error(result.error);Object.assign(saved,result);if(changed){dirty--;changed=false;}message.textContent=`Saved to project · ${new Date(result.updatedAt).toLocaleTimeString()}`;}catch(e){message.textContent=e.message;}finally{button.disabled=false;input.disabled=false;details.disabled=false;}
 });box.append(button,message);return box;
}
function photo(id,small=false){const a=el('a');a.href=`/media/${project.anchors[id].path}`;a.target='_blank';a.rel='noopener';const img=el('img');img.src=a.href;img.alt=`${id} — ${project.anchors[id].title}`;img.loading='lazy';a.append(img);return a;}
function promptBlock(title,text){const box=el('div');box.append(el('h4',title),el('pre',text));const copy=el('button','Copy full prompt');copy.type='button';copy.onclick=async()=>{try{await navigator.clipboard.writeText(text);copy.textContent='Copied';setTimeout(()=>copy.textContent='Copy full prompt',1600);}catch{copy.textContent='Select and copy the text above';}};box.append(copy);return box;}
function clipNode(clip){const wrap=el('div');const player=el('video');player.controls=true;player.preload='metadata';player.src=clip.url;wrap.append(player,el('p','Uploaded take — awaiting review.'));const a=el('a','Download original');a.href=clip.url;a.download=clip.name;wrap.append(a);return wrap;}
const intro=el('section',undefined,'collab');intro.id='flow-workbench';intro.append(el('h2','Flow prompts & assets'),el('p',project.intro),el('p','Save prompt writes to this project on this computer. Earlier saved versions are retained. Clip uploads preserve separate takes and appear under their shot; they do not imply review or approval.'));
const jump=el('a','Jump to image prompts A01–A07');jump.href='#reference-prompts';intro.append(jump);
const first=document.querySelector('.scene');first.before(intro);
for(const [id,shot] of Object.entries(project.shots)){
 const section=document.getElementById(`scene-${id}`);if(!section)continue;
 const box=el('div',undefined,'collab');box.append(el('h3',`${id.toUpperCase()} · Flow motion`),el('p',shot.setup));
 const refs=el('div',undefined,'refs');for(const aid of shot.references){const r=el('div');r.append(photo(aid),el('p',`${aid} · ${project.anchors[aid].title}`));refs.append(r);}box.append(refs);
 if(shot.anchorPrompt)box.append(promptBlock('Image anchor prompt — prepare before motion',shot.anchorPrompt));
 if(shot.prompt){box.append(promptBlock(shot.optional?'Optional fallback motion prompt':'Full motion prompt',shot.prompt));const fold=el('details');fold.append(el('summary','Record the motion prompt actually used'),editor(id,'Actual submitted motion prompt'));box.append(fold);
 const list=el('div');for(const c of project.clips[id]||[])list.append(clipNode(c));
 box.append(el('h4',shot.reuseShot?`Individual clips · reuses ${shot.reuseShot.toUpperCase()} when no separate take exists`:'Individual clips'));if(!list.children.length)list.append(el('p','No clip supplied yet.'));
 const label=el('label',`Add a clip for ${id.toUpperCase()} (MP4, MOV or WebM)`);label.htmlFor=`upload-${id}`;const file=el('input');file.id=`upload-${id}`;file.type='file';file.accept='.mp4,.mov,.webm';const msg=el('span','', 'message');
 file.onchange=async()=>{const chosen=file.files[0];if(!chosen)return;file.disabled=true;msg.textContent='Uploading…';try{const response=await fetch(`/api/clips/${id}`,{method:'PUT',headers:{'X-Collab-Token':window.COLLAB_TOKEN,'X-Filename':encodeURIComponent(chosen.name)},body:chosen});const result=await response.json();if(!response.ok)throw Error(result.error);if(!list.querySelector('video'))list.replaceChildren();list.append(clipNode(result));msg.textContent='Saved to project. Take awaits review.';}catch(e){msg.textContent=e.message;}finally{file.disabled=false;file.value='';}};
 box.append(label,file,msg,list);
 }else box.append(el('p','Created locally during editing; no generation prompt required.'));
 section.querySelectorAll('.static-motion').forEach(x=>x.remove());
 section.append(box);
}
const library=el('section',undefined,'collab');library.id='reference-prompts';library.append(el('h2','Reference images · actual prompts'),el('p','These fields start blank because the exact submitted prompts have not been reconciled. The proposed prompts are not recorded as creation evidence.'));
for(const [id,asset] of Object.entries(project.anchors)){const card=el('article',undefined,'refcard');card.id=`anchor-${id}`;card.append(el('h3',`${id} · ${asset.title}`),photo(id),editor(id,'Actual submitted image prompt'));library.append(card);}
intro.after(library);
