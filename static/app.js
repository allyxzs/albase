const API = '/api/v1';
const state = { page: 'home', search: '', status: '', sort: 'newest', limit: 8, offset: 0, total: 0, homeExpanded: false, pendingDelete: null, editing: null, selectedKind: 'users' };
const $ = (id) => document.getElementById(id);
const els = {
  title: $('page-title'), description: $('page-description'), crumb: $('crumb-current'), date: $('page-date'),
  add: $('add-button'), addLabel: $('add-button-label'), stats: $('stat-grid'), tableHead: $('table-head'), tableBody: $('table-body'),
  tableTitle: $('table-title'), tableKicker: $('table-kicker'), tableSubtitle: $('table-subtitle'), tableTotal: $('table-total'),
  search: $('table-search'), status: $('filter-status'), sort: $('sort-order'), range: $('table-range'), pageNum: $('page-number'),
  prev: $('previous-page'), next: $('next-page'), empty: $('table-empty'), dialog: $('record-dialog'), form: $('record-form'), fields: $('dialog-fields'),
  dialogTitle: $('dialog-title'), dialogKicker: $('dialog-kicker'), dialogDesc: $('dialog-description'), dialogError: $('dialog-error'),
  confirm: $('confirm-dialog'), toast: $('toast-stack'),
};

const labels = { active: 'Ativo', invited: 'Convidado', paused: 'Pausado', draft: 'Rascunho', archived: 'Arquivado' };
const pageCopy = {
  home: { crumb: 'Visão geral', title: 'A base está viva', description: 'Um lugar claro para o que faz seu produto acontecer.', add: 'Adicionar registro' },
  users: { crumb: 'Usuários', title: 'As pessoas primeiro', description: 'Quem faz parte da história, em uma lista só.', add: 'Adicionar usuário' },
  products: { crumb: 'Produtos', title: 'O que ganha forma', description: 'Seu catálogo e o que ainda está na prateleira.', add: 'Adicionar produto' },
};

