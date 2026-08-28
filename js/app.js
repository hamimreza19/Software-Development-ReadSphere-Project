const API_BASE_URL = 'http://localhost:8000';
const PROTECTED_PAGES = ['bookmarks','favorites','statistics','history','profile','settings','admin','reader','cart','orders'];
const GUEST_ONLY_PAGES = ['login','register'];
let currentUserCache = null;
let readerState = {bookId:null,currentPage:1,totalPages:1,content:'',fontSize:18,lineHeight:1.8,readerWidth:800,chapters:[]};
let readerTimerInterval=null,readerStartTime=null,searchDebounceTimer=null;

function detectPage(){const f=window.location.pathname.split('/').pop().replace('.html','');return f||'index'}

const api={
  async request(method,endpoint,data=null){
    const url=`${API_BASE_URL}${endpoint}`,headers={'Content-Type':'application/json'};
    const token=localStorage.getItem('access_token');
    if(token)headers['Authorization']=`Bearer ${token}`;
    const config={method,headers};
    if(data&&method!=='GET')config.body=JSON.stringify(data);
    try{
      let response=await fetch(url,config);
      if(response.status===401){
        const refreshed=await attemptTokenRefresh();
        if(refreshed){
          headers['Authorization']=`Bearer ${localStorage.getItem('access_token')}`;
          response=await fetch(url,{...config,headers});
        }else{handleLogout();throw{status:401,data:{detail:'Session expired'}}}
      }
      if(!response.ok){const e=await response.json().catch(()=>({}));throw{status:response.status,data:e}}
      return response.json();
    }catch(err){if(err.status)throw err;showToast('Network error','error');throw{status:0,data:{detail:'Network error'}}}
  },
  get(e){return this.request('GET',e)},post(e,d){return this.request('POST',e,d)},put(e,d){return this.request('PUT',e,d)},delete(e){return this.request('DELETE',e)}
};

async function attemptTokenRefresh(){
  const rt=localStorage.getItem('refresh_token');if(!rt)return false;
  try{const r=await fetch(`${API_BASE_URL}/api/auth/refresh`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({refresh_token:rt})});
  if(!r.ok)return false;const d=await r.json();localStorage.setItem('access_token',d.access_token);localStorage.setItem('refresh_token',d.refresh_token);return true}catch{return false}
}

function checkAuth(){return!!localStorage.getItem('access_token')}

async function getCurrentUser(){
  if(currentUserCache)return currentUserCache;if(!checkAuth())return null;
  try{currentUserCache=await api.get('/api/auth/me');return currentUserCache}catch{currentUserCache=null;return null}
}

async function handleRegister(e){
  e.preventDefault();
  const n=document.getElementById('nameInput').value.trim(),em=document.getElementById('emailInput').value.trim(),pw=document.getElementById('passwordInput').value,cp=document.getElementById('confirmPassword').value;
  if(!n||!em||!pw){showToast('All fields required','error');return}
  if(pw.length<6){showToast('Password min 6 chars','error');return}
  if(pw!==cp){showToast('Passwords no match','error');return}
  try{await api.post('/api/auth/register',{name:n,email:em,password:pw});showToast('Account created!','success');window.location.href='login.html'}catch(err){showToast(err.data?.detail||'Registration failed','error')}
}

async function handleLogin(e){
  e.preventDefault();
  const em=document.getElementById('emailInput').value.trim(),pw=document.getElementById('passwordInput').value,rm=document.getElementById('rememberMe')?.checked||false;
  if(!em||!pw){showToast('Email and password required','error');return}
  try{const d=await api.post('/api/auth/login',{email:em,password:pw,remember_me:rm});localStorage.setItem('access_token',d.access_token);localStorage.setItem('refresh_token',d.refresh_token);currentUserCache=null;showToast('Login successful!','success');window.location.href='index.html'}catch(err){showToast(err.data?.detail||'Login failed','error')}
}

async function handleSocialLogin(provider){
  const providerNames={google:'Google',facebook:'Facebook',github:'GitHub'};
  const modal=document.getElementById('modalContent');
  const overlay=document.getElementById('modalOverlay');
  if(!modal||!overlay)return;
  modal.innerHTML=`<div style="text-align:center;padding:1.5rem;"><h3 style="margin-bottom:1rem;">Sign in with ${providerNames[provider] || provider}</h3><p style="color:var(--text2);margin-bottom:1.5rem;font-size:.9rem;">Enter your ${providerNames[provider] || provider} email to continue</p><input type="email" id="socialEmail" class="form-input" placeholder="Your ${providerNames[provider] || provider} email" style="margin-bottom:.75rem;"><input type="text" id="socialName" class="form-input" placeholder="Your name" style="margin-bottom:1.5rem;"><div style="display:flex;gap:.5rem;justify-content:flex-end;"><button class="btn btn-outline" onclick="hideModal()">Cancel</button><button class="btn btn-primary" onclick="submitSocialLogin('${provider}')">Continue</button></div></div>`;
  overlay.style.display='flex';overlay.classList.add('show');
  overlay.addEventListener('click',e=>{if(e.target===overlay)hideModal()});
}

async function submitSocialLogin(provider){
  const email=document.getElementById('socialEmail')?.value?.trim();
  const name=document.getElementById('socialName')?.value?.trim();
  if(!email||!name){showToast('Email and name required','error');return}
  try{
    const d=await api.post('/api/auth/social-login',{provider:provider,email:email,name:name});
    localStorage.setItem('access_token',d.access_token);
    localStorage.setItem('refresh_token',d.refresh_token);
    currentUserCache=null;
    hideModal();
    showToast(`Signed in with ${provider}!`,'success');
    window.location.href='index.html';
  }catch(err){showToast(err.data?.detail||'Social login failed','error')}
}

function handleLogout(){localStorage.removeItem('access_token');localStorage.removeItem('refresh_token');currentUserCache=null;window.location.href='login.html'}

function protectRoutes(){
  const page=detectPage();
  if(PROTECTED_PAGES.includes(page)&&!checkAuth()){window.location.href='login.html';return false}
  if(GUEST_ONLY_PAGES.includes(page)&&checkAuth()){window.location.href='index.html';return false}
  return true;
}

async function updateNavigation(){
  const user=await getCurrentUser();
  const ao=document.querySelectorAll('.auth-only'),go=document.querySelectorAll('.guest-only'),admin=document.querySelectorAll('.admin-only');
  const lb=document.querySelectorAll('.nav-actions > a[href="login.html"],.nav-actions > a[href="register.html"]'),lo=document.querySelectorAll('#logoutBtn,#mobileLogoutBtn');
  if(user){
    ao.forEach(e=>e.classList.remove('hidden'));go.forEach(e=>e.classList.add('hidden'));lb.forEach(e=>e.style.display='none');lo.forEach(e=>e.style.display='');
    const ne=document.getElementById('navUserName');if(ne)ne.textContent=user.name;
    (user.role==='admin'||user.role==='super_admin')?admin.forEach(e=>e.classList.remove('hidden')):admin.forEach(e=>e.classList.add('hidden'));
    updateCartBadge();
  }else{ao.forEach(e=>e.classList.add('hidden'));go.forEach(e=>e.classList.remove('hidden'));admin.forEach(e=>e.classList.add('hidden'));lb.forEach(e=>e.style.display='');lo.forEach(e=>e.style.display='none');const cb=document.getElementById('cartBadge');if(cb)cb.style.display='none'}
}

function initMobileNav(){
  const t=document.getElementById('navToggle'),m=document.getElementById('mobileMenu'),c=document.getElementById('mobileMenuClose'),b=document.getElementById('mobileMenuBackdrop');
  function open(){m?.classList.add('open');b?.classList.add('show');document.body.style.overflow='hidden'}
  function close(){m?.classList.remove('open');b?.classList.remove('show');document.body.style.overflow=''}
  t?.addEventListener('click',open);c?.addEventListener('click',close);b?.addEventListener('click',close);
  m?.querySelectorAll('.mobile-menu-link').forEach(l=>l.addEventListener('click',close));
  document.getElementById('logoutBtn')?.addEventListener('click',handleLogout);
  document.getElementById('mobileLogoutBtn')?.addEventListener('click',handleLogout);
}

function initTheme(){
  const s=localStorage.getItem('theme')||'dark';applyThemeClass(s);updateThemeButton(s);
  document.getElementById('themeToggle')?.addEventListener('click',()=>{const c=localStorage.getItem('theme')||'dark',n=c==='dark'?'light':'dark';localStorage.setItem('theme',n);applyThemeClass(n);updateThemeButton(n)});
}
function updateThemeButton(t){const b=document.getElementById('themeToggle');if(b)b.textContent=t==='dark'?'🌙':'☀️'}
function applyThemeClass(t){t==='light'?document.body.classList.add('light-theme'):document.body.classList.remove('light-theme')}
function applyTheme(){applyThemeClass(localStorage.getItem('theme')||'dark')}

async function loadNotifications(){
  if(!checkAuth())return;
  const badge=document.getElementById('notifBadge'),dropdown=document.getElementById('notifDropdown'),bell=document.getElementById('notifBell');
  if(!bell)return;
  try{const d=await api.get('/api/notifications/unread-count'),c=d.count||0;if(badge){badge.textContent=c;badge.style.display=c>0?'flex':'none'}}catch{}
  bell?.addEventListener('click',async(e)=>{
    e.stopPropagation();
    if(dropdown.style.display==='block'){dropdown.style.display='none';return}
    try{const n=await api.get('/api/notifications');
      if(!n.length){dropdown.innerHTML='<div style="padding:1.5rem;text-align:center;color:var(--text3);">No notifications</div>'}
      else{dropdown.innerHTML=n.map(x=>`<div style="padding:.75rem 1rem;border-bottom:1px solid var(--border);${x.is_read?'':'background:var(--accent-glow);'}"><div style="font-size:.875rem;font-weight:${x.is_read?'400':'600'};">${x.message}</div><div style="font-size:.75rem;color:var(--text3);margin-top:.25rem;">${formatDate(x.created_at)}</div></div>`).join('')}
    }catch{dropdown.innerHTML='<div style="padding:1.5rem;text-align:center;color:var(--text3);">No notifications</div>'}
    dropdown.style.display='block';
  });
  document.addEventListener('click',()=>{if(dropdown)dropdown.style.display='none'});
}

function showToast(msg,type='info'){
  const c=document.getElementById('toastContainer');if(!c)return;
  const t=document.createElement('div');t.className=`toast ${type}`;t.textContent=msg;c.appendChild(t);
  setTimeout(()=>t.classList.add('toast-show'),10);
  setTimeout(()=>{t.classList.remove('toast-show');setTimeout(()=>t.remove(),300)},3000);
}

