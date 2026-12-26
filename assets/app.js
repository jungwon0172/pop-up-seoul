(function () {
  'use strict';
  var D = document, LS = {
    get: function (k, d) { try { var v = localStorage.getItem('opening.' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem('opening.' + k, JSON.stringify(v)); } catch (e) {} }
  };
  function $(s, r) { return (r || D).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var EV = window.EV || [], BY = {}; EV.forEach(function (e) { BY[e.id] = e; });

  /* 날짜: 항상 서울 시각 */
  var now = new Date(Date.now() + 324e5), T = now.toISOString().slice(0, 10), WD = '일월화수목금토';
  function dd(a, b) { return Math.round((Date.parse(b) - Date.parse(a)) / 864e5); }
  function add(d, n) { return new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10); }
  function wd(d) { return new Date(d + 'T00:00:00Z').getUTCDay(); }
  /* 끝나는 날을 모르는 일정은 확인한 지 3주가 지나면 내린다 */
  EV.forEach(function (e) { if (!e.e && T > e.u) e.e = e.u; });
  function kd(d) { return +d.slice(5, 7) + '월 ' + +d.slice(8) + '일(' + WD[wd(d)] + ')'; }
  function stat(s, e) {
    if (s && s > T) { var n = dd(T, s); return ['n', n === 1 ? '내일 시작' : n + '일 뒤 시작']; }
    if (e && e < T) return ['x', '끝난 일정'];
    if (e) { var m = dd(T, e); if (m === 0) return ['u', '오늘 마감']; if (m <= 7) return ['u', m + '일 남음']; }
    return ['o', '진행중'];
  }
  function openOn(e, d) { return (!e.s || e.s <= d) && (!e.e || e.e >= d) && e.off.indexOf(wd(d)) < 0 && !(e.ny && d.slice(5) === '01-01'); }
  function prog(s, e) { return s && e ? Math.max(0, Math.min(100, Math.round(dd(s, T) / Math.max(1, dd(s, e)) * 100))) : 0; }

  /* 쿠키 선택과 광고. 거부하면 광고 코드를 부르지 않는다. */
  var ck = $('#ck'), choice = LS.get('ads', null);
  function ads(npa) {
    if (location.hostname !== 'pop-up-seoul.vercel.app' || $('#gads')) return;
    window.adsbygoogle = window.adsbygoogle || []; if (npa) window.adsbygoogle.requestNonPersonalizedAds = 1;
    var s = D.createElement('script'); s.id = 'gads'; s.async = true; s.crossOrigin = 'anonymous';
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2557338953436433'; D.head.appendChild(s);
  }
  if (choice !== 'no') ads(choice !== 'yes');
  if (ck) {
    if (!choice) ck.hidden = false;
    $$('[data-ck]').forEach(function (b) { b.addEventListener('click', function () { var had = LS.get('ads', null); LS.set('ads', b.dataset.ck); ck.hidden = true; if (b.dataset.ck === 'no' || (had && had !== b.dataset.ck)) location.reload(); }); });
    $$('[data-ckopen]').forEach(function (b) { b.addEventListener('click', function () { ck.hidden = false; $('button', ck).focus(); }); });
  }

  /* 화면 설정 */
  function toast(t) { var o = $('.toast'); if (o) o.remove(); o = D.createElement('div'); o.className = 'toast'; o.setAttribute('role', 'status'); o.textContent = t; D.body.appendChild(o); setTimeout(function () { o.remove(); }, 2400); }
  $$('[data-theme-btn]').forEach(function (b) { b.addEventListener('click', function () { var l = D.documentElement.dataset.theme === 'light'; if (l) delete D.documentElement.dataset.theme; else D.documentElement.dataset.theme = 'light'; LS.set('theme', l ? 'dark' : 'light'); toast(l ? '어두운 화면' : '밝은 화면'); }); });
  $$('[data-big-btn]').forEach(function (b) { b.addEventListener('click', function () { var r = D.documentElement, on = r.hasAttribute('data-big'); if (on) r.removeAttribute('data-big'); else r.setAttribute('data-big', ''); LS.set('big', !on); toast(on ? '글자를 기본 크기로 바꿨어요' : '글자를 크게 바꿨어요'); }); });

  /* 저장 */
  function saved() { return LS.get('saved', {}); }
  function paint() { var s = saved(); $$('[data-save]').forEach(function (b) { var on = !!s[b.dataset.save]; b.setAttribute('aria-pressed', on); var t = $('span', b); if (t) t.textContent = on ? '저장했어요' : '저장하기'; }); }
  D.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-save]'); if (!b) return; ev.preventDefault();
    var s = saved(), id = b.dataset.save;
    if (s[id]) { delete s[id]; toast('저장을 풀었어요'); } else { s[id] = { t: T }; toast('저장했어요. 아래 저장 메뉴에서 볼 수 있어요'); if (navigator.serviceWorker && navigator.serviceWorker.controller) navigator.serviceWorker.controller.postMessage({ keep: '/e/' + id + '.html' }); }
    LS.set('saved', s); paint();
  });

  /* 카드: 서버에서 만든 카드를 오늘 날짜에 맞게 고친다 */
  function refresh(root) {
    $$('[data-e]', root).forEach(function (c) {
      var e = BY[c.dataset.e]; if (!e) return; var st = stat(e.s, e.e), t = $('.st', c);
      if (t) { t.className = 'st ' + st[0]; t.textContent = st[1]; }
      var left = e.e ? dd(T, e.e) : 99; if (left >= 0 && left <= 7 && st[0] !== 'n') c.dataset.tear = left <= 2 ? 2 : 1; else delete c.dataset.tear;
      var p = $('.perf i', c); if (p) p.style.setProperty('--g', prog(e.s, e.e));
      var off = $('.offd', c); if (off) off.hidden = st[0] === 'x' || st[0] === 'n' || openOn(e, T);
      if (st[0] === 'x' && !c.hasAttribute('data-stay')) c.dataset.gone = 1;
    });
    $$('[data-today]').forEach(function (x) { x.textContent = T.slice(0, 4) + '년 ' + kd(T); });
    $$('[data-live]').forEach(function (x) { var k = x.dataset.live; x.textContent = EV.filter(function (e) { return stat(e.s, e.e)[0] !== 'x' && (!k || e.c === k || (k === 'free' && e.f)); }).length; });
  }
  function card(e) {
    var st = stat(e.s, e.e), k = { '전시': 'ex', '팝업': 'po', '축제': 'fe' }[e.c];
    return '<article class="tk ' + k + '" data-e="' + e.id + '"><span class="pic b' + e.b + '" aria-hidden="true"><svg><use href="/assets/art.svg#' + e.a + '"/></svg><svg><use href="/assets/art.svg#' + e.a + '"/></svg></span>' +
      '<button class="sv" data-save="' + e.id + '" aria-label="' + esc(e.n) + ' 저장"><svg viewBox="0 0 24 24"><path d="M6 3h12v18l-6-5-6 5z"/></svg></button><div class="tb"><div class="tags"><span class="cat">' + e.c + '</span><span class="gu">' + e.g + '</span><span class="st ' + st[0] + '">' + st[1] + '</span></div><h3><a href="/e/' + e.id + '.html">' + esc(e.n) + '</a></h3></div><div class="perf"><i></i></div><div class="sb"><div><b>기간</b>' + e.w + '</div><div><b>장소</b>' + esc(e.p) + '</div><div><b>요금</b>' + esc(e.r) + '</div></div></article>';
  }
  function show(el, list, none) { el.innerHTML = list.length ? list.map(card).join('') : '<div class="empty" style="grid-column:1/-1">' + none + '</div>'; refresh(el); paint(); }

  /* 목록: 검색, 필터, 정렬 */
  var grid = $('#grid');
  if (grid) (function () {
    var cards = $$('.tk', grid), S = { c: 'all', d: 'all', a: 'all', f: grid.dataset.free ? 1 : 0, t: 'all', q: '', o: 'end' }, pos = null, fixed = grid.dataset.cat;
    var q = $('#q'), P = new URLSearchParams(location.search);
    ['c', 'd', 'a', 't', 'q'].forEach(function (k) { if (P.get(k)) S[k] = P.get(k); }); if (P.get('f')) S.f = 1;
    if (q) q.value = S.q;
    function hit(e) {
      if (stat(e.s, e.e)[0] === 'x') return false;
      if (S.c !== 'all' && e.c !== S.c) return false;
      if (S.a !== 'all' && e.g !== S.a) return false;
      if (S.f && !e.f) return false;
      if (S.t !== 'all' && e.t.indexOf(S.t) < 0) return false;
      if (S.d === 'today' && !openOn(e, T)) return false;
      if (S.d === 'week') { var x = wd(T), sat = add(T, x === 0 ? -1 : 6 - x), sun = add(sat, 1); if (!(sat >= T && openOn(e, sat)) && !openOn(e, sun)) return false; }
      if (S.d === 'month') { var m = T.slice(0, 7); if (e.s && e.s.slice(0, 7) > m) return false; }
      if (S.d === 'soon' && !(e.s > T)) return false;
      if (S.q) { var h = (e.n + ' ' + e.p + ' ' + e.g + ' ' + e.k + ' ' + e.c).toLowerCase(); return S.q.toLowerCase().split(/\s+/).every(function (w) { return h.indexOf(w) > -1; }); }
      return true;
    }
    function rank(e) {
      if (S.o === 'new') return -Date.parse(e.s || '2026-01-01');
      if (S.o === 'near' && pos) { var y = (e.y - pos[0]) * 111, x = (e.x - pos[1]) * 88; return y * y + x * x; }
      return (e.s > T ? 1e13 : 0) + Date.parse(e.e || '2030-01-01');
    }
    function run() {
      var n = 0;
      cards.sort(function (a, b) { return rank(BY[a.dataset.e]) - rank(BY[b.dataset.e]); }).forEach(function (c) { var ok = hit(BY[c.dataset.e]); c.hidden = !ok; if (ok) n++; grid.appendChild(c); });
      $('#n').textContent = n; $('#none').hidden = n > 0;
      $$('[data-set]').forEach(function (b) { var kv = b.dataset.set.split(':'); b.setAttribute('aria-pressed', kv[0] === 'f' ? !!S.f : S[kv[0]] === kv[1]); });
    }
    $$('[data-set]').forEach(function (b) { b.addEventListener('click', function () { var kv = b.dataset.set.split(':'); if (kv[0] === 'f') S.f = S.f ? 0 : 1; else S[kv[0]] = S[kv[0]] === kv[1] && kv[1] !== 'all' ? 'all' : kv[1]; run(); }); });
    if (q) { q.addEventListener('input', function () { S.q = q.value.trim(); run(); }); q.form.addEventListener('submit', function (e) { e.preventDefault(); $('#list').scrollIntoView(); }); }
    $('#sort').addEventListener('change', function (e) {
      S.o = e.target.value; if (S.o !== 'near' || pos) return run();
      if (!navigator.geolocation) { S.o = e.target.value = 'end'; toast('이 기기에서는 위치를 쓸 수 없어요'); return run(); }
      toast('위치를 확인하고 있어요');
      navigator.geolocation.getCurrentPosition(function (p) { pos = [p.coords.latitude, p.coords.longitude]; run(); toast('가까운 순서로 보여드려요'); }, function () { S.o = e.target.value = 'end'; run(); toast('위치 권한이 없어 마감 순으로 보여드려요'); });
    });
    $('#reset').addEventListener('click', function () { S.d = S.a = S.t = 'all'; S.c = 'all'; S.f = grid.dataset.free ? 1 : 0; S.q = ''; if (q) q.value = ''; run(); });
    if (fixed) S.c = 'all';
    refresh(); run(); if (location.search) $('#list').scrollIntoView();
  })();

  /* 오늘의 추천 */
  var pick = $('#pick');
  if (pick) { var L = EV.filter(function (e) { return openOn(e, T) && e.i !== 'g'; }); if (L.length) { var P1 = L[dd('2026-01-01', T) % L.length], tmp = D.createElement('div'); tmp.innerHTML = card(P1); var a = tmp.firstChild; a.classList.add('big'); a.setAttribute('data-stay', ''); $('.tb', a).insertAdjacentHTML('afterbegin', '<span class="why">오늘의 추천</span>'); var pp = D.createElement('p'); pp.textContent = P1.d; $('.tb', a).appendChild(pp); var ft = $('.sb', a), pf = $('.perf', a); pf.remove(); $('.tb', a).appendChild(pf); $('.tb', a).appendChild(ft); pf.style.margin = '14px 0 0'; ft.style.padding = '12px 0 0'; pick.innerHTML = ''; pick.appendChild(a); } }

  /* 상세 */
  var one = $('[data-one]');
  if (one) {
    var E1 = BY[one.dataset.one], s1 = stat(E1.s, E1.e), b1 = $('#stat'); b1.className = 'st ' + s1[0]; b1.textContent = s1[1];
    var g = $('.bar i'); if (g) g.style.width = prog(E1.s, E1.e) + '%';
    var o1 = $('#ontoday'); if (s1[0] === 'x') o1.textContent = '이 일정은 끝났어요. 아래에서 비슷한 일정을 확인하세요.'; else if (s1[0] === 'n') o1.textContent = kd(E1.s) + '에 시작해요.'; else o1.textContent = openOn(E1, T) ? '' : '오늘은 쉬는 날이에요.'; o1.hidden = !o1.textContent;
    var dl = $('#dlg-cal'), di = $('input', dl);
    $('#addcal').addEventListener('click', function () { var d = E1.s > T ? E1.s : T; for (var i = 0; i < 14 && !openOn(E1, d); i++) d = add(d, 1); di.min = E1.s > T ? E1.s : T; if (E1.e) di.max = E1.e; di.value = d; dl.showModal(); });
    $('#mkics').addEventListener('click', function () {
      if (!di.value) return; if (!openOn(E1, di.value)) return toast('그날은 쉬는 날이거나 기간이 아니에요');
      var z = di.value.replace(/-/g, ''), en = add(di.value, 1).replace(/-/g, ''), ex = function (s) { return s.replace(/([,;\\])/g, '\\$1'); };
      var t = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//opening-seoul//KO', 'BEGIN:VEVENT', 'UID:' + E1.id + z + '@pop-up-seoul', 'DTSTAMP:' + new Date().toISOString().replace(/[-:]|\.\d+/g, ''), 'DTSTART;VALUE=DATE:' + z, 'DTEND;VALUE=DATE:' + en, 'SUMMARY:' + ex(E1.n), 'LOCATION:' + ex(E1.ad), 'URL:' + location.origin + '/e/' + E1.id + '.html', 'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + ex(E1.n), 'TRIGGER:-PT15H', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
      var a = D.createElement('a'); a.href = URL.createObjectURL(new Blob([t], { type: 'text/calendar' })); a.download = E1.id + '.ics'; a.click(); dl.close(); toast('달력 파일을 만들었어요. 열면 추가돼요');
    });
  }
  D.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-share]'); if (b) { var u = { title: D.title, url: location.href.split('?')[0] }; if (navigator.share) navigator.share(u).catch(function () {}); else if (navigator.clipboard) navigator.clipboard.writeText(u.url).then(function () { toast('주소를 복사했어요'); }, function () { toast('주소창의 주소를 복사해 주세요'); }); }
    var c = ev.target.closest('[data-close]'); if (c) c.closest('dialog').close();
    var h = ev.target.closest('[data-help]'); if (h) $('#dlg-help').showModal();
  });

  /* 달력 */
  var cal = $('#cal');
  if (cal) (function () {
    var ym = T.slice(0, 7), sel = T;
    function draw() {
      var y = +ym.slice(0, 4), m = +ym.slice(5), first = ym + '-01', n = new Date(Date.UTC(y, m, 0)).getUTCDate(), h = '<tr>', i, w0 = wd(first);
      $('#ym').textContent = y + '년 ' + m + '월';
      for (i = 0; i < w0; i++) h += '<td></td>';
      for (i = 1; i <= n; i++) { var d = ym + '-' + ('0' + i).slice(-2), k = EV.filter(function (e) { return openOn(e, d); }).length; h += '<td' + (d === T ? ' class="td"' : '') + '><button data-d="' + d + '" aria-pressed="' + (d === sel) + '" aria-label="' + kd(d) + ', ' + k + '개">' + i + '<small>' + (d < T ? '' : k + '개') + '</small></button></td>'; if ((w0 + i) % 7 === 0 && i < n) h += '</tr><tr>'; }
      cal.innerHTML = h + '</tr>';
      var S = EV.filter(function (e) { return e.s === sel; }), F = EV.filter(function (e) { return e.e === sel; }), O = EV.filter(function (e) { return openOn(e, sel); }).sort(function (a, b) { return (a.e || '9') < (b.e || '9') ? -1 : 1; });
      $('#day').textContent = kd(sel) + '에 볼 수 있는 ' + O.length + '개';
      $('#dnote').textContent = (S.length ? '이날 시작: ' + S.map(function (e) { return e.n; }).join(', ') + '. ' : '') + (F.length ? '이날이 마지막: ' + F.map(function (e) { return e.n; }).join(', ') + '.' : '');
      show($('#dlist'), O, '<h3>이날 볼 수 있는 일정이 없어요</h3><p>다른 날짜를 골라 보세요.</p>');
    }
    cal.addEventListener('click', function (e) { var b = e.target.closest('[data-d]'); if (b) { sel = b.dataset.d; draw(); var f = $('[data-d="' + sel + '"]'); if (f) f.focus(); } });
    $$('[data-mv]').forEach(function (b) { b.addEventListener('click', function () { var y = +ym.slice(0, 4), m = +ym.slice(5) + +b.dataset.mv; ym = new Date(Date.UTC(y, m - 1, 1)).toISOString().slice(0, 7); draw(); }); });
    draw();
  })();

  /* 지도 */
  var map = $('#map');
  if (map) (function () {
    var out = $('#mlist'), ttl = $('#mt');
    function live(a) { return EV.filter(function (e) { return e.z === a && stat(e.s, e.e)[0] !== 'x'; }); }
    $$('.pn', map).forEach(function (p) { $('.ct', p).textContent = live(p.dataset.a).length; function go() { $$('.pn', map).forEach(function (x) { x.setAttribute('aria-pressed', x === p); }); var L = live(p.dataset.a); ttl.textContent = p.dataset.n + ' ' + L.length + '개'; show(out, L, '<h3>지금 열린 일정이 없어요</h3>'); } p.addEventListener('click', function () { go(); ttl.scrollIntoView({ block: 'start' }); }); p.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } }); });
    var f = $('.pn[data-a=seongsu]', map); f.setAttribute('aria-pressed', true); ttl.textContent = f.dataset.n + ' ' + live('seongsu').length + '개'; show(out, live('seongsu'), '');
  })();

  /* 골라주기 */
  var qz = $('#qz');
  if (qz) qz.addEventListener('submit', function (ev) {
    ev.preventDefault(); var f = new FormData(qz), w = f.get('when'), who = f.get('who'), m = f.get('money'), x = wd(T), day = w === 'today' ? T : w === 'week' ? add(T, x === 0 || x === 6 ? 0 : 6 - x) : add(T, 7);
    var L = EV.filter(function (e) { return openOn(e, day) && (m === 'any' || (m === 'free' ? e.f : e.f || (e.m && e.m <= 20000))); }).map(function (e) { return [(e.t.indexOf(who) > -1 ? 3 : 0) + (e.i === 'o' ? 1 : e.i === 'p' ? .6 : 0) + (e.e && dd(day, e.e) < 10 ? .5 : 0) + ((e.id.length * 7 + dd('2026-01-01', T)) % 10) / 10, e]; }).sort(function (a, b) { return b[0] - a[0]; }).slice(0, 3).map(function (a) { return a[1]; });
    $('#qt').textContent = kd(day) + ', 이 세 곳을 권해요'; show($('#qr'), L, '<h3>조건에 맞는 일정이 없어요</h3><p>예산을 바꿔 다시 골라 보세요.</p>'); $('#qres').hidden = false; $('#qt').scrollIntoView();
  });

  /* 저장 화면 */
  var my = $('#my');
  if (my) (function () {
    function draw() {
      var s = saved(), ids = Object.keys(s).filter(function (i) { return BY[i]; }).sort(function (a, b) { return (BY[a].e || '9') < (BY[b].e || '9') ? -1 : 1; });
      $('#mynone').hidden = ids.length > 0; $('#mytools').hidden = !ids.length;
      my.innerHTML = ids.map(function (i) { var e = BY[i], st = stat(e.s, e.e); return '<li data-id="' + i + '"><div><a href="/e/' + i + '.html"><b>' + esc(e.n) + '</b></a><br><span class="st ' + st[0] + '">' + st[1] + '</span> <span class="gu">' + e.w + '</span></div><button class="btn" data-del>빼기</button><label><input type="checkbox"' + (s[i].v ? ' checked' : '') + '> 다녀왔어요</label><input type="text" maxlength="80" placeholder="한 줄 메모" aria-label="' + esc(e.n) + ' 메모" value="' + esc(s[i].m || '') + '"></li>'; }).join('');
      $('#mysum').textContent = '저장 ' + ids.length + '개, 다녀온 곳 ' + ids.filter(function (i) { return s[i].v; }).length + '개';
    }
    my.addEventListener('change', function (ev) { var li = ev.target.closest('li'), s = saved(), o = s[li.dataset.id]; if (ev.target.type === 'checkbox') o.v = ev.target.checked; else o.m = ev.target.value; LS.set('saved', s); if (ev.target.type === 'checkbox') draw(); });
    my.addEventListener('click', function (ev) { if (!ev.target.closest('[data-del]')) return; var s = saved(); delete s[ev.target.closest('li').dataset.id]; LS.set('saved', s); draw(); });
    draw();
  })();
  /* 저장한 일정이 곧 끝나면 알림 */
  (function () {
    if (my) return; var s = saved(), L = Object.keys(s).filter(function (i) { var e = BY[i]; return e && !s[i].v && e.e && e.e >= T && dd(T, e.e) <= 3; }); if (!L.length || LS.get('alert', '') === T) return;
    var e = BY[L[0]], b = D.createElement('div'); b.className = 'alert'; b.innerHTML = '<div class="w"><span>저장한 <a href="/my.html">' + esc(e.n) + (L.length > 1 ? ' 외 ' + (L.length - 1) + '개' : '') + '</a> 마감이 ' + (dd(T, e.e) === 0 ? '오늘' : dd(T, e.e) + '일 남았') + (dd(T, e.e) === 0 ? '이에요' : '어요') + '</span><button>닫기</button></div>';
    $('button', b).addEventListener('click', function () { LS.set('alert', T); b.remove(); }); $('.nav').after(b);
  })();

  /* 체크리스트 */
  $$('.chk input').forEach(function (i, n) { var k = LS.get('check', {}); i.checked = !!k[n]; i.addEventListener('change', function () { var z = LS.get('check', {}); z[n] = i.checked; LS.set('check', z); }); });
  var cr = $('#chkreset'); if (cr) cr.addEventListener('click', function () { LS.set('check', {}); $$('.chk input').forEach(function (i) { i.checked = false; }); });

  /* 앱 설치, 오프라인 */
  var ins; addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); ins = e; $$('[data-install]').forEach(function (b) { b.hidden = false; }); });
  $$('[data-install]').forEach(function (b) { b.addEventListener('click', function () { if (ins) ins.prompt(); }); });
  if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('/sw.js');
  if (!grid) refresh(); paint();
})();
