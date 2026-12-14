import {causes} from './exam-diagnostics.js?v=study-20261212';
import {supabase} from './supabase-client.js?v=study-20261212';
import {methods,exercise,checkAnswer} from './curriculum.js?v=study-20261214c';
import {practice,mountPractice,escapeHTML as esc} from './transfer-practice.js?v=study-20261212';
export async function allRows(makeQuery){const all=[];for(let start=0;;start+=500){const {data,error}=await makeQuery().range(start,start+499);if(error)throw error;all.push(...data);if(data.length<500)return all;}}
export async function queueRepair({userId,sourceType,sourceRef,sourceLabel,skillId,done=0}){
 if(!methods[skillId])return;
 const {error}=await supabase.from('learning_repairs').upsert({user_id:userId,source_type:sourceType,source_ref:sourceRef,source_label:sourceLabel,skill_id:skillId,due_after_session:done},{onConflict:'user_id,source_type,source_ref,skill_id',ignoreDuplicates:true});if(error)throw error;
}
export async function queueLessonRepairs(userId,slot,draft,done){
 for(const [key,e] of Object.entries(draft.evidence||{}))if(e?.correct===false&&methods[e.skill_id])await queueRepair({userId,sourceType:'lesson',sourceRef:`${slot}:${key}`,sourceLabel:`Session ${slot} · ${e.role||e.kind||'check'}`,skillId:e.skill_id,done});
}
const hash=s=>[...s].reduce((a,c)=>(Math.imul(a,31)+c.charCodeAt(0))>>>0,7);
const threeDays=3*86400000;
export function repairTiming(done,now=Date.now()){
 return {due:Math.min(372,done+3),after:done+3>372?now+threeDays:null};
}
export function repairWait(row,done,now=Date.now()){
 if(row.stage!==3)return '';
 // Previously saved checks can refer to sessions beyond the end of the course.
 const after=row.evidence?.recall_after_ms || (row.due_after_session>372?Date.parse(row.updated_at)+threeDays:0);
 if(after)return now>=after?'':'return on '+new Date(after).toLocaleString('en-AU',{day:'numeric',month:'short',hour:'numeric',minute:'2-digit',timeZone:'Australia/Perth'})+' Perth time';
 if(row.due_after_session>372||done>=row.due_after_session)return '';
 const n=row.due_after_session-done;
 return 'return after '+n+' more completed '+(n===1?'session':'sessions');
}
export async function renderRepairs(el,{user,done,records=[]}){
 // Backfill errors recorded before this feature existed; duplicates never reset progress.
 const fetchRows=()=>allRows(()=>supabase.from('learning_repairs').select('*').eq('user_id',user.id).order('created_at').order('id'));
 let rows=await fetchRows();
 const known=new Set(rows.filter(r=>r.source_type==='lesson').map(r=>r.source_ref+'|'+r.skill_id));
 const added=[];
 for(const r of records){
  for(const [key,e] of Object.entries(r.evidence||{})){
   if(e?.correct!==false||!methods[e.skill_id])continue;
   const ref=r.session_number+':'+key,identity=ref+'|'+e.skill_id;
   if(known.has(identity))continue;
   known.add(identity);
   added.push({user_id:user.id,source_type:'lesson',source_ref:ref,source_label:'Session '+r.session_number+' · '+(e.role||e.kind||'check'),skill_id:e.skill_id,due_after_session:done});
  }
 }
 for(let i=0;i<added.length;i+=100){
  const {error}=await supabase.from('learning_repairs').upsert(added.slice(i,i+100),{onConflict:'user_id,source_type,source_ref,skill_id',ignoreDuplicates:true});
  if(error)throw error;
 }
 if(added.length)rows=await fetchRows();
 const active=rows.filter(r=>r.stage<4),ready=active.filter(r=>!repairWait(r,done));
 el.innerHTML=`<section class="panel hero-panel"><div class="eyebrow">TURN A MISTAKE INTO A TOOL</div><h1>Repair and remember</h1><p>Find where you got stuck. Try a worked example, solve a new problem on your own and check it again three sessions later. If fewer than three sessions remain when you earn the check, return in three days.</p><p>${ready.length} ready now · ${active.length-ready.length} waiting for a delayed check · ${rows.length-active.length} repair cycles completed.</p><p class="muted">A repaired technique is progress, not a promise of an exam score. These checks use familiar methods with changed values; unfamiliar full papers provide separate evidence.</p><div id="repairList"></div></section>`;
 const list=el.querySelector('#repairList');if(!rows.length){list.innerHTML='<p>No saved repairs yet. Mistakes from lessons and new exam submissions will appear here.</p>';return}
 // Surface due independent work before new corrections. Waiting items still open by deep link.
 const pending=active.filter(r=>repairWait(r,done));
 for(const row of [...ready.sort((a,b)=>b.stage-a.stage),...pending,...rows.filter(r=>r.stage===4)]){
  const card=document.createElement('details');card.className='review-detail';card.innerHTML=`<summary>${esc(row.source_label)} · ${row.stage===4?'repair cycle completed':repairWait(row,done)||'ready'}</summary><div class="repair-content"></div>`;list.append(card);
  let loaded=false;card.ontoggle=()=>{if(card.open&&!loaded){loaded=true;renderRepair(card.querySelector('.repair-content'),row,{user,done,reload:()=>renderRepairs(el,{user,done})})}};
  if(new URLSearchParams(location.search).get('repair')===row.source_ref){card.open=true;card.ontoggle();card.scrollIntoView({block:'start'});}
 }
}
function recallQuestion(id, seed) {
 const q = exercise(id, seed);
 return {...q, source:'recall', steps:[q.reason], hint:methods[id].idea, contrast:methods[id].trap, figure:''};
}

