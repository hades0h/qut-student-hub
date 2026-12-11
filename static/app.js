const $=s=>document.querySelector(s),esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const api=async(m,u,b)=>{const r=await fetch(u,{method:m,headers:{'Content-Type':'application/json'},body:b?JSON.stringify(b):undefined});const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||'Failed');return j;};
let S={cfg:null,app:null,cur:'dashboard'},timer=null;
const D=()=>S.app.sections[S.cur]??(S.app.sections[S.cur]={});
const inp=(l,f,v,o={})=>`<label class="fld"><span>${l}</span><input data-f="${f}" ${o.l?`data-l="${o.l}" data-i="${o.i}"`:''} type="${o.type||'text'}" value="${esc(v)}" placeholder="${o.ph||''}"></label>`;
const sel=(l,f,v,opts,o={})=>`<label class="fld"><span>${l}</span><select data-f="${f}" ${o.l?`data-l="${o.l}" data-i="${o.i}"`:''}><option value="">Select…</option>${opts.map(([a,b])=>`<option value="${a}" ${String(v)===String(a)?'selected':''}>${esc(b)}</option>`).join('')}</select></label>`;
const chk=(l,f,v)=>`<label class="row"><input type="checkbox" data-f="${f}" ${v?'checked':''}> ${l}</label>`;