function showModal(title,content,actions=''){
  const o=document.getElementById('modalOverlay'),m=document.getElementById('modalContent');if(!o||!m)return;
  m.innerHTML=`<div class="modal-header"><h3>${title}</h3><button class="modal-close" onclick="hideModal()">✕</button></div><div class="modal-body">${content}</div><div class="modal-actions">${actions}</div>`;
  o.style.display='flex';o.classList.add('show');
  o.addEventListener('click',e=>{if(e.target===o)hideModal()});
}
function hideModal(){const o=document.getElementById('modalOverlay');if(o){o.style.display='none';o.classList.remove('show')}}
function showConfirmModal(title,msg,onConfirm){showModal(title,`<p>${msg}</p>`,`<button class="btn btn-outline" onclick="hideModal()">Cancel</button><button class="btn btn-primary" id="confirmBtn">Confirm</button>`);document.getElementById('confirmBtn')?.addEventListener('click',()=>{hideModal();onConfirm()})}

function formatDate(d){if(!d)return'';return new Date(d).toLocaleDateString('en-US',{year:'numeric',month:'short',day:'numeric'})}
function formatTime(s){if(!s)return'0h';const h=Math.floor(s/3600),m=Math.floor((s%3600)/60);return h>0?`${h}h ${m}m`:`${m}m`}
function debounce(fn,ms){let t;return function(...a){clearTimeout(t);t=setTimeout(()=>fn.apply(this,a),ms)}}