function chooseRepairQuestion(row, history, pending) {
 const id = row.skill_id;
 if (pending && Number.isInteger(pending.seed) && pending.stage === row.stage) {
  return pending.source === 'recall' ? recallQuestion(id,pending.seed) : practice(id,pending.seed);
 }
 const first = hash(row.id)%52 + history.length + row.stage*7;
 if (row.stage === 1 || !history.length) return practice(id,first);
 const previous = new Map();
 const solved = new Set();
 for (const [index, attempt] of history.entries()) {
  const prompt = attempt.prompt || attempt.question_id;
  previous.set(prompt,index);
  if (attempt.correct && !attempt.used_help) solved.add(prompt);
 }
 // Both existing generators cycle. Search their distinct questions, including the other
 // generator when a change of numbers would still give the same memorised answer.
 const last = history.at(-1);
 let firstUnseen, oldestUnsolved, oldest;
 const candidates = [
  ...Array.from({length:52}, (_,i) => practice(id,first+i)),
  ...Array.from({length:7}, (_,i) => recallQuestion(id,first+i))
 ];
 for (const q of candidates) {
  if (!previous.has(q.prompt)) {
   firstUnseen ??= q;
   if (!last.correct || !checkAnswer(q.value,String(last.response))) return q;
  } else {
   if (!oldest || previous.get(q.prompt) < previous.get(oldest.prompt)) oldest=q;
   if (q.prompt !== (last.prompt||last.question_id) && !solved.has(q.prompt) && (!oldestUnsolved || previous.get(q.prompt) < previous.get(oldestUnsolved.prompt))) oldestUnsolved=q;
  }
 }
 return firstUnseen || oldestUnsolved || oldest;
}

