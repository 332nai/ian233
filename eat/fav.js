/* 我的清单: favourite places. Kept on this device, and in Supabase (table favs) once signed in,
   so the list follows the account to another phone. EatFav.has(id) / toggle(id) / list() / btn(id, cls) / on(fn) */
(function () {
  var SB_URL = 'https://hmipkgllqnyvabcntipb.supabase.co', SB_KEY = 'sb_publishable_9tEEaEglzcirAP7ZRu3DCQ_Weczqod8', LK = 'eat-fav';
  var set = new Set(), subs = [], sb = null, uid = null, email = null;
  try { (JSON.parse(localStorage.getItem(LK) || '[]') || []).forEach(function (i) { set.add(+i); }); } catch (e) {}
  function save() { try { localStorage.setItem(LK, JSON.stringify(Array.from(set))); } catch (e) {} }
  function emit() { subs.forEach(function (f) { try { f(); } catch (e) {} }); document.querySelectorAll('[data-fav]').forEach(paint); }
  function paint(b) { var on = set.has(+b.dataset.fav); b.classList.toggle('on', on); b.innerHTML = (on ? '♥' : '♡') + '<span>' + (on ? '已收藏' : '收藏') + '</span>'; b.setAttribute('aria-pressed', on); }

  var css = '.favb{display:inline-flex;align-items:center;gap:5px;border:0;background:none;cursor:pointer;font:500 14px "Noto Sans SC",system-ui,sans-serif;color:#7a7772;padding:0}' +
    '.favb.on{color:#d6342a}.favb:active{transform:scale(.94)}' +
    '.favb.pill{background:#fff;border-radius:999px;padding:7px 14px;box-shadow:0 6px 16px -12px rgba(60,40,20,.5);color:#141414}.favb.pill.on{color:#d6342a}' +
    '.favb.sh{position:absolute;top:16px;right:116px;z-index:5}#sheet .favb.sh{top:12px;right:112px}' +
    '.favt{position:fixed;left:50%;bottom:96px;transform:translateX(-50%);background:#141414;color:#fff;padding:9px 16px;border-radius:999px!important;font:13.5px "Noto Sans SC",system-ui,sans-serif;opacity:0;transition:opacity .2s;pointer-events:none;z-index:400}.favt.on{opacity:1}' +
    '.favt a{color:#ffcf4a;margin-left:8px;pointer-events:auto}';
  var st = document.createElement('style'); st.textContent = css; (document.head || document.documentElement).appendChild(st);
  var toastEl, tt;
  function toast(h) {
    if (!toastEl) { toastEl = document.createElement('div'); toastEl.className = 'favt'; document.body.appendChild(toastEl); }
    toastEl.innerHTML = h; toastEl.classList.add('on'); toastEl.style.pointerEvents = 'auto'; clearTimeout(tt);
    tt = setTimeout(function () { toastEl.classList.remove('on'); toastEl.style.pointerEvents = 'none'; }, 2200);
  }

  function toggle(id) {
    id = +id; var on = !set.has(id);
    if (on) set.add(id); else set.delete(id);
    save(); emit();
    if (on) toast('已加入我的清单<a href="/eat/me/">去看看</a>');
    try { EatStats.ev(on ? 'fav' : 'unfav', id); } catch (e) {}
    if (sb && uid) {
      (on ? sb.from('favs').upsert({ user_id: uid, place_id: id }, { onConflict: 'user_id,place_id' })
          : sb.from('favs').delete().eq('user_id', uid).eq('place_id', id)).then(function () {}, function () {});
    }
    return on;
  }
  function btn(id, cls) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'favb ' + (cls || ''); b.dataset.fav = id; paint(b);
    b.onclick = function (e) { e.stopPropagation(); toggle(id); };
    return b;
  }

  /* account sync: only loads supabase-js when someone has signed in on this device */
  function hasSession() { try { return !!localStorage.getItem('eat-user'); } catch (e) { return false; } }
  function loadSB() {
    return new Promise(function (res, rej) {
      if (window.supabase) return res();
      var s = document.createElement('script'); s.src = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/dist/umd/supabase.min.js';
      s.onload = res; s.onerror = rej; document.head.appendChild(s);
    });
  }
  var ready = Promise.resolve();
  if (hasSession()) {
    ready = loadSB().then(function () {
      sb = supabase.createClient(SB_URL, SB_KEY, { auth: { storageKey: 'eat-user', persistSession: true } });
      return sb.auth.getSession();
    }).then(function (r) {
      var s = r && r.data && r.data.session; if (!s) return;
      uid = s.user.id; email = s.user.email || null;
      return sb.from('favs').select('place_id').then(function (q) {
        if (q.error) return;
        var remote = new Set((q.data || []).map(function (x) { return +x.place_id; }));
        var up = Array.from(set).filter(function (i) { return !remote.has(i); });
        remote.forEach(function (i) { set.add(i); });
        if (up.length) sb.from('favs').upsert(up.map(function (i) { return { user_id: uid, place_id: i }; }), { onConflict: 'user_id,place_id' }).then(function () {}, function () {});
        save(); emit();
      });
    }).catch(function () {});
  }

  window.EatFav = {
    has: function (id) { return set.has(+id); }, toggle: toggle, btn: btn,
    list: function () { return Array.from(set); }, on: function (f) { subs.push(f); },
    ready: function () { return ready; }, signedIn: function () { return !!uid; },
    client: function () { return ready.then(function () { return uid ? sb : null; }); }, email: function () { return email; }
  };
})();
