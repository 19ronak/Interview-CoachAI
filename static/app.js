const $ = (id) => document.getElementById(id);
let difficulty = 'Easy';
let current = {number:1,total:5,question:null};
let pendingEvaluation = null;
let requestId = null;
const dimensions = [
  ['accuracy','Accuracy'],['relevance','Relevance'],['clarity','Clarity'],['completeness','Completeness'],
  ['technical_understanding','Technical understanding'],['communication','Communication'],['confidence','Confidence'],['structure','Answer structure']
];
document.querySelectorAll('#difficulty button').forEach(btn=>btn.addEventListener('click',()=>{
  document.querySelectorAll('#difficulty button').forEach(b=>b.classList.remove('selected'));
  btn.classList.add('selected'); difficulty=btn.dataset.value;
}));
$('answer-input').addEventListener('input',()=>{$('char-count').textContent=`${$('answer-input').value.length} characters`;});
function showToast(message){$('toast').textContent=message;$('toast').classList.remove('hidden');setTimeout(()=>$('toast').classList.add('hidden'),5500);}
async function api(path,data={}){
  const response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  const payload=await response.json().catch(()=>({error:'Unexpected server response.'}));
  if(!response.ok)throw new Error(payload.error||'Something went wrong.');
  return payload;
}
function busy(button,yes,label){button.disabled=yes;if(yes){button.dataset.old=button.innerHTML;button.textContent=label||'Please wait…';}else if(button.dataset.old){button.innerHTML=button.dataset.old;}}
function setSection(section){['setup','interview','report'].forEach(id=>$(id).classList.toggle('hidden',id!==section));}
$('setup-form').addEventListener('submit',async e=>{
 e.preventDefault();const button=$('start-btn');busy(button,true,'Preparing interview…');
 try{const data=await api('/api/start',{interview_type:$('interview-type').value,difficulty,max_questions:Number($('question-count').value)});
  current={number:data.number,total:data.total,question:data.question};requestId=null;$('session-meta').textContent=`${$('interview-type').value} · ${difficulty} difficulty`;
  $('question-text').textContent=data.question.text;$('question-difficulty').textContent=(data.question.difficulty||difficulty).toUpperCase();$('answer-input').value='';$('char-count').textContent='0 characters';$('evaluation').classList.add('hidden');$('answer-error').classList.add('hidden');updateProgress(0);setSection('interview');window.scrollTo({top:0,behavior:'smooth'});
 }catch(err){showToast(err.message);}finally{busy(button,false);}
});
function updateProgress(answered){const pct=Math.round(answered/current.total*100);$('progress-text').textContent=`QUESTION ${Math.min(answered+1,current.total)} OF ${current.total}`;$('progress-percent').textContent=`${pct}% COMPLETE`;$('progress-bar').style.width=`${pct}%`;}
$('submit-btn').addEventListener('click',async()=>{
 const answer=$('answer-input').value.trim();if(!answer){$('answer-error').textContent='Please write your answer before submitting.';$('answer-error').classList.remove('hidden');return;}
 const button=$('submit-btn');busy(button,true,'Evaluating answer…');$('answer-error').classList.add('hidden');
	 requestId=requestId||crypto.randomUUID();
	 try{const result=await api('/api/answer',{answer,request_id:requestId});requestId=null;pendingEvaluation=result;$('evaluation').classList.remove('hidden');renderEvaluation(result.evaluation);$('answer-input').disabled=true;$('submit-btn').classList.add('hidden');$('next-btn').textContent=result.finished?'View final report →':'Continue to next question →';updateProgress(current.number);$('evaluation').scrollIntoView({behavior:'smooth',block:'start'});
  if(result.finished){$('next-btn').onclick=()=>renderReport(result.report);}
  else{$('next-btn').onclick=()=>{current.number=result.number;current.question=result.question;$('question-text').textContent=result.question.text;$('question-difficulty').textContent=(result.question.difficulty||difficulty).toUpperCase();$('answer-input').value='';$('answer-input').disabled=false;$('char-count').textContent='0 characters';$('submit-btn').classList.remove('hidden');$('evaluation').classList.add('hidden');updateProgress(current.number-1);window.scrollTo({top:0,behavior:'smooth'});};}
 }catch(err){$('answer-error').textContent=err.message;$('answer-error').classList.remove('hidden');}finally{busy(button,false);}
});
function renderEvaluation(e){$('score-value').textContent=Number(e?.score??0).toFixed(1);const grid=$('score-grid');grid.innerHTML='';dimensions.forEach(([key,label])=>{const item=document.createElement('div');item.className='score-item';item.innerHTML=`<span>${label}</span><strong>${Number(e?.[key]??0).toFixed(1)}<small style="font-size:10px;color:#8490a5"> / 10</small></strong>`;grid.appendChild(item);});$('good-text').textContent=e?.what_was_good||'Keep practicing clear and complete answers.';$('improve-text').textContent=e?.what_could_improve||'Add more detail and a relevant example where appropriate.';$('tip-text').textContent=e?.learning_tip||'Use a simple structure: point, explanation, example.';$('ideal-answer').textContent=e?.ideal_answer||'No sample answer was provided.';}
$('end-btn').addEventListener('click',async()=>{if(!confirm('End this interview and view your report?'))return;try{const result=await api('/api/end');renderReport(result.report);}catch(err){showToast(err.message);}});
function addList(id,items){const ul=$(id);ul.innerHTML='';(Array.isArray(items)?items:[]).forEach(item=>{const li=document.createElement('li');li.textContent=item;ul.appendChild(li);});if(!ul.children.length){const li=document.createElement('li');li.textContent='Keep practicing to build consistency.';ul.appendChild(li);}}
function renderReport(report){if(!report){showToast('No report was returned.');return;}setSection('report');$('report-stats').innerHTML='';const stats=[['Overall score',`${Number(report.overall_score||0).toFixed(1)}<small> / 10</small>`,'Average answer rating'],['Questions answered',String(report.questions_answered||0),'Completed in this session'],['Follow-ups',String(report.follow_ups||0),'Adaptive follow-up questions']];stats.forEach(([label,value,note])=>{const card=document.createElement('div');card.className='stat-card';card.innerHTML=`<span>${label}</span><strong>${value}</strong><small>${note}</small>`;$('report-stats').appendChild(card);});
 const bars=$('dimension-bars');bars.innerHTML='';const scores=report.dimension_scores||{};dimensions.forEach(([key,label])=>{const val=Math.max(0,Math.min(10,Number(scores[key]||0)));const row=document.createElement('div');row.className='dimension-row';row.innerHTML=`<div class="dimension-label"><span>${label}</span><strong>${val.toFixed(1)}/10</strong></div><div class="bar-bg"><div style="width:${val*10}%"></div></div>`;bars.appendChild(row);});
 addList('strength-list',report.strong_areas);addList('improve-list',report.areas_for_improvement);addList('recommendation-list',report.recommended_preparation);window.scrollTo({top:0,behavior:'smooth'});}
$('restart-btn').addEventListener('click',async()=>{try{await api('/api/reset');}catch(_){}pendingEvaluation=null;requestId=null;$('answer-input').disabled=false;$('submit-btn').classList.remove('hidden');$('answer-input').value='';setSection('setup');window.scrollTo({top:0,behavior:'smooth'});});