function renderRepair(el,row,{user,done,reload}){
 const m=methods[row.skill_id];if(!m){el.textContent='This item needs a technique mapping before practice can be shown.';return}
 const evidence=row.evidence||{};
 const update=async patch=>{
  const lastTime=Date.parse(row.updated_at)||0;
  const updated_at=new Date(Math.max(Date.now(),lastTime+1)).toISOString();
  const {data,error}=await supabase.from('learning_repairs').update({...patch,updated_at}).eq('id',row.id).eq('user_id',user.id).eq('updated_at',row.updated_at).select('updated_at');
  if(error)throw error;
  if(!data?.length)throw Error('This repair changed on another device. Reopen it to load the latest step.');
  Object.assign(row,patch,{updated_at:data[0].updated_at});
 };
 const save=async patch=>{await update(patch);await reload()};
 const correction=causes[row.classification]?.[1];
 const notes=`<p><b>The idea:</b> ${esc(m.idea)}</p><p><b>Common trap:</b> ${esc(m.trap)}</p>`+
  (correction?`<p><b>Your next step:</b> ${esc(correction)}</p>`:'')+
  (evidence.correction&&evidence.correction!==correction?`<p><b>Saved correction:</b> ${esc(evidence.correction)}</p>`:'');
 el.innerHTML=row.stage===0||row.stage===1||row.stage===4?notes:'';
 if(row.stage===0){
  el.insertAdjacentHTML('beforeend',`<form class="repair-form"><label class="answer-label">Where did you get stuck?<select name="cause" required><option value="">Choose the main difficulty</option>${Object.entries(causes).map(([x,[label]])=>`<option value="${x}" ${row.classification===x?'selected':''}>${esc(label)}</option>`).join('')}</select></label><button class="primary">Start practice</button><p role="status"></p></form>`);
  el.querySelector('form').onsubmit=async event=>{
   event.preventDefault();
   const form=event.currentTarget,button=form.querySelector('button');
   const classification=form.elements.cause.value;
   if(!causes[classification])return;
   button.disabled=true;
   try{await save({classification,stage:1,evidence:{...evidence,correction:causes[classification][1],correction_source:'suggested_by_app'}})}
   catch(error){form.querySelector('[role=status]').textContent=error.message;button.disabled=false}
  };
  return;
 }
 if(row.stage===4){el.insertAdjacentHTML('beforeend','<p class="success-note">Supported correction, an independent changed example and a delayed check are recorded. Keep testing the idea in unfamiliar problems.</p>');return}
 const wait=repairWait(row,done);
 if(wait){
  const message=wait.startsWith('return on')?'Give the idea time to settle. Please '+wait+'.':
   'Continue learning. This check unlocks '+wait.slice(7)+'; calendar days do not matter.';
  el.insertAdjacentHTML('beforeend',`<p>${esc(message)}</p>`);return
 }
 const history=evidence.history||[];
 const pending=evidence.pending_recall?.stage===row.stage?evidence.pending_recall:null;
 const q=chooseRepairQuestion(row,history,pending);
 const panel=document.createElement('div');el.append(panel);
 const draft={evidence:{'help:repair':pending?.helped===true,repair:pending?.result},working:{}};
 const savePending=()=>update({evidence:{...evidence,pending_recall:{
  stage:row.stage,source:q.source||'practice',seed:q.seed,helped:draft.evidence['help:repair']===true,
  result:draft.evidence.repair||null
 }}});
 const finish=e=>{
  if(row.stage!==1)panel.insertAdjacentHTML('beforeend',notes);
  const success=e.correct&&!e.used_help;
  const next=row.stage===1?2:success?(row.stage===2?3:4):2;
  const message=document.createElement('p');
  message.textContent=next===3?(done>369?'Come back in three days and try a fresh example from memory.':'Return for a delayed check after three more completed sessions.'):next===4?'Delayed check passed.':row.stage===1?'Now try a changed example without help.':'Read the correction, then try another example without help.';
  panel.append(message);
  const button=document.createElement('button');button.className='primary';button.textContent='Save repair step';panel.append(button);
  button.onclick=async()=>{
   button.disabled=true;
   const {pending_recall,...completedEvidence}=row.evidence;
   const timing=repairTiming(done);
   try{await save({stage:next,due_after_session:next===3?timing.due:done,evidence:{...completedEvidence,recall_after_ms:next===3?timing.after:null,history:[...history,{...e,session:done,prompt:q.prompt}]}})}
   catch(err){message.textContent=err.message;button.disabled=false}
  };
 };
 const seen=history.some(e=>(e.prompt||e.question_id)===q.prompt);
 const label=row.stage===1?'FINISH THE WORKED EXAMPLE':row.stage===3?'DELAYED CHECK · WITHOUT NOTES':seen?'RECALL AN EARLIER EXAMPLE · WITHOUT NOTES':'CHANGED EXAMPLE · WITHOUT NOTES';
 mountPractice(panel,{id:row.skill_id,seed:q.seed,question:q,key:'repair',draft,save:savePending,supported:row.stage===1,label,onDone:finish});
 if(pending?.result)finish(pending.result);
}
export const rubricAnchors={result:['No justified result yet','Some useful cases; major gaps remain','Main result correct; one part incomplete','All requested results correct and checked'],method:['No usable strategy recorded','Relevant idea but incomplete execution','Coherent method with a small gap','Efficient, reproducible method throughout'],proof:['Examples only, or no justification','Some reasons; missing cases or a claim assumed','Nearly complete; one justification needs repair','Every case covered; bound and construction or general claim justified'],clarity:['Reasoning difficult to follow','Labels, order and explanations let another reader follow']};
export function rubricHTML(){return `<details class="rubric-guide"><summary>What each rubric score means</summary>${Object.entries(rubricAnchors).map(([key,anchors])=>`<h4>${esc(key)}</h4><ol start="0">${anchors.map(a=>`<li>${esc(a)}</li>`).join('')}</ol>`).join('')}</details>`;}
export async function mountInvestigationReview(el,{user,record,item}){
 const reviews=await allRows(()=>supabase.from('investigation_reviews').select('*').eq('user_id',user.id).eq('session_number',record.session_number).order('reviewed_at'));
 el.innerHTML=`<h3>Model reasoning and adult review</h3><details><summary>Open worked investigation solution</summary><p class="math-copy">${esc(item?.solution||'Model not available for this archived version.')}</p><h4>Transfer solution</h4><p class="math-copy">${esc(item?.transfer_solution||'')}</p></details>${rubricHTML()}<p class="muted">The learner's original work and self-score remain locked. A parent or tutor can add a separate review here. The entered reviewer name is self-declared; it is not a separately verified account.</p>${reviews.map(r=>`<article class="check-status"><b>${esc(r.reviewer_name)} · ${esc(r.reviewer_role)}</b><p>${Object.entries(r.rubric).map(([k,v])=>`${esc(k)} ${v}`).join(' · ')}</p><p>${esc(r.notes)}</p><small>${new Date(r.reviewed_at).toLocaleDateString()}</small></article>`).join('')}<form class="adult-review"><label class="answer-label">Reviewer name<input name="reviewer" required maxlength="80"></label><label class="answer-label">Role<select name="role"><option value="parent">Parent</option><option value="tutor">Tutor</option></select></label>${Object.entries(rubricAnchors).map(([key,anchors])=>`<label class="answer-label">${esc(key)}<select name="${key}" required><option value="">Choose from the evidence</option>${anchors.map((a,i)=>`<option value="${i}">${i} — ${esc(a)}</option>`).join('')}</select></label>`).join('')}<label class="answer-label">Feedback and one next step<textarea name="notes" class="answer-box" required minlength="15"></textarea></label><button class="primary">Save adult review</button><p role="status"></p></form>`;
 el.querySelector('form').onsubmit=async e=>{e.preventDefault();const f=e.currentTarget,b=f.querySelector('button');b.disabled=true;const rubric=Object.fromEntries(Object.keys(rubricAnchors).map(k=>[k,Number(f.elements[k].value)]));try{const {error}=await supabase.from('investigation_reviews').insert({user_id:user.id,session_number:record.session_number,reviewer_name:f.elements.reviewer.value,reviewer_role:f.elements.role.value,rubric,notes:f.elements.notes.value});if(error)throw error;await mountInvestigationReview(el,{user,record,item})}catch(err){f.querySelector('[role=status]').textContent=err.message;b.disabled=false}};
}