function generateBookCover(book){
  const colors=[['#1a1a2e','#16213e'],['#0f3460','#533483'],['#e94560','#1a1a2e'],['#2c3e50','#3498db'],['#2c3e50','#e74c3c'],['#1b2838','#2980b9'],['#2d3436','#636e72'],['#0c0032','#190061'],['#1f1c2c','#928dab'],['#3c1053','#ad5389'],['#0f2027','#2c5364'],['#1d4350','#a43931'],['#360033','#0b8793'],['#000428','#004e92'],['#1e3c72','#2a5298'],['#333333','#dd1818'],['#373b44','#4286f4'],['#0f0c29','#302b63'],['#200122','#6f0000'],['#0f9b0f','#000000'],['#434343','#000000'],['#1e130c','#9a8478'],['#3a1c71','#d76d77'],['#1a2a6c','#b21f1f'],['#000000','#434343']];
  const[c1,c2]=colors[(book.id||0)%colors.length],tl=(book.title||'Book').split(/[\s,]+/),l1=tl.slice(0,3).join(' '),l2=tl.slice(3,6).join(' '),l3=tl.slice(6,9).join(' '),a=(book.author||'').split(' ').slice(-1)[0]||'',si=`sp${book.id}`,gi=`gr${book.id}`;
  const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
  return`data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="450" height="650" viewBox="0 0 450 650"><defs><linearGradient id="${gi}" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="${c1}"/><stop offset="100%" stop-color="${c2}"/></linearGradient><linearGradient id="${si}" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stop-color="rgba(0,0,0,0.4)"/><stop offset="100%" stop-color="rgba(0,0,0,0)"/></linearGradient><filter id="shadow${book.id}"><feDropShadow dx="4" dy="4" stdDeviation="8" flood-opacity="0.4"/></filter></defs><rect x="22" y="22" width="370" height="560" rx="4" fill="rgba(0,0,0,0.3)" filter="url(#shadow${book.id})"/><rect x="20" y="20" width="40" height="560" rx="4" fill="url(#${si})"/><rect x="20" y="20" width="40" height="560" fill="rgba(0,0,0,0.2)"/><rect x="60" y="20" width="330" height="560" rx="2" fill="url(#${gi})"/><line x1="80" y1="60" x2="370" y2="60" stroke="rgba(255,255,255,0.25)" stroke-width="1"/><text x="225" y="120" text-anchor="middle" fill="rgba(255,255,255,0.95)" font-family="Georgia,serif" font-size="26" font-weight="bold">${esc(l1)}</text>${l2?`<text x="225" y="155" text-anchor="middle" fill="rgba(255,255,255,0.95)" font-family="Georgia,serif" font-size="22" font-weight="bold">${esc(l2)}</text>`:''}${l3?`<text x="225" y="190" text-anchor="middle" fill="rgba(255,255,255,0.95)" font-family="Georgia,serif" font-size="20">${esc(l3)}</text>`:''}<polygon points="225,230 235,240 225,250 215,240" fill="rgba(255,255,255,0.3)"/><line x1="120" y1="270" x2="330" y2="270" stroke="rgba(255,255,255,0.2)" stroke-width="1"/><text x="225" y="310" text-anchor="middle" fill="rgba(255,255,255,0.5)" font-family="sans-serif" font-size="12" letter-spacing="4">${(book.category_name||'FICTION').toUpperCase()}</text><line x1="80" y1="460" x2="370" y2="460" stroke="rgba(255,255,255,0.2)" stroke-width="1"/><text x="225" y="500" text-anchor="middle" fill="rgba(255,255,255,0.8)" font-family="Georgia,serif" font-size="15" font-style="italic">${esc(a)}</text><text x="225" y="540" text-anchor="middle" fill="rgba(255,255,255,0.35)" font-family="sans-serif" font-size="10" letter-spacing="3">READSPHERE</text><rect x="385" y="25" width="3" height="550" fill="rgba(255,255,255,0.08)" rx="1"/></svg>`)}`;
}

function renderBookCard(book){
  const cover=book.cover_image_url&&book.cover_image_url.startsWith('http')?book.cover_image_url:generateBookCover(book);
  const stars='★'.repeat(Math.round(book.rating||0))+'☆'.repeat(5-Math.round(book.rating||0));
  const priceHtml=book.price>0?`<div class="book-price-tag">$${book.price.toFixed(2)}</div>`:'<div class="book-free-tag">Free</div>';
  const cartBtnHtml=book.price>0?`<button class="add-to-cart-btn${book.is_purchased?' added':''}" data-book-id="${book.id}" onclick="event.stopPropagation();addToCart(${book.id})">${book.is_purchased?'Owned':'Add to Cart'}</button>`:'';
  return`<div class="book-card" data-book-id="${book.id}" onclick="window.location.href='book-details.html?id=${book.id}'"><div class="book-cover"><img src="${cover}" alt="${book.title}"><div class="book-cover-overlay"><button class="btn btn-primary btn-sm" onclick="event.stopPropagation();window.location.href='reader.html?id=${book.id}'">▶ Read</button></div></div><div class="book-info"><h3 class="book-title">${book.title}</h3><p class="book-author">${book.author}</p>${priceHtml}<div class="book-rating"><span class="stars">${stars}</span> <span>${(book.rating||0).toFixed(1)}</span></div>${cartBtnHtml}${book.progress_percentage>0?`<div class="book-progress"><div class="progress-bar"><div class="progress-fill" style="width:${book.progress_percentage}%"></div></div><span>${Math.round(book.progress_percentage)}%</span></div>`:''}</div></div>`;
}

function renderFeaturedBook(book){
  const cover=book.cover_image_url&&book.cover_image_url.startsWith('http')?book.cover_image_url:generateBookCover(book);
  const stars='★'.repeat(Math.round(book.rating||0))+'☆'.repeat(5-Math.round(book.rating||0));
  return`<div class="featured-book-card" data-book-id="${book.id}"><div class="featured-cover" style="cursor:pointer;" onclick="window.location.href='book-details.html?id=${book.id}'"><img src="${cover}" alt="${book.title}"></div><div class="featured-info"><h3>${book.title}</h3><p class="text-muted">${book.author}</p><div class="book-rating"><span class="stars">${stars}</span> ${book.rating?.toFixed(1)||'0.0'}</div><p>${book.description||''}</p><button class="btn btn-primary" onclick="window.location.href='reader.html?id=${book.id}'">Read Now</button></div></div>`;
}

async function toggleFavorite(bookId){
  if(!checkAuth()){showToast('Login first','error');return}
  try{await api.post('/api/favorites',{book_id:bookId});showToast('Added to favorites','success');document.querySelectorAll(`.fav-btn[data-book-id="${bookId}"]`).forEach(b=>b.textContent='❤️')}catch(e){
    if(e.status===409){try{await api.delete(`/api/favorites/${bookId}`);showToast('Removed from favorites','info');document.querySelectorAll(`.fav-btn[data-book-id="${bookId}"]`).forEach(b=>b.textContent='🤍')}catch{showToast('Failed','error')}}else showToast('Failed','error')
  }
}

async function toggleBookmark(bookId){
  if(!checkAuth()){showToast('Login first','error');return}
  try{await api.post('/api/bookmarks',{book_id:bookId,page_number:1});showToast('Bookmarked','success');document.querySelectorAll(`.bm-btn[data-book-id="${bookId}"]`).forEach(b=>b.textContent='🔖')}catch(e){
    if(e.status===409){try{await api.delete(`/api/bookmarks/${bookId}`);showToast('Bookmark removed','info');document.querySelectorAll(`.bm-btn[data-book-id="${bookId}"]`).forEach(b=>b.textContent='📑')}catch{showToast('Failed','error')}}else showToast('Failed','error')
  }
}

function showLoadingState(c){c.innerHTML='<div class="loading-spinner"><div class="spinner"></div></div>'}
function showEmptyState(c,m){c.innerHTML=`<div class="empty-state"><div class="empty-icon">📚</div><p>${m||'Nothing here yet'}</p></div>`}
function showErrorState(c){c.innerHTML='<div class="error-state"><div class="error-icon">⚠️</div><p>Something went wrong. Try again.</p></div>'}

function renderPagination(totalPages,currentPage,cb){
  const el=document.getElementById('pagination');if(!el)return;
  if(totalPages<=1){el.innerHTML='';return}
  let h='<div class="pg-scroll">';
  h+=`<button class="pg-btn pg-prev${currentPage===1?' disabled':''}" ${currentPage===1?'disabled':''}>‹</button>`;
  for(let i=1;i<=totalPages;i++){
    h+=`<button class="pg-btn${i===currentPage?' active':''}" data-page="${i}">${i}</button>`;
  }
  h+=`<button class="pg-btn pg-next${currentPage===totalPages?' disabled':''}" ${currentPage===totalPages?'disabled':''}>›</button>`;
  h+='</div>';
  el.innerHTML=h;
  const scrollContainer=el.querySelector('.pg-scroll');
  const activeBtn=el.querySelector('.pg-btn.active');
  if(activeBtn&&scrollContainer){
    const containerWidth=scrollContainer.clientWidth;
    const btnLeft=activeBtn.offsetLeft;
    const btnWidth=activeBtn.offsetWidth;
    scrollContainer.scrollTo({left:btnLeft-containerWidth/2+btnWidth/2,behavior:'smooth'});
  }
  el.querySelectorAll('.pg-btn[data-page]').forEach(b=>b.addEventListener('click',()=>{const pg=parseInt(b.dataset.page);if(pg>=1&&pg<=totalPages)cb(pg)}));
  const prevBtn=el.querySelector('.pg-prev');
  const nextBtn=el.querySelector('.pg-next');
  if(prevBtn)prevBtn.addEventListener('click',()=>{if(currentPage>1)cb(currentPage-1)});
  if(nextBtn)nextBtn.addEventListener('click',()=>{if(currentPage<totalPages)cb(currentPage+1)});
}

let nfHeroBooks=[],nfHeroIndex=0,nfHeroInterval=null;

function initHomePage(){
  initNfNavbarScroll();
  loadNfHero();
  loadNfRow('trendingSlider','/api/books?per_page=15&sort_by=rating&sort_order=desc');
  loadNfRow('newArrivalsSlider','/api/books?per_page=15&sort_by=created_at&sort_order=desc');
  loadNfRow('topRatedSlider','/api/books?per_page=15&sort_by=rating&sort_order=desc');
  loadNfCategoryRows();
  if(checkAuth()){document.getElementById('continueRow').style.display='';loadNfContinueReading()}
}

function initNfNavbarScroll(){
  const nav=document.getElementById('mainNavbar');if(!nav)return;
  const check=()=>{if(window.scrollY>60){nav.classList.remove('nf-transparent');nav.classList.add('nf-solid')}else{nav.classList.add('nf-transparent');nav.classList.remove('nf-solid')}};
  check();window.addEventListener('scroll',check,{passive:true});
}

async function loadNfHero(){
  try{
    const d=await api.get('/api/books?per_page=8&sort_by=rating&sort_order=desc');
    nfHeroBooks=(d.items||d.books||[]).slice(0,8);
    if(!nfHeroBooks.length)return;
    renderNfHero(nfHeroBooks[0]);
    if(nfHeroBooks.length>1){nfHeroInterval=setInterval(()=>{nfHeroIndex=(nfHeroIndex+1)%nfHeroBooks.length;renderNfHero(nfHeroBooks[nfHeroIndex])},7000)}
  }catch(e){console.error('Hero load failed:',e)}
}

function renderNfHero(book){
  const bg=document.getElementById('nfHeroBg'),title=document.getElementById('nfHeroTitle'),desc=document.getElementById('nfHeroDesc'),meta=document.getElementById('nfHeroMeta'),readBtn=document.getElementById('nfHeroReadBtn'),infoBtn=document.getElementById('nfHeroInfoBtn');
  if(!bg||!title)return;
  const cover=book.cover_image_url&&book.cover_image_url.startsWith('http')?book.cover_image_url:generateBookCover(book);
  bg.style.backgroundImage=`url(${cover})`;
  bg.style.opacity='1';
  title.textContent=book.title;
  desc.textContent=book.description||'Discover your next favorite read.';
  const stars='★'.repeat(Math.round(book.rating||0))+'☆'.repeat(5-Math.round(book.rating||0));
  meta.innerHTML=`<span class="nf-match">${Math.round((book.rating||0)*20)}% Match</span><span>${stars}</span><span>${book.total_pages||0} pages</span><span class="nf-rating-badge">${book.category_name||'Book'}</span>`;
  readBtn.onclick=()=>window.location.href=`reader.html?id=${book.id}`;
  infoBtn.onclick=()=>window.location.href=`book-details.html?id=${book.id}`;
}

function renderNfCard(book){
  const cover=book.cover_image_url&&book.cover_image_url.startsWith('http')?book.cover_image_url:generateBookCover(book);
  const stars='★'.repeat(Math.round(book.rating||0))+'☆'.repeat(5-Math.round(book.rating||0));
  return`<div class="nf-card" onclick="window.location.href='book-details.html?id=${book.id}'"><div class="nf-card-img"><img src="${cover}" alt="${book.title}" loading="lazy"><div class="nf-card-overlay"><button class="nf-card-play" onclick="event.stopPropagation();window.location.href='reader.html?id=${book.id}'">▶</button><div class="nf-card-info"><h3>${book.title}</h3><p>${book.author}</p><div class="nf-card-rating">${stars} ${(book.rating||0).toFixed(1)}</div><span class="nf-card-genre">${book.category_name||''}</span></div></div></div></div>`;
}

async function loadNfRow(sliderId,endpoint){
  const slider=document.getElementById(sliderId);if(!slider)return;
  try{const d=await api.get(endpoint),books=d.items||d.books||[];
    if(books.length)slider.innerHTML=books.map(b=>renderNfCard(b)).join('');else slider.innerHTML='<p style="color:var(--text3);padding:20px;">No books found</p>'}catch{slider.innerHTML='<p style="color:var(--text3);padding:20px;">Failed to load</p>'}
}

async function loadNfCategoryRows(){
  const container=document.getElementById('nfCategoryRows');if(!container)return;
  try{
    const cats=await api.get('/api/categories');
    const topCats=cats.slice(0,6);
    topCats.forEach(cat=>{
      const rowId=`catSlider_${cat.id}`;
      container.innerHTML+=`<section class="nf-row"><div class="nf-row-header"><h2 class="nf-row-title">${cat.name}</h2><a href="library.html?category=${encodeURIComponent(cat.name)}" class="nf-row-see-all">See All →</a></div><div class="nf-row-wrap"><button class="nf-arrow nf-arrow-left" onclick="scrollNfRow('${rowId}',-1)">‹</button><div class="nf-row-slider" id="${rowId}"><div class="nf-row-loading"><div class="nf-skel-card"></div><div class="nf-skel-card"></div><div class="nf-skel-card"></div><div class="nf-skel-card"></div><div class="nf-skel-card"></div></div></div><button class="nf-arrow nf-arrow-right" onclick="scrollNfRow('${rowId}',1)">›</button></div></section>`;
    });
    topCats.forEach(async cat=>{
      try{const d=await api.get(`/api/books?category=${encodeURIComponent(cat.name)}&per_page=15`),slider=document.getElementById(`catSlider_${cat.id}`);
        if(slider&&d.items&&d.items.length)slider.innerHTML=d.items.map(b=>renderNfCard(b)).join('');else if(slider)slider.innerHTML='<p style="color:var(--text3);padding:20px;">No books</p>'}catch{}
    });
  }catch{}
}

async function loadNfContinueReading(){
  const el=document.getElementById('continueSlider'),row=document.getElementById('continueRow');if(!el||!row)return;
  try{const d=await api.get('/api/progress/continue-reading');
    if(d.length){el.innerHTML=d.map(b=>renderNfCard({id:b.book_id,title:b.book_title,author:b.book_author,cover_image_url:b.book_cover,rating:0,total_pages:0,category_name:''})).join('')}else row.style.display='none'}catch{row.style.display='none'}
}

function scrollNfRow(sliderId,dir){
  const slider=document.getElementById(sliderId);if(!slider)return;
  const cardW=slider.querySelector('.nf-card')?.offsetWidth||200;
  slider.scrollBy({left:dir*(cardW*3),behavior:'smooth'});
}

let libraryState={page:1,loading:false,hasMore:true,search:'',category:'',sort:'created_at',order:'desc',totalPages:1};

function initLibraryPage(){
  libraryState={page:1,loading:false,hasMore:true,search:'',category:'',sort:'created_at',order:'desc',totalPages:1};
  const grid=document.getElementById('booksGrid');if(grid)grid.innerHTML='';
  loadBooks();
  const si=document.getElementById('searchInput');if(si)si.addEventListener('input',debounce(()=>{libraryState.page=1;const g=document.getElementById('booksGrid');if(g)g.innerHTML='';loadBooks()},400));
  ['categoryFilter','sortBy','sortOrder'].forEach(id=>{const el=document.getElementById(id);if(el)el.addEventListener('change',()=>{libraryState.page=1;const g=document.getElementById('booksGrid');if(g)g.innerHTML='';loadBooks()})});
  document.getElementById('retryBtn')?.addEventListener('click',()=>{libraryState.page=1;loadBooks()});
  loadCategories();
}


async function loadCategories(){
  try{const c=await api.get('/api/categories'),s=document.getElementById('categoryFilter');
    if(s&&c.length){const opts=s.querySelectorAll('option');const existing=new Set(Array.from(opts).map(o=>o.value));c.forEach(x=>{if(!existing.has(x.name)){const o=document.createElement('option');o.value=x.name;o.textContent=x.name;s.appendChild(o)}})}}catch{}
}

async function loadBooks(page){
  if(libraryState.loading)return;
  const grid=document.getElementById('booksGrid'),sk=document.getElementById('loadingSkeleton'),em=document.getElementById('emptyState'),er=document.getElementById('errorState');
  if(!grid)return;
  if(page)libraryState.page=page;
  const isInitial=libraryState.page===1;
  libraryState.loading=true;
  if(sk)sk.style.display=isInitial?'grid':'none';
  if(isInitial&&em)em.style.display='none';
  if(isInitial&&er)er.style.display='none';
  const search=document.getElementById('searchInput')?.value||'',cat=document.getElementById('categoryFilter')?.value||'',sort=document.getElementById('sortBy')?.value||'created_at',order=document.getElementById('sortOrder')?.value||'desc';
  libraryState.search=search;libraryState.category=cat;libraryState.sort=sort;libraryState.order=order;
  let ep=`/api/books?page=${libraryState.page}&per_page=12&sort_by=${sort}&sort_order=${order}`;
  if(search)ep+=`&search=${encodeURIComponent(search)}`;if(cat)ep+=`&category=${encodeURIComponent(cat)}`;
  try{const d=await api.get(ep);if(sk)sk.style.display='none';
    if(d.items&&d.items.length>0){
      grid.innerHTML=d.items.map(b=>renderBookCard(b)).join('');
      grid.style.display='';
      libraryState.totalPages=d.total_pages||1;
      renderPagination(d.total_pages,libraryState.page,(p)=>loadBooks(p));
    }else{grid.style.display='none';if(em)em.style.display='';libraryState.totalPages=1;renderPagination(0,0,()=>{})}
  }catch{if(sk)sk.style.display='none';grid.style.display='none';if(er)er.style.display='';renderPagination(0,0,()=>{})}
  libraryState.loading=false;
}

function initBookDetailPage(){
  const id=new URLSearchParams(window.location.search).get('id');if(!id){window.location.href='library.html';return}
  loadBookDetail(id);loadBookReviews(id);
  if(checkAuth()){document.getElementById('reviewForm').style.display='';initReviewForm(id)}
}

async function loadBookDetail(bookId){
  const el=document.getElementById('bookDetail');if(!el)return;showLoadingState(el);
  try{const b=await api.get(`/api/books/${bookId}`),stars='★'.repeat(Math.round(b.rating||0))+'☆'.repeat(5-Math.round(b.rating||0));
    const cover=b.cover_image_url&&b.cover_image_url.startsWith('http')?b.cover_image_url:generateBookCover(b);
    el.innerHTML=`<div class="nf-detail-hero" style="position:relative;min-height:70vh;display:flex;align-items:flex-end;padding:80px 0 60px;overflow:hidden;"><div style="position:absolute;inset:0;background:url(${cover}) center/cover no-repeat;filter:blur(20px) brightness(.4);transform:scale(1.1);"></div><div style="position:absolute;inset:0;background:linear-gradient(to top,var(--bg) 5%,transparent 50%,rgba(0,0,0,.6) 100%);"></div><div style="position:relative;z-index:2;width:100%;"><div class="container" style="display:grid;grid-template-columns:280px 1fr;gap:48px;align-items:end;"><div style="border-radius:8px;overflow:hidden;box-shadow:0 8px 40px rgba(0,0,0,.5);aspect-ratio:2/3;"><img src="${cover}" alt="${b.title}" style="width:100%;height:100%;object-fit:cover;"></div><div><span style="display:inline-block;padding:4px 12px;background:rgba(229,9,20,.15);color:var(--accent);font-size:.75rem;font-weight:700;border-radius:4px;margin-bottom:12px;border:1px solid rgba(229,9,20,.25);">${b.category_name||'Book'}</span><h1 style="font-size:2.8rem;font-weight:900;line-height:1.1;margin-bottom:8px;">${b.title}</h1><p style="font-size:1.1rem;color:var(--text2);margin-bottom:16px;">by ${b.author}</p><div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;font-size:.95rem;"><span style="color:var(--star);">${stars}</span><span style="color:var(--text2);">${(b.rating||0).toFixed(1)}</span><span style="color:var(--text3);">·</span><span style="color:var(--text2);">${b.total_pages} pages</span><span style="color:var(--text3);">·</span><span style="color:var(--text2);">${b.estimated_reading_time||0} min read</span></div>${b.price>0?`<p style="color:var(--accent);font-size:1.3rem;font-weight:700;margin-bottom:8px;">$${b.price.toFixed(2)}</p>`:'<p style="color:var(--ok);font-size:1.1rem;font-weight:700;margin-bottom:8px;">Free</p>'}<p style="color:var(--text2);line-height:1.7;margin-bottom:24px;max-width:600px;">${b.description||''}</p><div style="display:flex;gap:12px;flex-wrap:wrap;"><button class="nf-btn-read" onclick="window.location.href='reader.html?id=${b.id}'">▶ Read Now</button><button class="nf-btn-info" id="favorite-detail-btn" data-book-id="${b.id}">${b.is_favorited?'❤️ Favorited':'🤍 Favorite'}</button><button class="nf-btn-info" id="bookmark-detail-btn" data-book-id="${b.id}">${b.is_bookmarked?'🔖 Bookmarked':'📑 Bookmark'}</button>${b.price>0?`<button class="add-to-cart-btn${b.is_purchased?' added':''}" onclick="addToCart(${b.id}).then(()=>loadBookDetail('${bookId}'))" style="padding:10px 20px;font-size:.9rem;">${b.is_purchased?'✅ Owned':'🛒 Add to Cart — $'+b.price.toFixed(2)}</button>`:''}</div></div></div></div></div>`;
    document.getElementById('favorite-detail-btn')?.addEventListener('click',()=>toggleFavorite(b.id).then(()=>loadBookDetail(bookId)));
    document.getElementById('bookmark-detail-btn')?.addEventListener('click',()=>toggleBookmark(b.id).then(()=>loadBookDetail(bookId)));
    if(checkAuth())try{await api.post('/api/history',{book_id:b.id})}catch{}}catch{showErrorState(el)}
}

