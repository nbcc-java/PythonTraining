/* ================= Python 课件扩展脚本 ================= */
(function(){
  /* ---- 代码执行追踪：单步高亮 + 输出流 ---- */
  document.querySelectorAll('.ctrace').forEach(function(box){
    var lines = Array.prototype.slice.call(box.querySelectorAll('.ct-line'));
    var out = box.querySelector('.ct-out');
    var trace = [];
    try{ trace = JSON.parse(box.getAttribute('data-trace')||'[]'); }catch(e){ trace = []; }
    var i = 0, timer = null;
    function clearHit(){ lines.forEach(function(l){ l.classList.remove('hit'); }); }
    function renderOut(list){
      if(!out) return;
      out.innerHTML = list.map(function(s){
        var cls = s.charAt(0)==='#' ? 'ln' : (s.charAt(0)==='!' ? 'er' : 'ln');
        var txt = s.replace(/^[#!>]\s?/,'');
        return '<span class="'+cls+'">'+txt.replace(/</g,'&lt;')+'</span>';
      }).join('\n') || '<span class="op">（尚未运行）</span>';
      out.scrollTop = out.scrollHeight;
    }
    function step(){
      if(i>=trace.length){ stop(); return; }
      var t = trace[i];
      clearHit();
      var target = lines[(t.line||1)-1];
      if(target) target.classList.add('hit');
      if(t.out){
        var acc = trace.slice(0,i+1).filter(function(x){ return x.out; }).map(function(x){ return x.out; }).join('\n');
        renderOut(acc.split('\n'));
      }
      i++;
      if(i>=trace.length) stop();
    }
    function stop(){
      clearTimeout(timer); timer=null;
      var b = box.querySelector('[data-ct="play"]');
      if(b){ b.textContent='▶ 运行'; b.setAttribute('data-on','0'); }
    }
    function reset(){
      clearTimeout(timer); timer=null; i=0; clearHit(); renderOut([]);
      var b = box.querySelector('[data-ct="play"]');
      if(b){ b.textContent='▶ 运行'; b.setAttribute('data-on','0'); }
    }
    var play = box.querySelector('[data-ct="play"]');
    if(play) play.addEventListener('click', function(ev){
      ev.stopPropagation();
      if(timer){ stop(); return; }
      if(i>=trace.length) reset();
      play.textContent='■ 暂停'; play.setAttribute('data-on','1');
      timer = setInterval(step, 820);
      step();
    });
    var next = box.querySelector('[data-ct="next"]');
    if(next) next.addEventListener('click', function(ev){ ev.stopPropagation(); step(); });
    var rs = box.querySelector('[data-ct="reset"]');
    if(rs) rs.addEventListener('click', function(ev){ ev.stopPropagation(); reset(); });
  });

  /* ---- 记住最近一次打开的单元，供总目录「继续上次」 ---- */
  try{
    var t = document.title.split('·')[0].trim();
    if(t) localStorage.setItem('gesp_last', location.pathname.split('/').pop()+'|'+t);
  }catch(e){}
})();