const forms={
  dashboard(){
    const m=S.app.summary;
    return `<h1>Welcome, ${esc(m.name)} (${esc(m.student_id)})</h1><p class="muted">${esc(m.course)}</p>
    <div class="grid">
      <div class="card"><span class="muted">QUT GPA (7-Point)</span><h2>${m.gpa?m.gpa.toFixed(2)+' / 7.0':'N/A'}</h2></div>
      <div class="card"><span class="muted">Degree Progress</span><h2>${m.passed_cp} / ${m.total_cp} cp (${m.pct_complete}%)</h2><span class="muted">+${m.enrolled_cp} cp enrolled</span></div>
      <div class="card"><span class="muted">Assessments</span><h2>${m.pending_count} pending</h2><span class="muted">${m.done_count} completed</span></div>
      <div class="card"><span class="muted">Timetable</span><h2>${m.classes_count} classes</h2><span class="muted">${m.concession_active?'Concession Active':'Concession Pending'}</span></div>
    </div>
    <div class="card"><b>Quick Actions</b><div class="row" style="margin-top:8px">
      <button type="button" data-go="autogen">⚡ Smart Auto-Setup (Units &amp; Calendar)</button>
      <a href="https://qut.edu.au" target="_blank"><button type="button" class="ghost">QUT Canvas</button></a>
      <a href="https://qut.edu.au" target="_blank"><button type="button" class="ghost">HiQ / eStudent</button></a>
    </div></div>`;
  },
  autogen(){
    const p=S.app.sections.profile||{};
    return `<h1>⚡ Smart Auto-Setup</h1><p class="muted">Auto-generate your QUT units, timetable, and grades.</p>
    <div class="card"><h3>1. Auto-Generate Units by QUT Degree</h3>
      <div class="grid">${inp('Your Name','full_name',p.full_name,{ph:'Isaac Cantor'})}${inp('QUT Student ID','student_id',p.student_id,{ph:'n11849201'})}
      <label class="fld"><span>Select QUT Degree</span><select id="ag_deg"><option value="">Choose degree…</option>${Object.entries(S.cfg.degrees).map(([k,v])=>`<option value="${k}">${esc(v)}</option>`).join('')}</select></label></div>
      <button type="button" data-act="gen-degree">Generate Core QUT Units</button>
    </div>
    <div class="card"><h3>2. Import Canvas / Allocate+ Timetable (.ics File)</h3><p class="muted">Upload your .ics calendar file from Canvas or Allocate+ to auto-fill classes &amp; due dates.</p><input type="file" id="ag_ics" accept=".ics"></div>
    <div class="card"><h3>3. Paste eStudent Grades / Study Plan</h3><p class="muted">Paste lines like <code>IFB104 Building IT Systems 7</code> to auto-extract units &amp; GPA.</p>
      <textarea id="ag_txt" style="min-height:80px" placeholder="IFB104 Building IT Systems 7&#10;EGB101 Engineering Design 6"></textarea>
      <button type="button" style="margin-top:8px" data-act="gen-estudent">Extract Units &amp; Grades</button>
    </div><p id="ag_msg" class="ok"></p>`;
  },
  units(d){
    d.items??=[];const m=S.app.summary;
    return `<h1>My Units &amp; GPA</h1><div class="card"><b>Live GPA: ${m.gpa?m.gpa.toFixed(2)+' / 7.00':'Add graded units'}</b> · Passed: <b>${m.passed_cp} cp</b> · Enrolled: <b>${m.enrolled_cp} cp</b></div>
    ${d.items.map((x,i)=>`<div class="card"><div class="grid">${inp('Unit Code','code',x.code,{l:'items',i})}${inp('Unit Name','name',x.name,{l:'items',i})}${inp('CP','cp',x.cp||12,{l:'items',i,type:'number'})}${sel('Grade','grade',x.grade,S.cfg.grades,{l:'items',i})}${inp('Semester','semester',x.semester,{l:'items',i})}</div><button class="ghost" data-act="del" data-l="items" data-i="${i}">Remove</button></div>`).join('')}
    <button data-act="add-unit">Add QUT Unit</button>`;
  },
  assessments(d){
    d.items??=[];
    return `<h1>Assessments &amp; Deadlines</h1>
    ${d.items.map((x,i)=>`<div class="card"><div class="grid">${inp('Unit','unit',x.unit,{l:'items',i})}${inp('Title','title',x.title,{l:'items',i})}${sel('Type','type',x.type,S.cfg.assess_types.map(t=>[t,t]),{l:'items',i})}${inp('Weight %','weight',x.weight,{l:'items',i,type:'number'})}${inp('Due Date','due',x.due,{l:'items',i,type:'date'})}${inp('Score','score',x.score,{l:'items',i})}</div>
    <div class="row" style="margin-top:8px"><label class="row"><input type="checkbox" data-f="done" data-l="items" data-i="${i}" ${x.done?'checked':''}> Completed</label><button class="ghost" data-act="del" data-l="items" data-i="${i}">Remove</button></div></div>`).join('')}
    <button data-act="add-assess">Add Assessment</button>`;
  },
  timetable(d){
    d.items??=[];
    return `<h1>Weekly Class Timetable</h1>
    ${d.items.map((x,i)=>`<div class="card"><div class="grid">${sel('Day','day',x.day,S.cfg.days.map(dy=>[dy,dy]),{l:'items',i})}${inp('Time','time',x.time,{l:'items',i,ph:'09:00–11:00'})}${inp('Unit','unit',x.unit,{l:'items',i})}${sel('Type','kind',x.kind,S.cfg.class_types.map(k=>[k,k]),{l:'items',i})}${inp('Room','room',x.room,{l:'items',i,ph:'GP-P419'})}</div><button class="ghost" data-act="del" data-l="items" data-i="${i}">Remove</button></div>`).join('')}
    <button data-act="add-class">Add Class</button>`;
  },
  finance(d){
    return `<h1>HECS-HELP, Fees &amp; Concession</h1><div class="card">
      <p>${chk('HECS-HELP eCAF Submitted','hecs_ecaf',d.hecs_ecaf)}</p><p>${chk('SA-HELP Form Submitted','sa_help',d.sa_help)}</p>
      <p>${chk('Translink Tertiary Concession Active (go card)','translink_concession',d.translink_concession)}</p><p>${chk('SSAF / Fees Finalised','ssaf_paid',d.ssaf_paid)}</p>
      ${inp('Estimated HELP Balance ($ AUD)','hecs_balance',d.hecs_balance,{type:'number'})}</div>${chk('Confirm fee status reviewed','reviewed',d.reviewed)}`;
  },
  profile(d){
    return `<h1>QUT Student ID &amp; Info</h1>
    <div class="grid">${inp('Student Number','student_id',d.student_id,{ph:'n11849201'})}${inp('Full Name','full_name',d.full_name)}${inp('QUT Email','qut_email',d.qut_email)}</div>
    <div class="grid">${inp('Degree / Course','course',d.course)}${sel('Campus','campus',d.campus,S.cfg.campuses.map(c=>[c,c]))}${inp('Semester','semester',d.semester)}</div>`;
  }
};