async function loadBookReviews(bookId){
  const el=document.getElementById('reviewsList'),sec=document.getElementById('reviewsSection');if(!el)return;if(sec)sec.style.display='';
  try{const r=await api.get(`/api/books/${bookId}/reviews`);
    if(r.length)el.innerHTML=r.map(x=>`<div class="review-card"><div class="review-header"><strong>${x.user_name}</strong><span class="stars">${'★'.repeat(x.rating)}${'☆'.repeat(5-x.rating)}</span><span class="text-muted">${formatDate(x.created_at)}</span></div><p>${x.review_text||''}</p></div>`).join('');
    else el.innerHTML='<p class="text-muted">No reviews yet. Be the first!</p>'}catch{el.innerHTML='<p class="text-muted">Could not load reviews.</p>'}
}

function initReviewForm(bookId){
  const form=document.getElementById('reviewForm');if(!form)return;let sr=0;
  const stars=form.querySelectorAll('.star');
  stars.forEach(s=>{s.addEventListener('click',()=>{sr=parseInt(s.dataset.rating);stars.forEach(x=>x.classList.toggle('active',parseInt(x.dataset.rating)<=sr))});s.addEventListener('mouseenter',()=>{const v=parseInt(s.dataset.rating);stars.forEach(x=>x.classList.toggle('active',parseInt(x.dataset.rating)<=v))})});
  form.querySelector('.star-rating')?.addEventListener('mouseleave',()=>stars.forEach(s=>s.classList.toggle('active',parseInt(s.dataset.rating)<=sr)));
  document.getElementById('submitReview')?.addEventListener('click',async()=>{
    const t=document.getElementById('reviewText').value.trim();if(!sr){showToast('Select a rating','error');return}
    try{await api.post(`/api/books/${bookId}/reviews`,{rating:sr,review_text:t});showToast('Review submitted!','success');loadBookReviews(bookId);document.getElementById('reviewText').value='';sr=0;stars.forEach(s=>s.classList.remove('active'))}catch(e){showToast(e.data?.detail||'Failed','error')}
  });
}

function initReaderPage(){
  const id=new URLSearchParams(window.location.search).get('id');if(!id){window.location.href='library.html';return}
  readerState.bookId=id;loadReaderSettings();loadBookForReading(id);
  document.getElementById('prevPage')?.addEventListener('click',prevPage);
  document.getElementById('nextPage')?.addEventListener('click',nextPage);
  document.getElementById('readerBookmark')?.addEventListener('click',bookmarkCurrentPage);
  document.getElementById('readerHighlight')?.addEventListener('click',highlightSelection);
  document.getElementById('readerNote')?.addEventListener('click',addNote);
  document.getElementById('readerFullscreen')?.addEventListener('click',toggleFullscreen);
  document.getElementById('readerThemeBtn')?.addEventListener('click',toggleReaderTheme);
  if(localStorage.getItem('readerTheme')==='light'){document.getElementById('readerMain')?.classList.add('reader-light');const b=document.getElementById('readerThemeBtn');if(b)b.textContent='☀️ Light'}
  document.getElementById('zoomIn')?.addEventListener('click',()=>{readerState.fontSize=Math.min(28,parseInt(readerState.fontSize)+2);applyReaderSettings();saveReaderSettings();showToast('Zoom: '+readerState.fontSize+'px','info')});
  document.getElementById('zoomOut')?.addEventListener('click',()=>{readerState.fontSize=Math.max(12,parseInt(readerState.fontSize)-2);applyReaderSettings();saveReaderSettings();showToast('Zoom: '+readerState.fontSize+'px','info')});
  document.addEventListener('keydown',handleReaderKeyboard);startReadingTimer();
}

async function loadBookForReading(bookId){
  const el=document.getElementById('readerPage');
  if(el)el.innerHTML='<div class="reader-loading"><div class="spinner"></div><p style="color:var(--text2)">Loading book...</p></div>';
  try{const b=await api.get(`/api/books/${bookId}`);
    document.getElementById('readerBookTitle').textContent=b.title;document.getElementById('readerBookAuthor').textContent=b.author;
    readerState.content=b.content||'';readerState.chapters=b.chapters||[];renderChaptersList();
    readerState.totalPages=Math.max(1,Math.ceil(readerState.content.length/2000));
    const sp=await api.get(`/api/progress/${bookId}`).catch(()=>null);if(sp&&sp.last_page_read)readerState.currentPage=sp.last_page_read;
    if(!readerState.content||readerState.content.trim().length===0){
      if(el)el.innerHTML='<div style="text-align:center;padding:60px 20px;"><h2 style="margin-bottom:12px;color:var(--text);">No content available</h2><p style="color:var(--text2);">This book does not have readable content yet.</p><button class="btn btn-primary" style="margin-top:20px;" onclick="history.back()">Go Back</button></div>';
      return;
    }
    renderReaderPage();if(checkAuth())try{await api.post('/api/history',{book_id:bookId})}catch{}}catch(e){
      console.error('Failed to load book:',e);
      if(el)el.innerHTML='<div style="text-align:center;padding:60px 20px;"><h2 style="margin-bottom:12px;color:var(--text);">Failed to load book</h2><p style="color:var(--text2);">The book could not be loaded. Please try again.</p><button class="btn btn-primary" style="margin-top:20px;" onclick="history.back()">Go Back</button></div>';
      showToast('Failed to load book','error');
    }
}

function renderChaptersList(){
  const el=document.getElementById('chaptersList');if(!el||!readerState.chapters.length){if(el)el.innerHTML='<p class="text-muted" style="font-size:0.8rem;">No chapters found</p>';return}
  el.innerHTML=readerState.chapters.map((ch,i)=>`<button class="chapter-link" onclick="goToChapter(${i})" style="display:block;width:100%;text-align:left;padding:.5rem .75rem;background:none;border:none;border-left:2px solid transparent;color:var(--text2);cursor:pointer;font-size:.8rem;transition:all .2s;" onmouseover="this.style.borderColor='var(--accent)';this.style.color='var(--accent)'" onmouseout="this.style.borderColor='transparent';this.style.color='var(--text2)'">${ch.title}</button>`).join('');
}

