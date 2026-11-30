/* 학습 포탈 로그인 확인 — 「선생님께 제출하기·기록 보내기」용 (SODA-Lehrwerk 공통)
   학습 포탈(SODA-LERNPORTAL)에 로그인하면 같은 주소(sophiadeutschakademie.github.io)의 localStorage
   'soda-portal:session'에 로그인 정보가 12시간 동안 남습니다. 이 파일은 그 값을 읽기만 합니다.

   - SODAPortal.user()      로그인 중이면 { id, teacher } , 아니면 null
                            id: 학생이 포탈에서 입력한 아이디(제출 이름으로 씀). 관리자 화면의 선생님 통과 로그인이면 '관리자'
   - SODAPortal.loginUrl()  포탈 로그인 화면 주소. 로그인하면 지금 페이지로 돌아옵니다(?next=)
   - SODAPortal.onChange(fn) 다른 탭에서 로그인·로그아웃하거나, 화면으로 돌아왔을 때 로그인 상태가 바뀌면 fn(user)를 부릅니다
   - SODAPortal.needHtml()  로그인하지 않았을 때 제출 버튼 근처에 넣는 안내 한 줄(포탈 로그인 링크 포함)
   - SODAPortal.whoHtml(u)  로그인했을 때 「제출 이름」 한 줄
   제출 버튼은 user()가 있을 때만 누를 수 있고, 보내는 이름은 user().id 입니다. */
(function () {
  'use strict';
  var KEY = 'soda-portal:session', PORTAL = '/SODA-LERNPORTAL/';
  function read() {
    try {
      var s = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (!s || s.v !== 1 || !s.sid || !s.k || !(s.exp > Date.now())) return null;
      if (s.t) return { id: '관리자', teacher: true };
      var id = String(s.id || s.name || '').replace(/\s+/g, ' ').trim();
      return id ? { id: id, teacher: false } : null;
    } catch (e) { return null; }
  }
  function key(u) { return u ? (u.teacher ? 't:' : 's:') + u.id : ''; }
  function loginUrl() {
    var back = location.pathname + location.search + location.hash;
    return PORTAL + (/^\/(?!\/)/.test(back) ? '?next=' + encodeURIComponent(back) : '');
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; });
  }
  var LOCK = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>';
  var USER = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="3.6"/><path d="M5 20a7 7 0 0 1 14 0"/></svg>';
  /* f: 합니다체로 쓰는 앱(Hörtraining)이면 true */
  function needHtml(f) {
    return '<p class="pl-line pl-need" data-portal-line="' + (f ? 'f' : '') + '">' + LOCK + '<span>학습 포탈에 로그인해야 ' + (f ? '보낼 수 있습니다' : '제출할 수 있어요') + '. ' +
      '<a class="pl-go" href="' + esc(loginUrl()) + '">학습 포탈에서 로그인</a></span></p>';
  }
  function whoHtml(u, f) {
    return '<p class="pl-line pl-who" data-portal-line="' + (f ? 'f' : '') + '">' + USER + '<span>제출 이름 <b>' + esc(u.id) + '</b> · 학습 포탈 아이디로 ' + (f ? '보냅니다' : '제출돼요') + '.</span></p>';
  }
  function lineHtml(f) { var u = read(); return u ? whoHtml(u, f) : needHtml(f); }

  var subs = [], last = key(read());
  function check() {
    var u = read(), k = key(u);
    if (k === last) return;
    last = k;
    refresh();
    subs.slice().forEach(function (fn) { try { fn(u); } catch (e) {} });
  }
  /* 화면에 이미 그려진 안내 줄(data-portal-line)과 제출 버튼(data-portal-gate)을 지금 로그인 상태로 맞춥니다.
     data-portal-gate는 보낼 내용이 있는 버튼에만 붙이므로, 로그인 여부만 보고 disabled를 바꿉니다 */
  function refresh() {
    var u = read(), i, n;
    n = document.querySelectorAll('[data-portal-line]');
    for (i = 0; i < n.length; i++) {
      var t = document.createElement('div');
      var f = n[i].getAttribute('data-portal-line') === 'f';
      t.innerHTML = u ? whoHtml(u, f) : needHtml(f);
      n[i].parentNode.replaceChild(t.firstChild, n[i]);
    }
    n = document.querySelectorAll('[data-portal-gate]');
    for (i = 0; i < n.length; i++) n[i].disabled = !u;
  }
  function onChange(fn) {
    subs.push(fn);
    return function () { var i = subs.indexOf(fn); if (i >= 0) subs.splice(i, 1); };
  }
  window.addEventListener('storage', function (e) { if (!e || e.key === KEY || e.key === null) check(); });
  window.addEventListener('focus', check);
  window.addEventListener('pageshow', check);
  document.addEventListener('visibilitychange', function () { if (!document.hidden) check(); });
  setInterval(check, 60000);   // 12시간이 지나 로그인이 끝난 경우

  /* 안내 줄 모양: 앱마다 글자색·글꼴을 물려받습니다 */
  try {
    var st = document.createElement('style');
    st.id = 'soda-portal-login-css';
    st.textContent =
      '.pl-line{display:flex;align-items:flex-start;gap:7px;margin:10px 0 0;font-size:13px;line-height:1.55;text-align:left;word-break:keep-all;grid-column:1/-1;flex-basis:100%}' +
      '.actions>.pl-line{justify-content:center;margin:0}' +
      '.pl-line svg{flex:none;margin-top:2px;opacity:.75}' +
      '.pl-need{color:#B5382C}' +
      'html[data-theme="dark"] .pl-need{color:#F0A49A}' +
      '.pl-who{opacity:.85}' +
      '.pl-go{color:inherit;font-weight:700;text-decoration:underline;text-underline-offset:2px;white-space:nowrap}';
    (document.head || document.documentElement).appendChild(st);
  } catch (e) {}

  window.SODAPortal = { user: read, loginUrl: loginUrl, onChange: onChange, needHtml: needHtml, whoHtml: whoHtml, lineHtml: lineHtml };
})();