function nav(){const a=S.app;$('#nav').innerHTML=S.cfg.sections.map(([k,l])=>`<a data-go="${k}" class="${k===S.cur?'cur':''}"><span>${l}</span>${(k==='dashboard'||k==='autogen')?'':`<span class="badge ${a.status[k]?'ok':''}">${a.status[k]?'Ready':'Empty'}</span>`}</a>`).join('');}
function render(){nav();$('#main').innerHTML=forms[S.cur](D());}
function queueSave(){$('#saved').textContent='Saving…';clearTimeout(timer);const k=S.cur;timer=setTimeout(async()=>{try{const r=await api('PUT','/api/section/'+k,{data:S.app.sections[k]});S.app.status=r.status;S.app.errors=r.errors;S.app.summary=r.summary;nav();$('#saved').textContent='Saved';if(k==='units')render();}catch(e){$('#saved').textContent='Error: '+e.message;}},300);}
const blank={unit:{code:'',name:'',cp:12,grade:'ongoing',semester:'Sem 1 2026'},assess:{unit:'',title:'',type:'Assignment / Project',weight:'',due:'',score:'',done:false},cls:{day:'Monday',time:'',unit:'',kind:'Lecture',room:''}};

async function onEdit(e){
  const t=e.target,d=D();
  if(t.id==='ag_ics'&&t.files[0]){try{S.app=await api('POST','/api/generate/ics',{ics:await t.files[0].text()});nav();$('#ag_msg').textContent='Imported .ics calendar!';}catch(x){alert(x.message);}return;}
  if(!t.dataset.f)return;
  const v=t.type==='checkbox'?t.checked:t.value;
  if(t.dataset.l)d[t.dataset.l][+t.dataset.i][t.dataset.f]=v;else d[t.dataset.f]=v;
  queueSave();
}
async function onClick(e){
  const t=e.target.closest('[data-act],[data-go]');if(!t)return;const d=D();
  if(t.dataset.go){e.preventDefault();S.cur=t.dataset.go;return render();}
  const a=t.dataset.act;
  if(a==='gen-degree'){try{S.app=await api('POST','/api/generate/degree',{degree:$('#ag_deg').value,student_id:$('[data-f="student_id"]')?.value||'',full_name:$('[data-f="full_name"]')?.value||''});nav();$('#ag_msg').textContent='Generated QUT units!';}catch(x){alert(x.message);}return;}
  if(a==='gen-estudent'){try{S.app=await api('POST','/api/generate/estudent',{text:$('#ag_txt').value});nav();$('#ag_msg').textContent='Extracted units & grades!';}catch(x){alert(x.message);}return;}
  if(a==='add-unit')d.items.push({...blank.unit});else if(a==='add-assess')d.items.push({...blank.assess});else if(a==='add-class')d.items.push({...blank.cls});else if(a==='del')d[t.dataset.l].splice(+t.dataset.i,1);else return;
  render();queueSave();
}
async function boot(){
  const me=await api('GET','/api/me');if(!me.email){$('#auth').classList.remove('hidden');$('#app').classList.add('hidden');return;}
  S.cfg=await api('GET','/api/config');S.app=await api('GET','/api/application');$('#auth').classList.add('hidden');$('#app').classList.remove('hidden');render();
}
async function auth(k){try{await api('POST','/api/'+k,{email:$('#email').value,password:$('#pw').value});$('#autherr').textContent='';boot();}catch(e){$('#autherr').textContent=e.message;}}$('#login').onclick=()=>auth('login');$('#register').onclick=()=>auth('register');$('#logout').onclick=async()=>{await api('POST','/api/logout');boot();};
$('#autofill').onclick=async()=>{S.app=await api('POST','/api/autofill');$('#saved').textContent='Sample loaded!';render();};
$('#resetapp').onclick=async()=>{S.app=await api('POST','/api/reset');$('#saved').textContent='Cleared';render();};
$('#main').addEventListener('input',onEdit);$('#main').addEventListener('change',onEdit);$('#main').addEventListener('click',onClick);$('#nav').addEventListener('click',onClick);
boot();