function goToChapter(i){const ch=readerState.chapters[i];if(!ch)return;readerState.currentPage=ch.page;renderReaderPage()}

function highlightSelection(){
  const sel=window.getSelection(),text=sel.toString().trim();
  if(!text){showToast('Select text to highlight','info');return}
  if(!checkAuth()){showToast('Login first','error');return}
  if(sel.rangeCount>0){const r=sel.getRangeAt(0),s=document.createElement('span');s.style.background='rgba(255,235,59,0.4)';s.style.borderRadius='2px';s.style.padding='1px 0';try{r.surroundContents(s)}catch{}}
  api.post('/api/highlights',{book_id:parseInt(readerState.bookId),selected_text:text,page_number:readerState.currentPage}).then(()=>showToast('Highlighted!','success')).catch(()=>showToast('Saved locally','info'));
  sel.removeAllRanges();
}

async function loadPageHighlights(){
  if(!checkAuth()||!readerState.bookId)return;
  try{const h=await api.get(`/api/highlights?book_id=${readerState.bookId}&page=${readerState.currentPage}`),el=document.getElementById('readerPage');
    if(!el||!h.length)return;h.forEach(x=>{
      if(x.note==='note'){const d=document.createElement('div');d.style.cssText='background:#e8f5e9;border-left:4px solid #4caf50;padding:.75rem 1rem;margin:1rem 0;border-radius:0 var(--r) var(--r) 0;font-size:.9rem;';d.innerHTML=`<strong style="color:#2e7d32;">📝 Note:</strong> ${x.selected_text}`;el.appendChild(d)}
      else if(el.innerHTML.includes(x.selected_text))el.innerHTML=el.innerHTML.replace(x.selected_text,`<span style="background:${x.color||'rgba(255,235,59,0.4)'};border-radius:2px;padding:1px 0;">${x.selected_text}</span>`)
    })}catch{}
}

async function addNote(){
  if(!checkAuth()||!readerState.bookId){showToast('Login to add notes','error');return}
  const sel=window.getSelection(),st=sel?sel.toString().trim():'',modal=document.getElementById('modalContent'),overlay=document.getElementById('modalOverlay');
  if(!modal||!overlay)return;
  modal.innerHTML=`<h3 style="margin-bottom:1rem;">Add Note</h3>${st?`<p style="font-size:.85rem;color:var(--text3);margin-bottom:.75rem;font-style:italic;">"${st.substring(0,100)}${st.length>100?'...':''}"</p>`:''}<textarea id="noteText" class="form-input" rows="4" placeholder="Write your note here..." style="width:100%;resize:vertical;margin-bottom:1rem;">${st}</textarea><div style="display:flex;gap:.5rem;justify-content:flex-end;"><button class="btn btn-outline" onclick="hideModal()">Cancel</button><button class="btn btn-primary" onclick="saveNote()">Save Note</button></div>`;
  overlay.style.display='flex';overlay.classList.add('show');
}

async function saveNote(){
  const text=document.getElementById('noteText')?.value?.trim();if(!text){showToast('Write something','error');return}
  try{await api.post('/api/highlights',{book_id:parseInt(readerState.bookId),page_number:readerState.currentPage,selected_text:text,color:'#e8f5e9',note:'note'});hideModal();showToast('Note saved!','success')}catch(e){showToast(e.data?.detail||'Failed','error')}
}

function renderReaderPage(){
  const el=document.getElementById('readerPage');if(!el)return;
  const start=(readerState.currentPage-1)*2000;
  const pageContent=readerState.content.substring(start,start+2000);
  if(!pageContent.trim()){
    el.innerHTML='<div style="text-align:center;padding:60px 20px;"><h2 style="color:var(--text);margin-bottom:8px;">End of book</h2><p class="text-muted">You have reached the end. Well done!</p></div>';
  }else{
    const paragraphs=pageContent.split('\n').filter(p=>p.trim());
    el.innerHTML=paragraphs.map(p=>`<p>${p.trim()}</p>`).join('');
  }
  loadPageHighlights();
  document.getElementById('pageIndicator').textContent=`Page ${readerState.currentPage} of ${readerState.totalPages}`;
  const pi=document.getElementById('readerPageIndicator');if(pi)pi.textContent=`Page ${readerState.currentPage} of ${readerState.totalPages}`;
  const pct=(readerState.currentPage/readerState.totalPages)*100;
  const pf=document.getElementById('readerProgressFill');if(pf)pf.style.width=`${pct}%`;
  const pt=document.getElementById('readerProgressText');if(pt)pt.textContent=`${Math.round(pct)}%`;
  applyReaderSettings();saveProgress();
  document.getElementById('readerContent')?.scrollTo({top:0,behavior:'smooth'});
}

function prevPage(){if(readerState.currentPage>1){readerState.currentPage--;renderReaderPage()}}
function nextPage(){if(readerState.currentPage<readerState.totalPages){readerState.currentPage++;renderReaderPage()}}
function applyReaderSettings(){
  const p=document.getElementById('readerPage');
  if(p){p.style.fontSize=readerState.fontSize+'px';p.style.lineHeight=readerState.lineHeight;p.style.maxWidth=readerState.readerWidth+'px'}
}
function loadReaderSettings(){const s=localStorage.getItem('readerSettings');if(s){const d=JSON.parse(s);readerState.fontSize=d.fontSize||18;readerState.lineHeight=d.lineHeight||1.8;readerState.readerWidth=d.readerWidth||800;const fs=document.getElementById('fontSizeSlider'),ls=document.getElementById('lineHeightSlider'),ws=document.getElementById('widthSlider');if(fs)fs.value=readerState.fontSize;if(ls)ls.value=readerState.lineHeight*10;if(ws)ws.value=readerState.readerWidth}}
function saveReaderSettings(){localStorage.setItem('readerSettings',JSON.stringify({fontSize:readerState.fontSize,lineHeight:readerState.lineHeight,readerWidth:readerState.readerWidth}))}
async function saveProgress(){if(!checkAuth())return;try{await api.post('/api/progress',{book_id:parseInt(readerState.bookId),last_page_read:readerState.currentPage,percentage_completed:(readerState.currentPage/readerState.totalPages)*100,completed:readerState.currentPage>=readerState.totalPages})}catch{}}

function startReadingTimer(){
  readerStartTime=Date.now();
  readerTimerInterval=setInterval(()=>{const e=Math.floor((Date.now()-readerStartTime)/1000),h=String(Math.floor(e/3600)).padStart(2,'0'),m=String(Math.floor((e%3600)/60)).padStart(2,'0'),s=String(e%60).padStart(2,'0'),el=document.getElementById('sessionTimer');if(el)el.textContent=`${h}:${m}:${s}`},1000);
}

async function bookmarkCurrentPage(){
  if(!checkAuth()){showToast('Login first','error');return}
  try{await api.post('/api/bookmarks',{book_id:parseInt(readerState.bookId),page_number:readerState.currentPage});showToast(`Bookmarked page ${readerState.currentPage}`,'success')}catch(e){e.status===409?showToast('Already bookmarked','info'):showToast('Failed','error')}
}

function toggleFullscreen(){!document.fullscreenElement?document.documentElement.requestFullscreen().catch(()=>{}):document.exitFullscreen()}
function toggleReaderTheme(){const m=document.getElementById('readerMain'),b=document.getElementById('readerThemeBtn');if(m){m.classList.toggle('reader-light');const isL=m.classList.contains('reader-light');if(b)b.textContent=isL?'☀️ Light':'🌙 Dark';localStorage.setItem('readerTheme',isL?'light':'dark')}}
function handleReaderKeyboard(e){if(e.key==='ArrowLeft')prevPage();else if(e.key==='ArrowRight')nextPage();else if(e.key==='f'||e.key==='F')toggleFullscreen();else if(e.key==='b'||e.key==='B')bookmarkCurrentPage()}

let translateOriginalContent='';
let isTranslating=false;

function toggleTranslatePanel(){
  const bar=document.getElementById('readerTranslateBar');
  const content=document.getElementById('readerContent');
  if(bar){
    const isOpen=bar.classList.toggle('open');
    if(content)content.style.paddingBottom=isOpen?'120px':'80px';
  }
}

async function translateCurrentPage(){
  const lang=document.getElementById('translateLang')?.value;
  if(!lang){showToast('Select a language','error');return}
  const el=document.getElementById('readerPage');
  if(!el||isTranslating)return;
  const originalTexts=Array.from(el.querySelectorAll('p')).map(p=>p.textContent);
  if(!translateOriginalContent)translateOriginalContent=originalTexts.join('\n');
  isTranslating=true;
  showToast('Translating...','info');
  try{
    const translated=await Promise.all(originalTexts.map(async(text)=>{
      if(!text.trim())return text;
      const resp=await fetch(`https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=${lang}&dt=t&q=${encodeURIComponent(text)}`);
      if(!resp.ok)return text;
      const data=await resp.json();
      return data[0]?data[0].map(s=>s[0]).join(''):text;
    }));
    el.innerHTML=translated.filter(t=>t.trim()).map(t=>`<p>${t}</p>`).join('');
    showToast('Translated!','success');
  }catch(e){showToast('Translation failed. Check your internet.','error')}
  isTranslating=false;
}

async function translateEntireBook(){
  const lang=document.getElementById('translateLang')?.value;
  if(!lang){showToast('Select a language','error');return}
  if(isTranslating)return;
  isTranslating=true;
  showToast('Translating entire book... This may take a while.','info');
  try{
    const paragraphs=readerState.content.split('\n').filter(p=>p.trim());
    const batchSize=10;
    const translated=[];
    for(let i=0;i<paragraphs.length;i+=batchSize){
      const batch=paragraphs.slice(i,i+batchSize);
      const results=await Promise.all(batch.map(async(text)=>{
        try{
          const resp=await fetch(`https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=${lang}&dt=t&q=${encodeURIComponent(text)}`);
          if(!resp.ok)return text;
          const data=await resp.json();
          return data[0]?data[0].map(s=>s[0]).join(''):text;
        }catch{return text}
      }));
      translated.push(...results);
    }
    readerState.content=translated.join('\n');
    readerState.totalPages=Math.max(1,Math.ceil(readerState.content.length/2000));
    readerState.currentPage=1;
    renderReaderPage();
    showToast('Entire book translated!','success');
  }catch(e){showToast('Translation failed','error')}
  isTranslating=false;
}

