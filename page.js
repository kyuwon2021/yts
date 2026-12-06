/* 품목·시공사례 정적 페이지 공용: 모바일 메뉴 열기/닫기 */
(function(){
 var t=document.querySelector('.menu-toggle'),n=document.getElementById('mobile-nav'),h=document.getElementById('header');
 if(!t||!n)return;
 function close(){n.hidden=true;t.setAttribute('aria-expanded','false');t.setAttribute('aria-label','메뉴 열기');}
 t.addEventListener('click',function(){var o=t.getAttribute('aria-expanded')!=='true';n.hidden=!o;t.setAttribute('aria-expanded',String(o));t.setAttribute('aria-label',o?'메뉴 닫기':'메뉴 열기');});
 n.querySelectorAll('a').forEach(function(a){a.addEventListener('click',close);});
 document.addEventListener('keydown',function(e){if(e.key==='Escape')close();});
 document.addEventListener('click',function(e){if(h&&!h.contains(e.target))close();});
 if(window.matchMedia)matchMedia('(min-width:801px)').addEventListener('change',function(e){if(e.matches)close();});
})();
