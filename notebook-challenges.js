// Authored challenges only. A signed solution is fetched on explicit request after an attempt.
export function mountNotebookChallenges(target,{problems,history,submit,openSolution,showSolution,standalone=false}) {
  const choices=problems.filter(p=>p.source_type==='original_authored' && /^(K\d{3}|N[1-4]\.(26|27|28|29|30))$/.test(p.id));
  if(!choices.length){
    if(standalone)target.textContent='No challenges loaded. Reconnect and open Extra challenges again.';
    return;
  }
  const saved=new Map();
  for(const a of history){
    if(!saved.has(a.problem_id) && ['guided','independent'].includes(a.evidence_level) && String(a.answer_text??'').trim())
      saved.set(a.problem_id,a);
  }
  const drafts=new Map();
  target.classList.add('challenge-study','panel');
  target.innerHTML=(standalone?'<div class="eyebrow">YOUR MATHEMATICAL NOTEBOOK</div><h1>Extra challenges</h1>':'<details class="review-detail"><summary>Extra challenge practice</summary>')+
    `<p class="muted">Work on paper first. Submit your answer to unlock the explanation. These challenges leave your lesson score unchanged.</p>
    <div class="ch-tools">
      <label>Challenge<select data-choice></select></label>
      <button class="ghost" type="button" data-next>Next unanswered</button>
    </div>
    <p class="ch-count"></p><div data-panel></div>`+(standalone?'':'</details>');
  const get=sel=>target.querySelector(sel);
  const select=get('[data-choice]'),panel=get('[data-panel]'),next=get('[data-next]');
  let current, busy=false;
  choices.forEach(p=>select.add(new Option(p.title,p.id)));
  function progress(){
    let n=0;
    choices.forEach((p,i)=>{
      const attempted=saved.has(p.id);
      if(attempted)n++;
      select.options[i].textContent=(attempted?'✓ ':'')+(i+1)+'. '+p.title;
    });
    get('.ch-count').textContent=n+' of '+choices.length+' answered';
    next.disabled=busy || !choices.some(p=>p!==current && !saved.has(p.id));
    select.disabled=busy;
  }
  function open(p,focus=false){
    if(busy || !p)return;
    const old=get('textarea');
    if(old&&!saved.has(current.id))drafts.set(current.id,{answer:old.value,help:get('input').checked});
    panel.querySelector('video')?.pause();
    current=p; select.value=p.id;
    progress();
    panel.innerHTML=`<article>
      <h2 tabindex="-1"></h2>
      <p class="math-copy ch-prompt"></p>
      <form>
        <label>Your answer<textarea rows="2" maxlength="3000" required spellcheck="false"></textarea></label>
        <label class="ch-help"><input type="checkbox"> I used help</label>
        <button type="submit" class="primary">Submit answer</button>
      </form>
      <div data-saved hidden><b>Your first answer</b><p class="math-copy"></p></div>
      <p class="ch-outcome" role="status"></p>
      <button type="button" class="secondary" data-replay hidden>Open worked solution</button>
      <div data-solution></div></article>`;
    const form=get('form'),answer=get('textarea'),help=get('input'),result=get('.ch-outcome'),replay=get('[data-replay]');
    const title=panel.querySelector('h2');
    title.textContent=p.title;
    get('.ch-prompt').textContent=p.prompt;
    if(focus)title.focus();
    answer.value=drafts.get(p.id)?.answer||'';
    help.checked=drafts.get(p.id)?.help||false;
    function lock(on){
      busy=on;
      for(const control of form.elements)control.disabled=on;
      replay.disabled=on; progress();
    }
    function graded(a){
      form.hidden=true;
      get('[data-saved]').hidden=false;
      get('[data-saved] p').textContent=a.answer_text;
      replay.hidden=false;
      const feedback=a.is_correct===true?'Correct.':a.is_correct===false?'Check your method against the worked solution.':'Compare your answer and reasoning with the worked solution.';
      result.textContent=(a.evidence_level==='guided'?'Saved with help. ':'')+feedback;
    }
    if(saved.has(p.id))graded(saved.get(p.id));
    form.addEventListener('submit',async event=>{
      event.preventDefault();
      if(busy || saved.has(p.id))return;
      const response=answer.value.trim();
      if(!response){result.textContent='Enter your answer first.';answer.focus();return}
      lock(true); result.textContent='Saving your answer…';
      try{
        const record=await submit(p.id,response,help.checked);
        saved.set(p.id,record); drafts.delete(p.id);
        graded(record);
      } catch(err){result.textContent=err.message||'Your answer could not be saved. Try again.'}
      finally{lock(false)}
      if(saved.has(p.id))replay.focus();
    });
    replay.addEventListener('click',async()=>{
      if(busy||!saved.has(p.id))return;
      lock(true);
      try{
        const data=await openSolution(p.id);
        if(!panel.isConnected)return;
        graded(saved.get(p.id));
        const dest=get('[data-solution]');
        showSolution(dest,data,p.id);
        replay.hidden=true;
        dest.tabIndex=-1;dest.focus({preventScroll:true});
        dest.scrollIntoView({block:'nearest'});
      } catch(err){result.textContent=err.message||'Reconnect and try opening your solution again.'}
      finally{lock(false)}
    });
  }
  select.onchange=()=>open(choices[select.selectedIndex]);
  next.onclick=()=>{
    const i=select.selectedIndex;
    open([...choices.slice(i+1),...choices.slice(0,i)].find(p=>!saved.has(p.id)),true);
  };
  target.querySelector('details')?.addEventListener('toggle',e=>{if(!e.target.open)panel.querySelector('video')?.pause()});
  open(choices.find(p=>!saved.has(p.id))||choices[0]);
}