function initBookmarksPage(){loadBookmarks()}
async function loadBookmarks(){
  const el=document.getElementById('bookmarksList'),em=document.getElementById('emptyState');if(!el)return;showLoadingState(el);
  try{const d=await api.get('/api/bookmarks');
    if(d.length){el.innerHTML=d.map(bm=>`<div class="bookmark-item"><div class="bookmark-cover">${bm.book_cover?`<img src="${bm.book_cover}" alt="">`:''}</div><div class="bookmark-info"><h3>${bm.book_title}</h3><p class="text-muted">Page ${bm.page_number}</p><p class="text-muted">${formatDate(bm.created_at)}</p></div><div class="bookmark-actions"><button class="btn btn-sm btn-primary" onclick="window.location.href='reader.html?id=${bm.book_id}'">Read</button><button class="btn btn-sm btn-outline" onclick="window.location.href='book-details.html?id=${bm.book_id}'">Details</button><button class="btn btn-sm btn-outline" onclick="removeBookmark(${bm.book_id})">Remove</button></div></div>`).join('');if(em)em.style.display='none'}else{el.style.display='none';if(em)em.style.display=''}}catch{showErrorState(el)}
}
async function removeBookmark(bookId){try{await api.delete(`/api/bookmarks/${bookId}`);showToast('Bookmark removed','info');loadBookmarks()}catch{showToast('Failed','error')}}

function initFavoritesPage(){loadFavorites()}
async function loadFavorites(){
  const el=document.getElementById('favoritesList'),em=document.getElementById('emptyState');if(!el)return;showLoadingState(el);
  try{const d=await api.get('/api/favorites');
    if(d.length){el.innerHTML=d.map(f=>renderBookCard({id:f.book_id,title:f.book_title,author:f.book_author,cover_image_url:f.book_cover,rating:0,category_name:'',is_favorited:true})).join('');if(em)em.style.display='none'}else{el.style.display='none';if(em)em.style.display=''}}catch{showErrorState(el)}
}

function initHistoryPage(){loadHistory()}
async function loadHistory(){
  const el=document.getElementById('historyList'),em=document.getElementById('emptyState');if(!el)return;showLoadingState(el);
  try{const d=await api.get('/api/history');
    if(d.length){el.innerHTML=d.map(h=>`<div class="history-item"><div class="history-cover">${h.book_cover?`<img src="${h.book_cover}" alt="">`:''}</div><div class="history-info"><h3>${h.book_title}</h3><p class="text-muted">${h.book_author}</p><p class="text-muted">Last read: ${formatDate(h.last_read_at)}</p>${h.completed?'<span class="badge badge-success">Completed</span>':''}</div><button class="btn btn-sm btn-primary" onclick="window.location.href='reader.html?id=${h.book_id}'">Continue</button></div>`).join('');if(em)em.style.display='none'}else{el.style.display='none';if(em)em.style.display=''}}catch{showErrorState(el)}
}

function initStatisticsPage(){loadStatistics();loadGoals();loadAchievements();loadReadingTimeline();document.getElementById('saveMonthlyGoal')?.addEventListener('click',()=>saveGoal('monthly'));document.getElementById('saveYearlyGoal')?.addEventListener('click',()=>saveGoal('yearly'))}

async function loadStatistics(){
  try{const s=await api.get('/api/statistics');
    [['statBooksStarted','books_started'],['statBooksCompleted','total_books_read'],['statPagesRead','total_pages_read'],['statReviews','total_reviews'],['statStreak','reading_streak'],['statBookmarks','total_bookmarks'],['statFavorites','total_favorites']].forEach(([id,k])=>{const el=document.getElementById(id);if(el)el.textContent=s[k]||0});
    const rt=document.getElementById('statReadingTime');if(rt)rt.textContent=formatTime(s.total_reading_time)}catch{showToast('Failed to load statistics','error')}
  try{const d=await api.get('/api/statistics/reading');renderReadingChart(d.daily_stats||[])}catch{}
}

async function loadGoals(){
  try{const goals=await api.get('/api/goals');goals.forEach(g=>{
    if(g.goal_type==='monthly'||g.goal_type==='yearly'){
      const tgt=document.getElementById(g.goal_type+'GoalTarget'),prog=document.getElementById(g.goal_type+'GoalProgress');
      if(tgt)tgt.value=g.target_books;
      if(prog){const pct=g.target_books>0?Math.min(100,Math.round((g.completed_books/g.target_books)*100)):0;
        prog.innerHTML=`<div class="progress-bar" style="height:8px;background:var(--bg-tertiary);border-radius:9999px;overflow:hidden;"><div class="progress-fill" style="width:${pct}%;background:${g.goal_type==='monthly'?'var(--accent)':'var(--ok)'};height:100%;border-radius:9999px;"></div></div><p style="font-size:.875rem;color:var(--text3);margin-top:.5rem;">${g.completed_books} / ${g.target_books} books (${pct}%)</p>`}}})}catch{}
}

async function saveGoal(type){
  const tgt=parseInt(document.getElementById(type+'GoalTarget').value);if(!tgt||tgt<1){showToast('Enter a valid target','error');return}
  try{await api.post('/api/goals',{goal_type:type,target_books:tgt});showToast(`${type==='monthly'?'Monthly':'Yearly'} goal saved!`,'success');loadGoals()}catch(e){showToast(e.data?.detail||'Failed','error')}
}

async function loadAchievements(){
  const el=document.getElementById('achievementsList');if(!el)return;
  try{const a=await api.get('/api/achievements');
    el.innerHTML=a.map(x=>`<div class="stat-card" style="text-align:center;${x.earned?'':'opacity:.4;filter:grayscale(1);'}"><div style="font-size:2rem;margin-bottom:.5rem;">${x.icon||'🏅'}</div><div style="font-weight:700;font-size:.9rem;margin-bottom:.25rem;">${x.name}</div><div style="font-size:.75rem;color:var(--text3);">${x.description}</div>${x.earned?'<div style="margin-top:.5rem;"><span class="badge badge-success">Earned</span></div>':''}</div>`).join('')}catch{}
}

async function loadReadingTimeline(){
  const el=document.getElementById('readingTimeline');if(!el)return;
  try{const h=await api.get('/api/history');
    if(!h.length){el.innerHTML='<p class="text-muted" style="text-align:center;padding:2rem;">No reading history yet</p>';return}
    el.innerHTML=h.slice(0,10).map(x=>`<div style="display:flex;align-items:center;gap:1rem;padding:1rem;border-left:3px solid var(--accent);margin-bottom:.75rem;background:var(--bg-card);border-radius:0 var(--r) var(--r) 0;"><div style="flex-shrink:0;width:48px;height:48px;background:var(--accent-glow);border-radius:var(--r);display:flex;align-items:center;justify-content:center;font-size:1.25rem;">📖</div><div style="flex:1;"><div style="font-weight:600;">${x.book_title||'Unknown Book'}</div><div style="font-size:.8125rem;color:var(--text3);">${formatDate(x.last_read_at)} ${x.completed?'· <span style="color:var(--ok);">Completed</span>':''}</div></div></div>`).join('')}catch{}
}

function renderReadingChart(daily){
  const canvas=document.getElementById('readingChart');if(!canvas||!daily.length)return;
  const ctx=canvas.getContext('2d'),w=canvas.width=canvas.parentElement.clientWidth,h=canvas.height=300,mx=Math.max(...daily.map(d=>d.pages),1),bw=(w-60)/daily.length;
  ctx.clearRect(0,0,w,h);ctx.fillStyle='#8b5cf6';
  daily.forEach((d,i)=>{const bh=(d.pages/mx)*(h-60),x=40+i*bw,y=h-30-bh;
    ctx.fillRect(x+2,y,bw-4,bh);ctx.fillStyle='#94a3b8';ctx.font='10px sans-serif';ctx.textAlign='center';
    ctx.fillText(d.date?.slice(5)||'',x+bw/2,h-10);ctx.fillText(d.pages,x+bw/2,y-5);ctx.fillStyle='#8b5cf6'});
}

function initProfilePage(){
  loadProfile();
  document.getElementById('profileForm')?.addEventListener('submit',updateProfile);
  document.getElementById('passwordForm')?.addEventListener('submit',changePassword);
  const dropZone=document.getElementById('avatarDropZone');
  const fileInput=document.getElementById('avatarFileInput');
  if(dropZone&&fileInput){
    dropZone.addEventListener('click',()=>fileInput.click());
    dropZone.addEventListener('dragover',e=>{e.preventDefault();dropZone.classList.add('drag-over')});
    dropZone.addEventListener('dragleave',()=>dropZone.classList.remove('drag-over'));
    dropZone.addEventListener('drop',e=>{e.preventDefault();dropZone.classList.remove('drag-over');if(e.dataTransfer.files.length)handleAvatarFile(e.dataTransfer.files[0])});
    fileInput.addEventListener('change',()=>{if(fileInput.files.length)handleAvatarFile(fileInput.files[0])});
  }
  const np=document.getElementById('newPassword');
  if(np)np.addEventListener('input',updatePasswordStrength);
  const cp=document.getElementById('confirmPassword');
  if(cp)cp.addEventListener('input',checkPasswordMatch);
}

async function loadProfile(){
  try{const u=await api.get('/api/users/me');
    document.getElementById('profileName').textContent=u.name;document.getElementById('profileEmail').textContent=u.email;
    document.getElementById('profileRole').textContent=u.role;document.getElementById('profileJoined').textContent='Joined '+formatDate(u.created_at);
    document.getElementById('profileNameInput').value=u.name;document.getElementById('profileEmailInput').value=u.email;
    const at=document.getElementById('avatarText');if(at)at.textContent=u.name?u.name.charAt(0).toUpperCase():'?';
    const apt=document.getElementById('avatarPreviewText');if(apt)apt.textContent=u.name?u.name.charAt(0).toUpperCase():'?';
    if(u.profile_image){
      document.getElementById('profileAvatar').innerHTML=`<img src="${u.profile_image}" style="width:100%;height:100%;object-fit:cover;">`;
      const prev=document.getElementById('avatarPreview');if(prev)prev.innerHTML=`<img src="${u.profile_image}" style="width:100%;height:100%;object-fit:cover;">`;
    }
  }catch{showToast('Failed to load profile','error')}
}

function handleAvatarFile(file){
  if(!file||!file.type.startsWith('image/')){showToast('Please select an image file','error');return}
  const reader=new FileReader();
  reader.onload=async function(e){
    try{
      await api.put('/api/users/me',{profile_image:e.target.result});
      document.getElementById('profileAvatar').innerHTML=`<img src="${e.target.result}" style="width:100%;height:100%;object-fit:cover;">`;
      const prev=document.getElementById('avatarPreview');if(prev)prev.innerHTML=`<img src="${e.target.result}" style="width:100%;height:100%;object-fit:cover;">`;
      showToast('Profile picture updated!','success');
    }catch{showToast('Failed to upload picture','error')}
  };
  reader.readAsDataURL(file);
}

