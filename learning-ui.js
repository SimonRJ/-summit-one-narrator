import {transferEvidenceHTML} from './original-learning.js?v=geometry-r2-20261114';
import {workedSteps} from './session-intros.js?v=study-20261212';
import {methods,exercise,checkAnswer,recallState,dueSkills,recallSeed} from './curriculum.js?v=study-20261214c';
const esc=s=>String(s??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
export function lessonCard(id,plan){
 const m=methods[id];if(!m||!plan)return '';
 const q=plan.bridge;
 const notation=(q.reason.includes('!')?' The symbol ! means multiply the positive whole numbers down to 1: 3! = 3 × 2 × 1.':'')+(q.reason.includes('^')||q.prompt.includes('^')?' A power counts repeated factors: 2^3 means 2 × 2 × 2.':'')+(q.reason.includes('f(')?' Here f(k) means the number of routes to step k. It is a label for a count.':'')+(q.reason.includes('n²')?' The letter n names a side length; n² means n multiplied by itself.':'');
 return `${workedSteps(plan)}${plan.secondary?workedSteps(plan.secondary,"Second tool · recall before combining"):""}<article class="method-card"><div class="eyebrow">NAME THE IDEA · ${esc(id)}</div><h3>What made that work?</h3><p>${esc(m.idea)}</p><div class="worked-example"><div class="eyebrow">BUILD ON IT · A SECOND WORKED EXAMPLE</div><h3>${esc(q.prompt)}</h3><p><b>First move:</b> ${esc(plan.goal)}</p>${notation?`<p class="notation-note">${esc(notation)}</p>`:''}<p class="math-copy">${esc(q.reason)}</p><p><b>Connect the examples:</b> What stayed the same in the method, even though the numbers or setting changed?</p></div><p class="trap-note"><b>Watch for:</b> ${esc(m.trap)}</p></article>`;
}
export function mountCheck(el,{id,slot,records,draft,save,kind='retrieval',label='',seedOverride=null,onDone=()=>{}}){
 const key=`${kind}:${id}`, old=draft.evidence[key], isRecall=kind==='retrieval';
 const seed=old?.seed??seedOverride??(isRecall?recallSeed(records,id,slot):1);
 const q=exercise(id,seed);
 const savedText=draft.working?.[key+':answer']||'';
 el.innerHTML=`<article class="mini-check"><div class="eyebrow">${esc(label||(isRecall?'FROM MEMORY':'YOUR TURN · SUPPORT AVAILABLE'))}</div><p class="math-copy">${esc(q.prompt)}</p><form><label class="answer-label">${typeof q.value==='number'?'Your final answer':'Your answer'}<input class="answer-box short-answer" autocomplete="off" value="${esc(old?.response??savedText)}" required></label>${isRecall?'<label class="support-choice"><input class="recall-help" type="checkbox"> I used help with this question</label>':''}<div class="problem-actions"><button class="primary">Check my answer</button><button type="button" class="ghost hint">I need a hint</button></div></form><div class="check-feedback" role="status"></div></article>`;
 const form=el.querySelector('form'),input=form.querySelector('.answer-box'),help=form.querySelector('.recall-help');
 const hint=form.querySelector('.hint'),check=form.querySelector('.primary'),feedback=el.querySelector('.check-feedback');
 const setHelp=()=>{
  if(!help)return;
  help.checked=old?old.independent===false:draft.evidence['hint:'+key]===true || draft.working?.[key+':help']===true;
  help.disabled=Boolean(old)||draft.evidence['hint:'+key]===true;
 };
 const explain=e=>{
  input.value=e.response;
  for(const control of form.elements)control.disabled=true;
  feedback.innerHTML=`<p><b>${e.correct?'Correct.':'Not quite yet. Compare your steps with the working below.'}</b> ${e.independent?'Answered from memory.':'Recorded with support.'}</p><p class="math-copy">${esc(q.reason)}</p>`;
 };
 setHelp();
 if(old){explain(old);return;}
 input.oninput=()=>{(draft.working||={})[key+':answer']=input.value};
 if(help)help.oninput=()=>{(draft.working||={})[key+':help']=help.checked};
 if(draft.evidence['hint:'+key])feedback.textContent=methods[id].idea;
 hint.onclick=async()=>{
  draft.evidence['hint:'+key]=true;setHelp();feedback.textContent=methods[id].idea;
  try{await save()}catch(err){feedback.textContent+=' Cloud save pending. '+err.message;}
 };
 form.onsubmit=async event=>{
  event.preventDefault();
  const response=input.value.trim();
  if(!response || draft.evidence[key])return;
  const result={kind,skill_id:id,seed,question_id:q.prompt,expected:String(q.value),response,correct:checkAnswer(q.value,response),independent:isRecall&&!help.checked&&!draft.evidence['hint:'+key],recorded_at:new Date().toISOString()};
  hint.disabled=true;check.disabled=true;draft.evidence[key]=result;
  try{await save();explain(result);onDone(result);}
  catch(err){delete draft.evidence[key];hint.disabled=false;check.disabled=false;feedback.textContent='Could not save the answer. Try again. '+err.message;}
 };
}
export function mountRetrieval(el,options){
 const {records,slot,currentId,draft,optional=false}=options;
 const ids=draft.summary.retrieval_ids||(draft.summary.retrieval_ids=dueSkills(records,slot,currentId));
 if(!ids.length){
  el.innerHTML=optional?'':'<p class="muted">No older checks are due. Sketch what you already know about today’s idea, then continue.</p>';
  return;
 }
 const cards=ids.map((_,i)=>`<div id="recall-${i}"></div>`).join('');
 if(optional){
  const label=ids.length===1?'one earlier problem':'two earlier problems';
  el.innerHTML=`<details class="rwl-extension"><summary>From memory · try ${label}</summary><p>Start without your notes. If you get stuck, open a hint.</p>${cards}</details>`;
 }else el.innerHTML='<h3>Bring back an older idea</h3>'+cards;
 ids.forEach((id,i)=>mountCheck(el.querySelector('#recall-'+i),{...options,id}));
}
export function revisionPriorities(records,skills,done){
 const slots=new Map();
 for(const r of records){
  if(!r.summary?.skill_id || (r.summary.type && r.summary.type!=='LESSON') || r.session_number>done)continue;
  const id=r.summary.skill_id;
  slots.set(id,Math.max(slots.get(id)||0,r.session_number));
 }
 return skills.filter(s=>slots.has(s.id)).map(s=>{
  const slot=slots.get(s.id), state=recallState(records,s.id);
  const due=Math.max(slot+4,state.due||0);
  const rank=state.last?.correct===false?0:state.last?.independent===false?1:state.last?2:3;
  return {...s,slot,due,rank,ready:due<=done+1,retained:state.retained};
 }).filter(x=>!x.retained).sort((a,b)=>Number(b.ready)-Number(a.ready)||a.rank-b.rank||a.due-b.due||a.id.localeCompare(b.id));
}
function revisionHTML(queue,taught){
 const advice=['Rebuild the step you missed, then try a changed problem.','Try a fresh example without opening a hint.','Check it again with different numbers and no notes.','Try the first check from memory.'];
 return queue.slice(0,6).map(x=>{
  const when=x.ready?'Ready for recall':x.due>372?'Revisit after the course':'Plan a memory check from session '+x.due;
  const link='index.html?view=technique&amp;from=roadmap&amp;slot='+x.slot+'&amp;skill='+encodeURIComponent(x.id);
  return '<p><b>'+esc(x.name)+'</b> · '+when+'<br><span class="muted">'+advice[x.rank]+'</span> <a href="'+link+'">Review session '+x.slot+'</a></p>';
 }).join('')||(taught.size?'<p>Your introduced techniques have evidence of delayed recall. Try an unfamiliar problem.</p>':'<p>Complete the opening lessons to start building a personal revision queue.</p>');
}
export function nextPractice(records,exams,reviews=[]){
 const recent=pattern=>exams.find(e=>pattern.test(e.exam_id)&&Number.isFinite(e.score)&&e.max_score>0);
 const a=recent(/^summit-amc-speed-/),b=recent(/^summit-amc-depth-/);
 const r=recent(/^(summit-rossmoyne-|rossmoyne-original-)/);
 const mawa=records.filter(x=>x.summary?.type==='MAWA'&&x.summary.rubric).at(-1);
 const review=mawa&&reviews.find(x=>x.session_number===mawa.session_number && x.rubric &&
   ['result','method','proof','clarity'].every(k=>Number.isInteger(x.rubric[k])&&x.rubric[k]>=0&&x.rubric[k]<=(k==='clarity'?1:3)));
 const marks=e=>e?' · '+Number(e.score)+'/'+Number(e.max_score)+' marks':'';
 const focus=review?.rubric||mawa?.summary.rubric;
 const proof=!focus?'Start with the smallest cases. What stays the same as the numbers grow?':
    focus.result<3?'Check your rule against the smallest and largest allowed cases.':
    focus.method<3?'Show the step that connects your examples to a general rule.':
    focus.proof<3?'Try to break your argument. Which case could you have missed, and why is it covered?':
    focus.clarity<1?'Label what each symbol represents and finish with a conclusion.':
    'Change a condition and decide which part of your proof needs to change.';
 return '<h2>What to practise next</h2><p class="muted">Use one goal at a time. Marks come from your latest submitted practice in each group.</p><ul>'+
   '<li><b>AMC Part A'+marks(a)+'</b> · '+(!a?'Use a fresh set to measure accuracy over 20 questions.':
    a.score<a.max_score?'Redo the first missed question without the clock. Check the wording and units before trying to go faster.':
    'Aim for another perfect set in 20 minutes. Reserve time for a quick estimate of each answer.')+'</li>'+
   '<li><b>AMC Part B'+marks(b)+'</b> · '+(!b?'Practise questions 21–30 in 40 minutes. Start by looking for a useful pattern.':
    b.score<b.max_score?'Choose one missed problem. Draw or list the smallest cases, then solve a changed version without the model.':
    'Choose a hard integer question and verify the result with a second method.')+'</li>'+
   '<li><b>Rossmoyne'+marks(r)+'</b> · '+(!r?'For a new puzzle, sketch the constraints before calculating.':
    r.score<r.max_score?'Pick one error and mark each condition on a diagram or table. Check the remaining possibilities against every condition.':
    'Solve an unfamiliar variant and explain why each rejected option fails.')+'</li>'+
   '<li><b>MAWA'+(review?' · parent or tutor review':focus?' · notebook self-review':'')+'</b> · '+proof+'</li></ul>'+
   '<p><a href="index.html?view=repairs">Work on a saved mistake</a></p>';
}
export function readinessHTML({records,taxonomy,progress,milestones,exams=[],reviews=[],now=Date.now()}){
 const done=progress.completed_sessions||0,skills=taxonomy.categories.flatMap(c=>c.subskills),retained=skills.filter(s=>recallState(records,s.id).retained),taught=new Set(records.map(r=>r.summary?.skill_id).filter(Boolean));
 const perthMidnight=day=>Date.parse(day+'T00:00:00+08:00');
 const firstStart=perthMidnight(milestones?.amc_2027?.start_date || '2027-08-03');
 const firstEnd=perthMidnight(milestones?.amc_2027?.end_date || '2027-08-05')+86400000;
 const second=milestones?.amc_2028;
 const officialSecond=second?.status==='official_current' && /^2028-\d{2}-\d{2}$/.test(second.start_date) && Number.isFinite(perthMidnight(second.start_date));
 const secondStart=perthMidnight(officialSecond?second.start_date:'2028-08-01');
 const secondEnd=officialSecond?perthMidnight(second.end_date || second.start_date)+86400000:perthMidnight('2028-09-01');
 const secondDate=officialSecond?new Date(secondStart).toLocaleDateString('en-AU',{day:'numeric',month:'long',year:'numeric',timeZone:'Australia/Perth'}):'August 2028';
 const first=now<firstEnd;
 const target=first?firstStart:secondStart;
 const weeks=Math.max(0,(target-now)/604800000);
 const remaining=Math.max(0,(first?152:360)-done);
 const availableSlots=Math.floor(weeks*3);
 const projectedSlot=Math.min(372,done+availableSlots);
 const pace=weeks>=1?(remaining/weeks).toFixed(1):null;
 const amc=exams.filter(e=>/^amc-up-\d{4}$/.test(e.exam_id) && e.max_score===135 && (e.attempt_number??1)===1);
 const perfect=new Set(amc.filter(e=>e.score===135).map(e=>e.exam_id));
 let practicePlan;
 if(weeks>0){
  const deadline=first?'the 2027 AMC':officialSecond?'the 2028 AMC':'the start of August 2028';
  practicePlan=`Three study sessions a week give about ${availableSlots} more before ${deadline}. If each study session completes a course session, you could reach session ${projectedSlot}. Leave time for practice papers and a second try at hard lessons.`;
 }else if(first){
  practicePlan='The 2027 AMC window is open. Use the sitting time your school gave you. Afterwards, record one question you would like to understand better for 2028.';
 }else if(now<secondEnd){
  practicePlan=officialSecond?'The 2028 AMC window is open. Check your school’s sitting time.':'August 2028 is your planning month. Check the AMT calendar and your school’s sitting time.';
 }else{
  practicePlan='Review both years of practice. Pick one technique to revisit and try it on an unfamiliar problem.';
 }
 const recent=amc.slice(0,3);
 return `<section class="panel roadmap"><div class="eyebrow">THE THREE GOALS</div><h1>Build the evidence, one session at a time</h1><p class="muted">Aim for complete understanding and 135/135. Your course progress records effort. Independent checks and unfamiliar papers show what you can solve on your own.</p>
 <div class="goal-grid"><article><span class="type-chip">2027 AND 2028</span><h2>AMC Upper Primary</h2><p><b>3–5 August 2027</b> · 30 questions · 60 minutes · 135 marks.</p><p>${officialSecond?`The 2028 competition opens on <b>${secondDate}</b>.`:'Plan for <b>August 2028</b>. AMT will confirm the competition dates.'}</p><p>Use Part A for accuracy and speed. Use Part B to practise the five harder multiple-choice problems and the five whole-number problems.</p><p>Upper Primary is for Years 5–6. If you start Year 7 in 2028, ask your school about the Junior division for that sitting. This course’s timed papers follow Upper Primary.</p><a href="https://amt.edu.au/amc" target="_blank" rel="noopener">AMT dates and entry information ↗</a></article>
 <article><span class="type-chip">2027 APPLICATION GOAL</span><h2>MAWA Problem Solving Program</h2><p>Prepare for the 2028 program by writing investigations. MAWA published application problems for its 2027 intake. Check the instructions for your own intake.</p><p>Show organised cases, a reason for every step, and why the conclusion covers every possibility. Every seventh completed session is an investigation.</p><a href="https://mawainc.org.au/mawapsp/" target="_blank" rel="noopener">MAWA application requirements ↗</a></article>
 <article><span class="type-chip">YEAR 7 ENTRY IN 2028</span><h2>Rossmoyne Honours Mathematics</h2><p>Plan entrance practice during 2027, ahead of Year 7 entry in 2028. The school assesses Year 6 applicants and publishes the dates for each intake.</p><p>Open a <a href="tests.html?section=rossmoyne">Rossmoyne practice paper</a> during your preparation. After marking, choose one unfamiliar problem and explain aloud how you found your first step.</p><a href="https://www.rossmoyne.wa.edu.au/enrolment/specialist-programs/specialist-mathematics-program/" target="_blank" rel="noopener">School requirements and sample test ↗</a></article></div>
 <h2>Three study sessions this week</h2><ol><li>Open your next course session. Try the opening example on paper before you reveal the steps.</li><li>Continue along the path. When an investigation appears, draw or tabulate a small case first, then explain what stays true as it grows.</li><li>Choose one goal for today. For AMC speed, use <a href="tests.html?section=speed">Part A</a>. For the harder questions, use <a href="tests.html?section=depth">Part B</a>. In the lead-up to the school entrance test, use <a href="tests.html?section=rossmoyne">Rossmoyne practice</a>. Keep the last few minutes for one correction.</li></ol>
 <h2>Your ${first?'2027':'2028'} AMC study plan</h2><p>${first?'By session 104 you will have met all 52 techniques. Sessions 105–152 revisit them in harder and mixed problems.':'Session 360 is your second AMC milestone. Use the later mixed workshops to practise switching methods. Revisit one error from a timed set, then solve a fresh problem using that method.'}</p><p>${practicePlan}</p><div class="profile-grid"><div class="panel profile-stat"><b>${remaining}</b><span>${first?'sessions to the first AMC milestone':'sessions to the second AMC milestone'}</span></div><div class="panel profile-stat"><b>${first?(pace??'—'):availableSlots}</b><span>${first?'average sessions/week needed by 3 August':officialSecond?'study slots before the 2028 AMC at three a week':'study slots before August 2028 at three a week'}</span></div><div class="panel profile-stat"><b>${retained.length} / 52</b><span>techniques retained on delayed checks</span></div><div class="panel profile-stat"><b>${perfect.size}</b><span>different authentic AMC papers with a perfect first sitting</span></div></div><p class="muted">Complete two different examples correctly without help, at least four sessions apart. After a miss or a hint, build a new pair of independent answers.</p>
 ${transferEvidenceHTML(records)}<h2>What to work on next</h2><div class="readiness-list">${revisionHTML(revisionPriorities(records,skills,done),taught)}</div>
 ${nextPractice(records,exams,reviews)}
 <p>For a 20-minute speed check, choose an unopened <a href="tests.html?section=speed">Part A set</a>. For a 40-minute challenge, try <a href="tests.html?section=depth">Part B</a>. Save a full paper for a separate 60-minute sitting.</p><p><a class="secondary" href="coverage.html">Explore the 570-question coverage map</a></p><h2>Parent check-in · about ten minutes each week</h2><ol><li>Ask the learner to explain one solution without reading it. Ask “why does that step work?” and “how do you know you found all cases?”</li><li>Choose one mistake to repair. Classify it as reading, modelling, method, calculation or checking. Solve a changed example later.</li><li>Look for success on unfamiliar problems, including the easier questions. Repeated high marks on a remembered paper are useful practice but weaker readiness evidence.</li><li>Keep a fresh recent paper for a supervised 60-minute rehearsal nearer the AMC. Aim for three different perfect papers, with complete reasoning, as a long-term practice goal.</li></ol>
 <p class="muted">${recent.length?'Recent AMC papers: '+recent.map(e=>`${esc(e.metadata?.title||e.exam_id)} ${e.score}/135`).join(' · '):'No completed AMC papers in recent history yet.'}</p><p class="footer-note">Use the organisers’ linked pages for dates and entry arrangements for your intake.</p></section>`;
}
