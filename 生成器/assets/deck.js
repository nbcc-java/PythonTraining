
(function(){
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var total = slides.length, cur = 0;
  var stage = document.getElementById('stage');
  var bar = document.getElementById('bar'), curEl = document.getElementById('cur');
  var drawer = document.getElementById('drawer');
  var mqPortrait = window.matchMedia('(orientation: portrait)');
  var flow = mqPortrait.matches;

  /* ---- 点击翻页开关（记忆教师偏好，跨课件生效） ---- */
  var clickOn = true;
  try{ clickOn = localStorage.getItem('deck_clickflip') !== '0'; }catch(e){}
  var btnClick = document.getElementById('btnClick');
  var toastEl = document.getElementById('flipToast'), toastTimer = null;
  function tip(msg){
    if(!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function(){ toastEl.classList.remove('show'); }, 1500);
  }
  function syncClickBtn(){
    if(!btnClick) return;
    if(flow){                                   // 竖屏为滚屏阅读，点击翻页天然不生效
      btnClick.textContent = '竖屏阅读';
      btnClick.setAttribute('data-on', '0');
      btnClick.setAttribute('title', '竖屏为纵向阅读模式，上下滚动即可；旋转为横屏后可用点击翻页');
      return;
    }
    btnClick.textContent = '点击翻页 ' + (clickOn ? '开' : '关');
    btnClick.setAttribute('data-on', clickOn ? '1' : '0');
    btnClick.setAttribute('title', clickOn
      ? '当前：点击鼠标可切换页面。点此关闭（快捷键 C）'
      : '当前：点击鼠标不翻页，方便圈选讲解。点此开启（快捷键 C）');
  }
  function toggleClickFlip(silent){
    clickOn = !clickOn;
    try{ localStorage.setItem('deck_clickflip', clickOn ? '1' : '0'); }catch(e){}
    syncClickBtn();
    if(!silent) tip(clickOn ? '点击翻页已开启' : '点击翻页已关闭 · 仍可用 ← → 或滑动翻页');
  }
  syncClickBtn();

  function hasSelection(){
    var s = window.getSelection && window.getSelection();
    return !!(s && String(s.text || s).length > 0);
  }
  function setIndex(n){
    cur = Math.max(0, Math.min(total-1, n));
    slides.forEach(function(s,i){ s.classList.toggle('is-active', i===cur); });
    var act = slides[cur];
    if(act && !flow) act.querySelectorAll('.an').forEach(function(el){ void el.offsetWidth; });
    bar.style.width = (total>1 ? (cur/(total-1)*100) : 100)+'%';
    curEl.textContent = cur+1;
    document.querySelectorAll('#drawerList li').forEach(function(li,i){ li.classList.toggle('cur', i===cur); });
  }
  function go(n, instant){
    n = Math.max(0, Math.min(total-1, n));
    var same = (n===cur && slides[cur] && slides[cur].classList.contains('is-active'));
    slides.forEach(function(s,i){
      s.classList.remove('prev');
      if(i<n) s.classList.add('prev');
      if(i===n) s.classList.add('is-active');
    });
    setIndex(n);
    if(flow){
      var el = slides[n];
      if(el && el.scrollIntoView) el.scrollIntoView({behavior: instant ? 'auto' : 'smooth', block:'start'});
    } else if(same){
      var a = slides[n]; if(a) a.querySelectorAll('.an').forEach(function(el){ void el.offsetWidth; });
    }
    try{ history.replaceState(null,'','#'+(n+1)); }catch(e){}
  }

  /* 键盘 */
  document.addEventListener('keydown', function(e){
    var k = e.key;
    if(k==='ArrowRight'||k==='ArrowDown'||k===' '||k==='PageDown'||k==='Enter'){ e.preventDefault(); go(cur+1); }
    else if(k==='ArrowLeft'||k==='ArrowUp'||k==='PageUp'){ e.preventDefault(); go(cur-1); }
    else if(k==='Home'){ go(0); } else if(k==='End'){ go(total-1); }
    else if(k==='o'||k==='O'){ drawer.classList.toggle('open'); }
    else if(k==='f'||k==='F'){ toggleFull(); }
    else if(k==='c'||k==='C'){ toggleClickFlip(); }
    else if(k==='Escape'){ drawer.classList.remove('open'); }
    else if(k==='p'||k==='P'){ window.print(); }
  });
  function toggleFull(){
    if(!document.fullscreenElement){ (document.documentElement.requestFullscreen||function(){}).call(document.documentElement); }
    else { document.exitFullscreen(); }
  }

  /* 点击翻页：拖动圈选文字、双击选词、点按钮/选项一律不翻页 */
  var down = null, clickTimer = null;
  function isInteractive(el){
    return !!(el.closest('.hud')||el.closest('.drawer')||el.closest('iframe')||el.closest('summary')||
              el.closest('details')||el.closest('.quiz')||el.closest('a')||el.closest('button')||
              el.closest('input')||el.closest('select')||el.closest('textarea')||el.closest('label'));
  }
  stage.addEventListener('mousedown', function(e){ down = {x:e.clientX, y:e.clientY, t:Date.now()}; });
  stage.addEventListener('click', function(e){
    if(flow) return;
    clearTimeout(clickTimer);
    if(!clickOn) return;                           // 开关关闭：点击不翻页
    if(e.detail > 1) return;                       // 双击 / 三击 = 选词，不翻页
    if(isInteractive(e.target)) return;
    if(hasSelection()) return;                     // 已有选中内容，不翻页
    if(down && (Math.abs(e.clientX-down.x)>6 || Math.abs(e.clientY-down.y)>6)) return;  // 拖动圈选
    if(down && (Date.now()-down.t > 800)) return;  // 长按
    var r = stage.getBoundingClientRect();
    var dir = (e.clientX - r.left) > r.width*0.5 ? 1 : -1;
    clickTimer = setTimeout(function(){
      if(hasSelection()) return;                   // 圈选期间保持静止
      go(cur+dir);
    }, 220);
  });
  document.addEventListener('dblclick', function(){ clearTimeout(clickTimer); });
  document.addEventListener('selectionchange', function(){ if(hasSelection()) clearTimeout(clickTimer); });

  /* 触摸：仅在横向滑动时翻页；竖屏交给页面滚动 */
  var sx=null, sy=null, st=0;
  stage.addEventListener('touchstart', function(e){
    if(e.touches.length>1){ sx=null; return; }
    sx=e.touches[0].clientX; sy=e.touches[0].clientY; st=Date.now();
  }, {passive:true});
  stage.addEventListener('touchend', function(e){
    if(sx===null) return;
    var dx=e.changedTouches[0].clientX-sx, dy=e.changedTouches[0].clientY-sy;
    sx=null;
    if(flow) return;
    if(Date.now()-st>900) return;                  // 长按选词
    if(hasSelection()) return;
    if(Math.abs(dx)>55 && Math.abs(dy)<Math.abs(dx)*0.75) go(dx<0?cur+1:cur-1);
  }, {passive:true});

  /* 竖屏：滚动时同步页码与进度 */
  if('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      if(!flow) return;
      var best=null;
      entries.forEach(function(en){
        if(en.isIntersecting && (!best || en.intersectionRatio > best.intersectionRatio)) best = en;
      });
      if(best){
        var i = slides.indexOf(best.target);
        if(i>=0 && i!==cur) setIndex(i);
      }
    }, {threshold:[0.2,0.5,0.8]});
    slides.forEach(function(s){ io.observe(s); });
  }
  function onOrient(){
    flow = mqPortrait.matches;
    syncClickBtn();
    clearTimeout(clickTimer);
  }
  mqPortrait.addEventListener ? mqPortrait.addEventListener('change', onOrient) : mqPortrait.addListener(onOrient);

  /* 目录 / HUD */
  if(btnClick) btnClick.addEventListener('click', function(e){ e.stopPropagation(); toggleClickFlip(); });
  document.getElementById('btnNav').addEventListener('click', function(e){ e.stopPropagation(); drawer.classList.add('open'); });
  document.getElementById('btnFull').addEventListener('click', function(e){ e.stopPropagation(); toggleFull(); });
  document.getElementById('drawerClose').addEventListener('click', function(){ drawer.classList.remove('open'); });
  drawer.addEventListener('click', function(e){ if(e.target===drawer) drawer.classList.remove('open'); });
  document.querySelectorAll('#drawerList li').forEach(function(li){
    li.addEventListener('click', function(){ go(parseInt(li.dataset.go,10)); drawer.classList.remove('open'); });
  });

  /* 随堂检测：点选选项 → 判分 → 显示答案与解析 → 单选/全量重做 */
  function keysOf(item){
    return (item.getAttribute('data-answer')||'').toUpperCase().replace(/[^A-Z]/g,'').split('');
  }
  function reveal(item){
    var ans = keysOf(item);
    item.querySelectorAll('.opt').forEach(function(b){
      if(ans.indexOf(b.getAttribute('data-k'))>=0) b.classList.add('right');
    });
    item.classList.add('revealed');
  }
  function resetItem(item){
    item.classList.remove('revealed','ok','bad');
    item.querySelectorAll('.opt').forEach(function(b){ b.classList.remove('right','sel'); });
    var v = item.querySelector('.q-verdict'); if(v) v.textContent='';
    var rs = item.querySelector('.q-reset'); if(rs) rs.disabled = true;
  }
  document.querySelectorAll('.quiz-item').forEach(function(item){
    var qtype = item.getAttribute('data-type')||'single';
    var btnReset = item.querySelector('.q-reset');
    item.querySelectorAll('.opt').forEach(function(btn){
      btn.addEventListener('click', function(ev){
        ev.stopPropagation();
        /* 已揭示答案后再点选项 = 重新作答，自动收起答案 */
        if(item.classList.contains('revealed')){
          item.classList.remove('revealed','ok','bad');
          item.querySelectorAll('.opt').forEach(function(b){ b.classList.remove('right'); });
          var v0 = item.querySelector('.q-verdict'); if(v0) v0.textContent='';
        }
        if(qtype==='single'){
          item.querySelectorAll('.opt').forEach(function(b){ b.classList.remove('sel'); });
          btn.classList.add('sel');
        } else {
          btn.classList.toggle('sel');
        }
        item.classList.remove('ok','bad');
        var v = item.querySelector('.q-verdict'); if(v) v.textContent='';
        if(btnReset) btnReset.disabled = false;
      });
    });
    var chk = item.querySelector('.q-check');
    if(chk) chk.addEventListener('click', function(ev){
      ev.stopPropagation();
      var ans = keysOf(item);
      var sel = Array.prototype.slice.call(item.querySelectorAll('.opt.sel')).map(function(b){ return b.getAttribute('data-k'); });
      var ok = sel.length>0 && sel.length===ans.length && sel.filter(function(k){ return ans.indexOf(k)>=0; }).length===ans.length;
      reveal(item);
      if(btnReset) btnReset.disabled = false;
      item.classList.remove('ok','bad'); item.classList.add(ok?'ok':'bad');
      var v = item.querySelector('.q-verdict');
      if(v) v.textContent = ok ? '✓ 回答正确' : (sel.length ? '✗ 再想一想，正确项已标绿' : '请先选择答案');
    });
    if(btnReset) btnReset.addEventListener('click', function(ev){
      ev.stopPropagation();
      resetItem(item);
      tip('本题已重置，可重新作答');
    });
  });
  var btnReveal = document.getElementById('quizReveal');
  if(btnReveal) btnReveal.addEventListener('click', function(ev){
    ev.stopPropagation();
    var on = btnReveal.getAttribute('data-on')==='1';
    var next = !on;
    document.querySelectorAll('.quiz-item').forEach(function(item){
      if(next){
        reveal(item);
        var rs = item.querySelector('.q-reset'); if(rs) rs.disabled = false;
      } else {
        resetItem(item);
      }
    });
    btnReveal.setAttribute('data-on', next ? '1':'0');
    btnReveal.textContent = next ? '隐藏答案' : '显示全部答案';
  });
  var btnResetAll = document.getElementById('quizResetAll');
  if(btnResetAll) btnResetAll.addEventListener('click', function(ev){
    ev.stopPropagation();
    document.querySelectorAll('.quiz-item').forEach(resetItem);
    if(btnReveal){ btnReveal.setAttribute('data-on','0'); btnReveal.textContent = '显示全部答案'; }
    tip('已清空本题全部作答，可重新开始');
  });

  var h = parseInt((location.hash||'').replace('#',''),10);
  go(isNaN(h)?0:h-1, true);
})();