function togglePassword(inputId,btn){
  const input=document.getElementById(inputId);
  if(!input)return;
  if(input.type==='password'){input.type='text';btn.innerHTML='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17.94 17.94A10.07 10.07 0 0112 20c-7 0-11-8-11-8a18.45 18.45 0 015.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0112 4c7 0 11 8 11 8a18.5 18.5 0 01-2.16 3.19"/><line x1="1" y1="1" x2="23" y2="23"/></svg>';}
  else{input.type='password';btn.innerHTML='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>';}
}

function updatePasswordStrength(){
  const pw=document.getElementById('newPassword').value;
  const bar=document.querySelector('#passwordStrength .bar');
  const txt=document.getElementById('passwordStrengthText');
  const el=document.getElementById('passwordStrength');
  if(!pw){el.className='password-strength';txt.textContent='';return}
  let s=0;
  if(pw.length>=6)s++;if(pw.length>=10)s++;if(/[A-Z]/.test(pw)&&/[a-z]/.test(pw))s++;if(/[0-9]/.test(pw))s++;if(/[^A-Za-z0-9]/.test(pw))s++;
  if(s<=2){el.className='password-strength weak';txt.textContent='Weak password';txt.style.color='var(--err)';}
  else if(s<=3){el.className='password-strength medium';txt.textContent='Medium strength';txt.style.color='var(--warn)';}
  else{el.className='password-strength strong';txt.textContent='Strong password';txt.style.color='var(--ok)';}
}

function checkPasswordMatch(){
  const np=document.getElementById('newPassword').value;
  const cp=document.getElementById('confirmPassword');
  if(cp.value&&cp.value!==np){cp.style.borderColor='var(--err)';}
  else if(cp.value){cp.style.borderColor='var(--ok)';}
  else{cp.style.borderColor='var(--border)';}
}

async function updateProfile(e){
  e.preventDefault();try{await api.put('/api/users/me',{name:document.getElementById('profileNameInput').value.trim(),email:document.getElementById('profileEmailInput').value.trim()});currentUserCache=null;showToast('Profile updated!','success');loadProfile()}catch(err){showToast(err.data?.detail||'Failed','error')}
}

async function changePassword(e){
  e.preventDefault();
  const cur=document.getElementById('currentPassword').value,np=document.getElementById('newPassword').value,cf=document.getElementById('confirmPassword').value;
  if(!cur){showToast('Enter current password','error');return}
  if(np.length<6){showToast('Password min 6 chars','error');return}
  if(np!==cf){showToast('Passwords do not match','error');return}
  if(cur===np){showToast('New password must differ from current','error');return}
  const btn=document.getElementById('changePasswordBtn');
  btn.classList.add('btn-loading');btn.disabled=true;
  try{
    await api.put('/api/users/me/password',{current_password:cur,new_password:np});
    showToast('Password changed!','success');
    document.getElementById('currentPassword').value='';document.getElementById('newPassword').value='';document.getElementById('confirmPassword').value='';
    const str=document.getElementById('passwordStrength');if(str)str.className='password-strength';
    const stxt=document.getElementById('passwordStrengthText');if(stxt)stxt.textContent='';
    document.getElementById('confirmPassword').style.borderColor='var(--border)';
  }catch(err){showToast(err.data?.detail||'Failed to change password','error')}
  finally{btn.classList.remove('btn-loading');btn.disabled=false}
}

function initSettingsPage(){
  const saved=localStorage.getItem('theme')||'dark';
  document.querySelectorAll('[data-theme]').forEach(b=>{
    if(b.dataset.theme===saved)b.classList.add('active');
    b.addEventListener('click',()=>{
      localStorage.setItem('theme',b.dataset.theme);
      applyThemeClass(b.dataset.theme);
      updateThemeButton(b.dataset.theme);
      document.querySelectorAll('[data-theme]').forEach(x=>x.classList.remove('active'));
      b.classList.add('active');
    });
  });

  const rs=JSON.parse(localStorage.getItem('readerSettings')||'{}');
  const settingsCfg=[
    {id:'settingFontSize',key:'fontSize',default:18,suffix:'px'},
    {id:'settingLineHeight',key:'lineHeight',default:18,divisor:10,suffix:''},
    {id:'settingWidth',key:'readerWidth',default:800,suffix:'px'}
  ];
  settingsCfg.forEach(s=>{
    const el=document.getElementById(s.id);
    const valEl=document.getElementById(s.id+'Val');
    if(el){
      const val=rs[s.key]||s.default;
      el.value=s.divisor?val*s.divisor:val;
      if(valEl)valEl.textContent=s.divisor?(val+s.suffix):val+s.suffix;
      el.addEventListener('input',()=>{
        const v=parseInt(el.value);
        if(valEl)valEl.textContent=s.divisor?(v/s.divisor)+s.suffix:v+s.suffix;
        updateReaderSetting(s.key,s.divisor?v/s.divisor:v);
      });
    }
  });

  ['settingReduceMotion','settingHighContrast','settingDyslexiaFont'].forEach(id=>{
    const el=document.getElementById(id);
    if(el){
      const key=id.replace('setting','');
      const camelKey=key.charAt(0).toLowerCase()+key.slice(1);
      el.checked=localStorage.getItem(camelKey)==='true';
      el.addEventListener('change',()=>{
        localStorage.setItem(camelKey,el.checked);
        if(id==='settingDyslexiaFont')document.body.classList.toggle('dyslexia-font',el.checked);
      });
      if(el.checked&&id==='settingDyslexiaFont')document.body.classList.add('dyslexia-font');
    }
  });

  ['settingEmailNotifications','settingPushNotifications','settingReadingReminders'].forEach(id=>{
    const el=document.getElementById(id);
    if(el){
      el.checked=localStorage.getItem(id)!=='false';
      el.addEventListener('change',()=>{localStorage.setItem(id,el.checked)});
    }
  });
}
function updateReaderSetting(k,v){const s=JSON.parse(localStorage.getItem('readerSettings')||'{}');s[k]=v;localStorage.setItem('readerSettings',JSON.stringify(s))}

function initAdminPage(){loadAdminStats();showAdminTab('users')}

async function loadAdminStats(){
  const el=document.getElementById('adminStats');if(!el)return;
  try{const s=await api.get('/api/admin/statistics');
    el.innerHTML=`<div class="stat-card"><div class="stat-value">${s.total_users}</div><div class="stat-label">Users</div></div><div class="stat-card"><div class="stat-value">${s.total_books}</div><div class="stat-label">Books</div></div><div class="stat-card"><div class="stat-value">${s.total_readers}</div><div class="stat-label">Active Readers</div></div><div class="stat-card"><div class="stat-value">${s.total_reviews}</div><div class="stat-label">Reviews</div></div><div class="stat-card"><div class="stat-value">${s.total_categories}</div><div class="stat-label">Categories</div></div>`}catch{el.innerHTML='<p class="text-muted">Failed to load stats</p>'}
}

let currentAdminTab='users';
function showAdminTab(tab){
  currentAdminTab=tab;document.querySelectorAll('.admin-stats + div .btn').forEach(b=>b.className=b.textContent.toLowerCase().includes(tab)?'btn btn-primary':'btn btn-outline');
  const el=document.getElementById('adminContent');
  if(tab==='users')loadAdminUsers(el);else if(tab==='books')loadAdminBooks(el);else if(tab==='analytics')loadAdminAnalytics(el);
}

async function loadAdminUsers(el){
  el.innerHTML='<div style="padding:2rem;text-align:center;"><div class="spinner"></div></div>';
  try{const d=await api.get('/api/admin/users');if(!d.users?.length){el.innerHTML='<p class="text-muted" style="text-align:center;">No users</p>';return}
    el.innerHTML=`<div style="overflow-x:auto;"><table class="data-table"><thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Status</th><th>Actions</th></tr></thead><tbody>${d.users.map(u=>`<tr><td><strong>${u.name}</strong></td><td>${u.email}</td><td><select onchange="changeUserRole(${u.id},this.value)" style="background:var(--bg-tertiary);color:var(--text);border:1px solid var(--border);padding:.25rem .5rem;border-radius:var(--r);font-size:.8rem;"><option value="reader" ${u.role==='reader'?'selected':''}>Reader</option><option value="admin" ${u.role==='admin'?'selected':''}>Admin</option></select></td><td><span class="badge ${u.is_active?'badge-success':'badge-danger'}">${u.is_active?'Active':'Inactive'}</span></td><td><button class="btn btn-sm btn-outline" onclick="toggleUserActive(${u.id})">${u.is_active?'Deactivate':'Activate'}</button> <button class="btn btn-sm btn-outline" style="color:var(--err);" onclick="deleteUser(${u.id},'${u.name}')">Delete</button></td></tr>`).join('')}</tbody></table></div>`}catch{el.innerHTML='<p class="text-muted">Failed to load users</p>'}
}

async function changeUserRole(userId,role){try{await api.put(`/api/admin/users/${userId}/role?role=${role}`);showToast('Role updated','success')}catch{showToast('Failed','error')}}
async function toggleUserActive(userId){try{const r=await api.put(`/api/admin/users/${userId}/toggle-active`);showToast(r.message,'success');loadAdminUsers(document.getElementById('adminContent'))}catch{showToast('Failed','error')}}
async function deleteUser(userId,name){if(!confirm(`Delete ${name}?`))return;try{await api.delete(`/api/admin/users/${userId}`);showToast('Deleted','success');loadAdminUsers(document.getElementById('adminContent'))}catch{showToast('Failed','error')}}

async function loadAdminBooks(el){
  el.innerHTML='<div style="padding:2rem;text-align:center;"><div class="spinner"></div></div>';
  try{const d=await api.get('/api/admin/books');if(!d.books?.length){el.innerHTML='<p class="text-muted" style="text-align:center;">No books</p>';return}
    el.innerHTML=`<div style="overflow-x:auto;"><table class="data-table"><thead><tr><th>Title</th><th>Author</th><th>Rating</th><th>Pages</th><th>Status</th><th>Actions</th></tr></thead><tbody>${d.books.map(b=>`<tr><td><strong>${b.title}</strong></td><td>${b.author}</td><td>⭐ ${b.rating?.toFixed(1)||'0.0'}</td><td>${b.total_pages}</td><td><span class="badge ${b.status==='active'?'badge-success':'badge-danger'}">${b.status}</span></td><td><button class="btn btn-sm btn-outline" style="color:var(--err);" onclick="deleteBook(${b.id},'${b.title.replace(/'/g,"\\'")}')">Delete</button></td></tr>`).join('')}</tbody></table></div>`}catch{el.innerHTML='<p class="text-muted">Failed to load books</p>'}
}