function h(value='') { return String(value).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function initials(value='') { return value.trim().split(/\s+/).slice(0,2).map(w=>w[0]||'').join('').toUpperCase() || '•'; }
function dateLabel(value) { const date = new Date(value); if(Number.isNaN(date.getTime())) return '—'; return new Intl.DateTimeFormat('pt-BR',{day:'2-digit',month:'short',year:'numeric'}).format(date).replace('.',''); }
function money(value) { return new Intl.NumberFormat('pt-BR',{style:'currency',currency:'BRL'}).format(Number(value)||0); }
function toast(message, type='') { const node=document.createElement('div'); node.className=`toast ${type}`; node.textContent=message; els.toast.append(node); setTimeout(()=>node.remove(),3600); }
async function request(path, options={}) {
  const response = await fetch(`${API}${path}`, {headers:{'Content-Type':'application/json',...(options.headers||{})},...options});
  if(response.status===204) return null;
  const body = await response.json().catch(()=>({}));
  if(!response.ok) { const issue=body.error || {}; const message=issue.fields?.map(f=>f.message).join(' · ') || issue.message || 'Não foi possível concluir esta ação.'; const error=new Error(message); error.status=response.status; throw error; }
  return body;
}

function setPage(page) {
  state.page = pageCopy[page] ? page : 'home'; state.offset=0; state.search=''; state.status=''; state.sort='newest'; state.homeExpanded=false;
  const copy=pageCopy[state.page];
  els.crumb.textContent=copy.crumb; els.title.innerHTML=`${copy.title}<span class="title-period">.</span>`; els.description.textContent=copy.description; els.addLabel.textContent=copy.add;
  document.querySelectorAll('[data-page]').forEach(el=>el.classList.toggle('active', el.dataset.page===state.page));
  els.stats.hidden=state.page!=='home'; $('side-column').hidden=state.page!=='home';
  els.tableSearch?.focus?.();
  $('table-search').value=''; $('filter-status').value='';
  setTableControls(); refresh(); $('sidebar').classList.remove('open');
}

function setTableControls() {
  const isUsers=state.page==='users', isProducts=state.page==='products';
  if(state.page==='home') { els.tableKicker.textContent='RECENT ARRIVALS'; els.tableTitle.innerHTML='Chegaram por aqui <span class="heading-counter" id="table-total">—</span>'; els.tableSubtitle.textContent='Os registros mais recentes da sua base.'; $('see-all').hidden=false; }
  else if(isUsers) { els.tableKicker.textContent='PEOPLE DIRECTORY'; els.tableTitle.innerHTML='Pessoas na base <span class="heading-counter" id="table-total">—</span>'; els.tableSubtitle.textContent='Contas, funções e estado de cada pessoa.'; $('see-all').hidden=true; }
  else { els.tableKicker.textContent='PRODUCT CATALOG'; els.tableTitle.innerHTML='Inventário <span class="heading-counter" id="table-total">—</span>'; els.tableSubtitle.textContent='Catálogo, preço e quantidade disponível.'; $('see-all').hidden=true; }
  const statuses=isProducts?[['active','Ativo'],['draft','Rascunho'],['archived','Arquivado']]:[['active','Ativo'],['invited','Convidado'],['paused','Pausado']];
  $('filter-status').innerHTML='<option value="">Qualquer status</option>'+statuses.map(([v,l])=>`<option value="${v}">${l}</option>`).join('');
  const sorts=isProducts?[['newest','Mais recentes'],['name','Nome A–Z'],['price_low','Menor preço'],['price_high','Maior preço'],['stock_low','Menor estoque']]:[['newest','Mais recentes'],['oldest','Mais antigos'],['name','Nome A–Z']];
  $('sort-order').innerHTML=sorts.map(([v,l])=>`<option value="${v}">${l}</option>`).join('');
  $('table-head').innerHTML=state.page==='home'
    ? '<tr><th>REGISTRO</th><th>TIPO</th><th>IDENTIFICAÇÃO</th><th>CHEGOU EM</th><th></th></tr>'
    : isUsers ? '<tr><th>PESSOA</th><th>E-MAIL</th><th>FUNÇÃO</th><th>ESTADO</th><th>ENTROU EM</th><th></th></tr>'
      : '<tr><th>PRODUTO</th><th>SKU</th><th>CATEGORIA</th><th>PREÇO</th><th>UNIDADES</th><th>ESTADO</th><th></th></tr>';
}

async function refresh() {
  try {
    $('connection-label').textContent='Conectado à base'; document.querySelector('.connection-state').classList.remove('is-offline');
    if(state.page==='home') await refreshHome(); else await refreshCollection(state.page);
  } catch(error) {
    $('connection-label').textContent='Base indisponível'; document.querySelector('.connection-state').classList.add('is-offline');
    els.tableBody.innerHTML=`<tr><td colspan="7"><div class="table-empty"><span class="empty-orbit">×</span><h3>Não conseguimos alcançar a base</h3><p>${h(error.message)}</p></div></td></tr>`;
    toast('A API não respondeu. Confira se o servidor está rodando.', 'error');
  }
}

async function refreshHome() {
  const [overview, users, products] = await Promise.all([
    request('/overview'), request(`/users?limit=100&q=${encodeURIComponent(state.search)}`), request(`/products?limit=100&q=${encodeURIComponent(state.search)}`),
  ]);
  $('stat-users').textContent=overview.users.total; $('stat-users-active').textContent=overview.users.active; $('nav-users').textContent=overview.users.total;
  $('stat-products').textContent=overview.products.total; $('stat-products-units').textContent=overview.products.units.toLocaleString('pt-BR'); $('nav-products').textContent=overview.products.total;
  $('stat-low-stock').textContent=overview.products.low_stock;
  const allRows=[...users.data.map(x=>({...x,kind:'user',detail:x.email})),...products.data.map(x=>({...x,kind:'product',detail:x.sku}))].sort((a,b)=>new Date(b.created_at)-new Date(a.created_at));
  const merged=allRows.slice(0,state.homeExpanded?100:8);
  state.total=users.total+products.total; els.tableTotal.textContent=state.total;
  $('see-all').hidden=state.total<=8; $('see-all').innerHTML=state.homeExpanded?'Mostrar menos <span>↑</span>':'Ver todos <span>→</span>';
  els.tableBody.innerHTML=merged.map(item=>`<tr><td><div class="record-primary"><span class="record-avatar ${item.kind==='product'?'product':''}">${h(initials(item.name))}</span><span class="record-name"><b>${h(item.name)}</b><small>#${String(item.id).padStart(4,'0')}</small></span></div></td><td><span class="cell-secondary">${item.kind==='user'?'Pessoa':'Produto'}</span></td><td><span class="cell-mono">${h(item.detail)}</span></td><td><span class="cell-secondary">${dateLabel(item.created_at)}</span></td><td><div class="row-actions"><button class="row-action" data-open-kind="${item.kind}" data-id="${item.id}" title="Editar registro" aria-label="Editar ${h(item.name)}">↗</button><button class="row-action delete" data-delete-kind="${item.kind}" data-id="${item.id}" title="Excluir registro" aria-label="Excluir ${h(item.name)}">×</button></div></td></tr>`).join('');
  const cats=overview.categories;
  $('category-list').innerHTML=cats.length?cats.map((c,i)=>`<div class="category-item"><span>${h(c.category)}</span><span>${c.count} ${c.count===1?'item':'itens'}</span><div class="category-track"><i style="width:${Math.max(7,Math.round(c.count/Math.max(1,cats[0].count)*100))}%;opacity:${1-i*.08}"></i></div></div>`).join(''):'<div class="pulse-empty">Quando os primeiros produtos chegarem, as categorias aparecem por aqui.</div>';
  const now=new Date(); $('updated-time').textContent=new Intl.DateTimeFormat('pt-BR',{hour:'2-digit',minute:'2-digit'}).format(now);
  els.empty.hidden=merged.length>0; if(!merged.length) els.empty.style.display='flex'; else els.empty.style.display='none';
  els.range.textContent=`${merged.length?1:0}–${merged.length} de ${state.total} registros`; els.pageNum.textContent='1'; els.prev.disabled=true; els.next.disabled=true;
}

async function refreshCollection(kind) {
  const params=new URLSearchParams({limit:String(state.limit),offset:String(state.offset),sort:state.sort});
  if(state.search)params.set('q',state.search); if(state.status)params.set('status',state.status);
  const result=await request(`/${kind}?${params}`); state.total=result.total;
  els.tableTotal.textContent=result.total;
  els.tableBody.innerHTML=result.data.map(kind==='users'?renderUserRow:renderProductRow).join('');
  els.empty.hidden=result.data.length>0; els.empty.style.display=result.data.length?'none':'flex';
  const first=result.total?state.offset+1:0, last=Math.min(state.offset+result.data.length,result.total);
  els.range.textContent=`${first}–${last} de ${result.total} registros`; els.pageNum.textContent=String(Math.floor(state.offset/state.limit)+1);
  els.prev.disabled=state.offset===0; els.next.disabled=!result.has_more;
  $('nav-users').textContent=kind==='users'?result.total:$('nav-users').textContent;
  $('nav-products').textContent=kind==='products'?result.total:$('nav-products').textContent;
}

function statusPill(status, low=false) { return `<span class="status-pill ${low?'low':h(status)}"><i></i>${h(labels[status]||status)}</span>`; }
function renderUserRow(u) { return `<tr><td><div class="record-primary"><span class="record-avatar">${h(initials(u.name))}</span><span class="record-name"><b>${h(u.name)}</b><small>#${String(u.id).padStart(4,'0')}</small></span></div></td><td><span class="cell-secondary">${h(u.email)}</span></td><td><span class="cell-secondary">${h(u.role)}</span></td><td>${statusPill(u.status)}</td><td><span class="cell-secondary">${dateLabel(u.created_at)}</span></td><td><div class="row-actions"><button class="row-action" data-edit="${u.id}" title="Editar" aria-label="Editar ${h(u.name)}">↗</button><button class="row-action delete" data-delete="${u.id}" title="Excluir" aria-label="Excluir ${h(u.name)}">×</button></div></td></tr>`; }
function renderProductRow(p) { const low=p.stock<=5&&p.status==='active';return `<tr><td><div class="record-primary"><span class="record-avatar product">${h(initials(p.name))}</span><span class="record-name"><b>${h(p.name)}</b><small>#${String(p.id).padStart(4,'0')}</small></span></div></td><td><span class="cell-mono">${h(p.sku)}</span></td><td><span class="cell-secondary">${h(p.category)}</span></td><td><span class="cell-secondary">${money(p.price)}</span></td><td>${statusPill('active',low).replace(/>Ativo</,'>'+p.stock+' un')}</td><td>${statusPill(p.status)}</td><td><div class="row-actions"><button class="row-action" data-edit="${p.id}" title="Editar" aria-label="Editar ${h(p.name)}">↗</button><button class="row-action delete" data-delete="${p.id}" title="Excluir" aria-label="Excluir ${h(p.name)}">×</button></div></td></tr>`; }

function field(name,label,type='text',value='',placeholder='',full=false,options=null) {
  const id=`field-${name}`; let control='';
  if(options) control=`<select id="${id}" name="${name}" required>${options.map(([v,l])=>`<option value="${h(v)}" ${String(value)===String(v)?'selected':''}>${h(l)}</option>`).join('')}</select>`;
  else control=`<input id="${id}" name="${name}" type="${type}" value="${h(value)}" placeholder="${h(placeholder)}" ${type==='number'?'min="0" step="'+(name==='price'?'0.01':'1')+'"':''} ${type==='email'?'autocomplete="email"':''} required>`;
  return `<div class="field ${full?'full':''}"><label for="${id}">${label}</label>${control}</div>`;
}

function openRecord(kind=null, item=null) {
  state.editing=item?{kind,id:item.id}:null; state.selectedKind=kind||item?.kind||'users';
  els.dialogTitle.textContent=item?'Editar registro':kind==='users'?'Adicionar usuário':kind==='products'?'Adicionar produto':'Um novo registro';
  els.dialogKicker.textContent=item?'EDIT RECORD':kind==='products'?'NEW PRODUCT':kind==='users'?'NEW PERSON':'NEW RECORD';
  els.dialogDesc.textContent=item?'Faça as mudanças necessárias e salve.':'Os campos essenciais. O resto pode esperar.';
  els.dialogError.textContent='';
  renderFields(item);
  els.dialog.showModal();
}

function renderFields(item=null) {
  const kind=state.selectedKind;
  let html='';
  if(!state.editing) html+=field('record_kind','TIPO DE REGISTRO','text',kind,'',false,[['users','Usuário'],['products','Produto']]);
  if(kind==='users') {
    html+=field('name','NOME','text',item?.name||'','Ex.: Joana Martins',true);
    html+=field('email','E-MAIL','email',item?.email||'','joana@empresa.com',true);
    html+=field('role','FUNÇÃO','text',item?.role||'member','Ex.: designer');
    html+=field('status','ESTADO','text',item?.status||'active','',false,[['active','Ativo'],['invited','Convidado'],['paused','Pausado']]);
  } else {
    html+=field('name','NOME DO PRODUTO','text',item?.name||'','Ex.: Caderno Aurora',true);
    html+=field('sku','SKU','text',item?.sku||'','AUR-001');
    html+=field('category','CATEGORIA','text',item?.category||'Geral','Ex.: Papelaria');
    html+=field('price','PREÇO (R$)','number',item?.price||'0.00','0,00');
    html+=field('stock','UNIDADES EM ESTOQUE','number',item?.stock??0,'0');
    html+=field('status','ESTADO','text',item?.status||'active','',false,[['active','Ativo'],['draft','Rascunho'],['archived','Arquivado']]);
  }
  els.fields.innerHTML=html;
  const selector=$('field-record_kind'); if(selector)selector.addEventListener('change',()=>{state.selectedKind=selector.value;renderFields();});
}

async function fetchRecord(kind,id) { return request(`/${kind==='user'?'users':'products'}/${id}`); }
async function editRecord(id,kind=state.page) { try {const collection=kind==='user'?'users':kind==='product'?'products':kind;const item=await fetchRecord(collection,id);openRecord(collection,item);}catch(e){toast(e.message,'error');} }
async function submitRecord(event) {
  event.preventDefault(); els.dialogError.textContent='';
  const form=new FormData(els.form); const body=Object.fromEntries(form.entries()); let kind=state.selectedKind;
  delete body.record_kind;
  if(kind==='products'){body.price=Number(body.price||0);body.stock=Number(body.stock||0);}
  const endpoint=`/${kind}${state.editing?`/${state.editing.id}`:''}`;
  try { await request(endpoint,{method:state.editing?'PATCH':'POST',body:JSON.stringify(body)}); els.dialog.close();toast(state.editing?'Alterações salvas.':'Registro adicionado à base.');await refresh(); }
  catch(e){els.dialogError.textContent=e.message;}
}

function askDelete(kind,id) {state.pendingDelete={kind,id};$('confirm-dialog').showModal();}
async function deleteRecord() {if(!state.pendingDelete)return;const {kind,id}=state.pendingDelete;try{await request(`/${kind==='user'?'users':'products'}/${id}`,{method:'DELETE'});els.confirm.close();toast('Registro removido da base.');state.pendingDelete=null;if(state.offset&&state.offset>=state.total-1)state.offset=Math.max(0,state.offset-state.limit);await refresh();}catch(e){toast(e.message,'error');}}

async function exportData() {
  try {const payload=await request('/export');payload.exported_at=new Date().toISOString();const blob=new Blob([JSON.stringify(payload,null,2)],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=`albase-backup-${new Date().toISOString().slice(0,10)}.json`;a.click();URL.revokeObjectURL(url);toast('Backup JSON pronto para guardar.');}catch(e){toast(e.message,'error');}
}

let searchTimer;
document.querySelectorAll('[data-page]').forEach(link=>link.addEventListener('click',event=>{if(link.tagName==='A'&&link.getAttribute('href')?.startsWith('#'))event.preventDefault();setPage(link.dataset.page);}));
$('add-button').addEventListener('click',()=>openRecord(state.page==='home'?null:state.page));$('empty-add').addEventListener('click',()=>openRecord(state.page==='home'?null:state.page));
$('see-all').addEventListener('click',()=>{state.homeExpanded=!state.homeExpanded;refreshHome();});
$('table-search').addEventListener('input',event=>{clearTimeout(searchTimer);searchTimer=setTimeout(()=>{state.search=event.target.value.trim();state.offset=0;refresh();},220);});
$('filter-status').addEventListener('change',event=>{state.status=event.target.value;state.offset=0;refresh();});$('sort-order').addEventListener('change',event=>{state.sort=event.target.value;state.offset=0;refresh();});
$('previous-page').addEventListener('click',()=>{state.offset=Math.max(0,state.offset-state.limit);refresh();});$('next-page').addEventListener('click',()=>{state.offset+=state.limit;refresh();});
$('record-form').addEventListener('submit',submitRecord);$('dialog-close').addEventListener('click',()=>els.dialog.close());$('cancel-dialog').addEventListener('click',()=>els.dialog.close());$('keep-record').addEventListener('click',()=>els.confirm.close());$('confirm-delete').addEventListener('click',deleteRecord);
$('export-button').addEventListener('click',exportData);$('docs-button').addEventListener('click',()=>window.open('/docs','_blank','noopener'));
$('mobile-menu').addEventListener('click',()=>$('sidebar').classList.toggle('open'));
document.addEventListener('click',event=>{const edit=event.target.closest('[data-edit]');if(edit){editRecord(Number(edit.dataset.edit));return;}const open=event.target.closest('[data-open-kind]');if(open){editRecord(Number(open.dataset.id),open.dataset.openKind);return;}const del=event.target.closest('[data-delete]');if(del){askDelete(state.page==='users'?'user':'product',Number(del.dataset.delete));return;}const delUnified=event.target.closest('[data-delete-kind]');if(delUnified){askDelete(delUnified.dataset.deleteKind,Number(delUnified.dataset.id));return;}});
document.addEventListener('keydown',event=>{if(event.key==='Escape')$('sidebar').classList.remove('open');if(event.key.toLowerCase()==='n'&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)){event.preventDefault();openRecord(state.page==='home'?null:state.page);}});

const now=new Date();$('page-date').textContent=new Intl.DateTimeFormat('en-US',{weekday:'long',month:'long',day:'numeric'}).format(now).toUpperCase();
setTableControls();refresh();
