const toggle=document.querySelector('.menu-toggle'),nav=document.querySelector('#nav');
function closeMenu(){const inside=nav?.contains(document.activeElement);toggle?.setAttribute('aria-expanded','false');nav?.classList.remove('open');if(inside&&toggle?.getClientRects().length)toggle.focus()}
toggle?.addEventListener('click',()=>{const open=toggle.getAttribute('aria-expanded')!=='true';toggle.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open)});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu()});
window.matchMedia('(max-width:900px)').addEventListener('change',()=>closeMenu());
function arrangeCards(){document.querySelectorAll('.work-grid').forEach(grid=>{let visible=0;grid.querySelectorAll('.work-card').forEach(card=>{card.classList.remove('offset-card');if(!card.hidden){card.classList.toggle('offset-card',visible%2===1);visible++}})})}
arrangeCards();
document.querySelectorAll('[data-filter]').forEach(button=>button.addEventListener('click',()=>{document.querySelectorAll('[data-filter]').forEach(b=>{b.classList.toggle('active',b===button);b.setAttribute('aria-pressed',String(b===button))});const cards=[...document.querySelectorAll('[data-kind]')];cards.forEach(card=>card.hidden=button.dataset.filter!=='all'&&card.dataset.kind!==button.dataset.filter);const status=document.querySelector('#filter-status');if(status)status.textContent=`Показано работ: ${cards.filter(card=>!card.hidden).length}`;arrangeCards()}));
const lightbox=document.querySelector('#lightbox');let opener;
document.querySelectorAll('.art-expand').forEach(button=>button.addEventListener('click',()=>{opener=button;const img=button.querySelector('img');lightbox.querySelector('img').src=img.src;lightbox.querySelector('img').alt=img.alt;lightbox.querySelector('p').textContent=button.dataset.caption;lightbox.showModal()}));
lightbox?.querySelector('.close-lightbox').addEventListener('click',()=>lightbox.close());lightbox?.addEventListener('click',e=>{if(e.target===lightbox)lightbox.close()});lightbox?.addEventListener('close',()=>opener?.focus());
const regularVideos=[...document.querySelectorAll('video:not([data-loop-preview])')];
regularVideos.forEach(video=>video.addEventListener('play',()=>regularVideos.forEach(other=>{if(other!==video)other.pause()})));
const loopPreviews=[...document.querySelectorAll('[data-loop-preview]')];
const reducedMotion=window.matchMedia('(prefers-reduced-motion:reduce)');
if('IntersectionObserver' in window){
 const previewObserver=new IntersectionObserver(entries=>entries.forEach(({target,isIntersecting})=>{
  if(isIntersecting&&!reducedMotion.matches){target.muted=true;target.play().catch(()=>{})}
  else target.pause();
 }),{threshold:.25});
 loopPreviews.forEach(video=>previewObserver.observe(video));
}
reducedMotion.addEventListener('change',()=>{if(reducedMotion.matches)loopPreviews.forEach(video=>video.pause())});

function initCookieNotice(notice) {
  const dismissalKey = 'lerarussia.cookieNoticeDismissed';
  const wasDismissed = () => {
    try {
      return window.localStorage.getItem(dismissalKey) === '1';
    } catch {
      return false;
    }
  };

  const hideIfDismissed = () => {
    if (wasDismissed()) notice.hidden = true;
  };

  const dismiss = () => {
    if (notice.inert) return;
    notice.inert = true;
    try {
      window.localStorage.setItem(dismissalKey, '1');
    } catch {
      // The notice can still be closed for this page.
    }

    if (reducedMotion.matches) {
      notice.hidden = true;
      return;
    }
    const finish = () => { notice.hidden = true; };
    notice.addEventListener('animationend', finish, { once: true });
    notice.classList.add('is-closing');
    window.setTimeout(finish, 200);
  };

  notice.hidden = wasDismissed();
  for (const button of notice.querySelectorAll('button')) {
    button.addEventListener('click', dismiss);
  }
  window.addEventListener('pageshow', hideIfDismissed);
  window.addEventListener('storage', (event) => {
    if (event.key === dismissalKey) hideIfDismissed();
  });
}

const cookieNotice = document.querySelector('.cookie-notice');
if (cookieNotice) initCookieNotice(cookieNotice);