async function deleteBook(bookId,title){if(!confirm(`Delete "${title}"?`))return;try{await api.delete(`/api/admin/books/${bookId}`);showToast('Deleted','success');loadAdminBooks(document.getElementById('adminContent'))}catch{showToast('Failed','error')}}

async function loadAdminAnalytics(el){
  el.innerHTML='<div style="padding:2rem;text-align:center;"><div class="spinner"></div></div>';
  try{const a=await api.get('/api/admin/analytics');
    el.innerHTML=`<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:1rem;margin-bottom:1.5rem;"><div class="stat-card"><div class="stat-value">${a.total_sessions}</div><div class="stat-label">Sessions</div></div><div class="stat-card"><div class="stat-value">${Math.floor((a.total_reading_time||0)/3600)}h</div><div class="stat-label">Reading Time</div></div><div class="stat-card"><div class="stat-value">${a.books_completed}</div><div class="stat-label">Completed</div></div><div class="stat-card"><div class="stat-value">${a.average_rating}</div><div class="stat-label">Avg Rating</div></div></div><h3 style="margin-bottom:1rem;">Daily Active Users (7 days)</h3><div style="background:var(--bg-card);border:1px solid var(--border);border-radius:var(--r);padding:1.5rem;">${(a.daily_active_users||[]).map(d=>`<div style="display:flex;justify-content:space-between;padding:.5rem 0;border-bottom:1px solid var(--border);"><span>${d.date||'N/A'}</span><strong>${d.users} users</strong></div>`).join('')||'<p class="text-muted">No data</p>'}</div>`}catch{el.innerHTML='<p class="text-muted">Failed to load analytics</p>'}
}

function initLeaderboardPage(){loadLeaderboard()}

async function loadLeaderboard(){
  const el=document.getElementById('leaderboardList'),em=document.getElementById('emptyState');if(!el)return;showLoadingState(el);
  try{const d=await api.get('/api/statistics/leaderboard');
    if(d.length){const medals=['🥇','🥈','🥉'];
      el.innerHTML=d.map((e,i)=>{const th=Math.floor((e.total_time||0)/3600),tm=Math.floor(((e.total_time||0)%3600)/60);
        return`<div class="leaderboard-item" style="${i<3?'border-left:4px solid var(--accent);':''}"><div style="font-size:1.5rem;width:50px;text-align:center;flex-shrink:0;">${medals[i]||`<span style="color:var(--text3);font-weight:700;">#${e.rank}</span>`}</div><div style="width:48px;height:48px;border-radius:50%;background:var(--accent-glow);display:flex;align-items:center;justify-content:center;font-size:1.2rem;flex-shrink:0;">${e.profile_image?`<img src="${e.profile_image}" style="width:48px;height:48px;border-radius:50%;object-fit:cover;">`:'👤'}</div><div style="flex:1;"><div style="font-weight:700;font-size:1.05rem;">${e.name}</div><div style="font-size:.8rem;color:var(--text3);">${e.total_sessions} sessions · ${th}h ${tm}m reading</div></div></div>`}).join('');if(em)em.style.display='none'}else{el.style.display='none';if(em)em.style.display=''}}catch{el.innerHTML='<div class="empty-state"><div class="empty-icon">⚠️</div><p>Could not load leaderboard</p></div>'}
}

async function updateCartBadge(){
  if(!checkAuth())return;
  try{const d=await api.get('/api/cart/count'),c=d.count||0;const b=document.getElementById('cartBadge');if(b){b.textContent=c;b.style.display=c>0?'flex':'none'}}catch{}
}

async function addToCart(bookId){
  if(!checkAuth()){showToast('Login first','error');return}
  try{await api.post('/api/cart/add',{book_id:bookId,quantity:1});showToast('Added to cart','success');updateCartBadge();document.querySelectorAll(`.add-to-cart-btn[data-book-id="${bookId}"]`).forEach(b=>{b.textContent='In Cart';b.classList.add('added')})}catch(e){showToast(e.data?.detail||'Failed to add','error')}
}

async function removeFromCart(itemId){
  try{const d=await api.delete(`/api/cart/${itemId}`);renderCartUI(d);showToast('Removed','info');updateCartBadge()}catch{showToast('Failed','error')}
}

async function updateCartItemQty(itemId,qty){
  try{const d=await api.put(`/api/cart/${itemId}`,{quantity:qty});renderCartUI(d);updateCartBadge()}catch(e){showToast(e.data?.detail||'Failed','error')}
}

async function checkoutCart(){
  try{await api.post('/api/cart/checkout',{payment_method:'card'});showToast('Order placed!','success');updateCartBadge();window.location.href='orders.html'}catch(e){showToast(e.data?.detail||'Checkout failed','error')}
}

function renderCartUI(cart){
  const el=document.getElementById('cartItems');if(!el)return;
  if(!cart.items||!cart.items.length){el.innerHTML=`<div class="cart-empty"><div class="cart-empty-icon">🛒</div><h2>Your cart is empty</h2><p>Browse our library and add some books!</p><a href="library.html" class="btn btn-primary">Browse Library</a></div>`;const s=document.getElementById('cartSummary');if(s)s.style.display='none';return}
  const s=document.getElementById('cartSummary');if(s)s.style.display='';
  const ic=document.getElementById('cartItemCount');if(ic)ic.textContent=`${cart.items.length} book${cart.items.length!==1?'s':''}`;
  const itemsEl=document.getElementById('cartItems');
  itemsEl.innerHTML=cart.items.map(item=>`<div class="cart-item"><div class="cart-item-cover"><img src="${item.book_cover&&item.book_cover.startsWith('http')?item.book_cover:generateBookCover({id:item.book_id,title:item.book_title,author:item.book_author})}" alt="${item.book_title}"></div><div class="cart-item-info"><h3>${item.book_title}</h3><p class="author">${item.book_author}</p><p class="price">$${item.book_price.toFixed(2)}</p></div><div class="cart-item-actions"><div class="cart-item-qty"><button onclick="updateCartItemQty(${item.id},${item.quantity-1})">-</button><span>${item.quantity}</span><button onclick="updateCartItemQty(${item.id},${item.quantity+1})">+</button></div><button class="cart-item-remove" onclick="removeFromCart(${item.id})">Remove</button></div></div>`).join('');
  document.getElementById('cartSubtotal').textContent=`$${cart.total_price.toFixed(2)}`;
  document.getElementById('cartTotal').textContent=`$${cart.total_price.toFixed(2)}`;
}

async function initCartPage(){
  try{const d=await api.get('/api/cart');renderCartUI(d)}catch{showToast('Failed to load cart','error')}
}

async function initOrdersPage(){
  const el=document.getElementById('ordersList');if(!el)return;
  el.innerHTML='<div style="text-align:center;padding:40px;"><div class="spinner"></div></div>';
  try{const d=await api.get('/api/orders');
    if(!d.length){el.innerHTML=`<div class="cart-empty"><div class="cart-empty-icon">📦</div><h2>No orders yet</h2><p>Your purchase history will appear here.</p><a href="library.html" class="btn btn-primary">Browse Library</a></div>`;return}
    el.innerHTML=d.map(o=>`<div class="order-card"><div class="order-card-header"><span class="order-id">Order #${o.id}</span><span class="order-status ${o.status}">${o.status}</span></div><div class="order-card-meta"><span>📅 ${formatDate(o.created_at)}</span><span>💳 ${o.payment_method}</span><span>📖 ${o.item_count} book${o.item_count!==1?'s':''}</span></div><div class="order-card-footer"><span class="order-total">Total: <span>$${o.total_price.toFixed(2)}</span></span><button class="btn btn-sm btn-outline order-view-btn" onclick="viewOrderDetail(${o.id})">View Details</button></div></div>`).join('')}catch{el.innerHTML='<div class="cart-empty"><div class="cart-empty-icon">⚠️</div><h2>Failed to load orders</h2></div>'}
}

async function viewOrderDetail(orderId){
  try{const o=await api.get(`/api/orders/${orderId}`);
    showModal(`Order #${o.id}`,`<div style="margin-bottom:12px;color:var(--text2);font-size:.9rem;">📅 ${formatDate(o.created_at)} · 💳 ${o.payment_method} · <span class="order-status ${o.status}" style="display:inline-flex;">${o.status}</span></div><div class="order-detail-items">${o.items.map(i=>`<div class="order-detail-item"><img src="${i.book_cover&&i.book_cover.startsWith('http')?i.book_cover:generateBookCover({id:i.book_id,title:i.book_title,author:i.book_author||''})}" alt="${i.book_title}"><div class="od-info"><h4>${i.book_title}</h4></div><span class="od-qty">×${i.quantity}</span><span class="od-price">$${i.price.toFixed(2)}</span></div>`).join('')}</div><div style="text-align:right;font-weight:700;font-size:1.1rem;padding-top:12px;border-top:1px solid var(--border);">Total: <span style="color:var(--accent);">$${o.total_price.toFixed(2)}</span></div>`,'<button class="btn btn-outline" onclick="hideModal()">Close</button>')}catch{showToast('Failed to load order','error')}
}

function initApp(){
  applyTheme();const page=detectPage();if(!protectRoutes())return;initTheme();initMobileNav();updateNavigation();loadNotifications();
  switch(page){
    case'index':case'':initHomePage();break;case'library':initLibraryPage();break;case'book-details':initBookDetailPage();break;case'reader':initReaderPage();break;
    case'bookmarks':initBookmarksPage();break;case'favorites':initFavoritesPage();break;case'history':initHistoryPage();break;case'statistics':initStatisticsPage();break;
    case'profile':initProfilePage();break;case'settings':initSettingsPage();break;case'admin':initAdminPage();break;case'leaderboard':initLeaderboardPage();break;
    case'cart':initCartPage();break;case'orders':initOrdersPage();break;
    case'login':const lf=document.getElementById('loginForm');if(lf)lf.addEventListener('submit',handleLogin);break;
    case'register':const rf=document.getElementById('registerForm');if(rf)rf.addEventListener('submit',handleRegister);break;
  }
}

document.addEventListener('DOMContentLoaded',initApp);
