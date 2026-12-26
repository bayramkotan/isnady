// isnady.net — the light and dark theme, kept per browser
function isnadyTheme() {
  var d = document.documentElement;
  var dark = d.dataset.theme ? d.dataset.theme === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
  d.dataset.theme = dark ? 'light' : 'dark';
  try { localStorage.setItem('theme', d.dataset.theme); } catch (e) {}
}

// the install commands: copy one with a click
document.querySelectorAll('[data-copy]').forEach(function (b) {
  b.addEventListener('click', function () {
    var text = b.dataset.copy, was = b.textContent;
    function done() { b.textContent = b.dataset.done || was; setTimeout(function () { b.textContent = was; }, 1600); }
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
  });
});

// pip · cargo · npm: one command shown at a time
document.querySelectorAll('.pkg').forEach(function (box) {
  box.querySelectorAll('[data-pkg]').forEach(function (b) {
    b.addEventListener('click', function () {
      box.querySelectorAll('[data-pkg]').forEach(function (x) { x.setAttribute('aria-selected', String(x === b)); });
      box.querySelectorAll('[data-pkg-pane]').forEach(function (x) { x.hidden = x.dataset.pkgPane !== b.dataset.pkg; });
    });
  });
});

// the app's screens: light or dark
document.querySelectorAll('.seg-tabs [data-show]').forEach(function (b) {
  b.addEventListener('click', function () {
    var want = b.dataset.show;
    b.parentNode.querySelectorAll('[data-show]').forEach(function (x) { x.setAttribute('aria-selected', String(x === b)); });
    document.querySelectorAll('.strip[data-scheme]').forEach(function (s) { s.hidden = s.dataset.scheme !== want; });
    eagerShots();
  });
});

// the phones in the side-scrolling strips: lazy images there were left blank in some browsers until the strip was
// scrolled by hand, and the dark strip (hidden at first) waited for the same; once the page is in, load them all
function eagerShots() {
  document.querySelectorAll('.strip img[loading="lazy"], .langs-phones img[loading="lazy"], .roads-band img[loading="lazy"]').forEach(function (i, n) {
    setTimeout(function () { i.loading = 'eager'; }, 40 * n);
  });
}
if (document.readyState === 'complete') setTimeout(eagerShots, 300);
else window.addEventListener('load', function () { setTimeout(eagerShots, 300); });

// seyyid lineages (SEY1): one more father, one more document — copied from the page's templates
(function () {
  var people = document.getElementById('sy-people');
  if (!people) return;
  var pt = document.getElementById('sy-person-t'), dt = document.getElementById('sy-doc-t');
  var np = people.querySelectorAll('.sy-p').length;
  function bindDocs(p) {
    var b = p.querySelector('[data-add-doc]');
    if (!b) return;
    b.onclick = function () {
      var box = p.querySelector('.sy-docs'), n = box.querySelectorAll('.sy-doc').length;
      if (n >= 6) return;
      box.insertAdjacentHTML('beforeend', dt.innerHTML.split('__P__').join(p.dataset.p).split('__D__').join(String(n)));
    };
  }
  people.querySelectorAll('.sy-p').forEach(bindDocs);
  document.getElementById('sy-add-person').onclick = function () {
    if (np >= 60) return;
    people.insertAdjacentHTML('beforeend', pt.innerHTML.split('__P__').join(String(np)));
    var p = people.lastElementChild;
    np++;
    bindDocs(p);
    var first = p.querySelector('input');
    if (first) first.focus();
  };
})();

// the language picker closes on a click outside it and on Escape
(function () {
  var pick = document.querySelector('.lang-pick');
  if (!pick) return;
  document.addEventListener('click', function (e) { if (pick.open && !pick.contains(e.target)) pick.open = false; });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && pick.open) { pick.open = false; pick.querySelector('summary').focus(); }
  });
})();

// 0.0.30: a link to a hadith's pane (#pane-roads …) opens it
(function () {
  const m = /^#pane-(text|chain|years|roads)$/.exec(location.hash);
  if (!m) return;
  const r = document.getElementById('pane-' + m[1]);
  if (r) { r.checked = true; const t = document.querySelector('.pane-tabs'); if (t) t.scrollIntoView({ block: 'start' }); }
})();

// /cli: the terminal plays real sessions of iy, as fiqhboard.com/cli.html (0.0.72): a tab each; the command typed,
// its answer line by line, the next after a while; a tab clicked, the wheel turned or the page hidden stops the play.
(function () {
  var data = document.getElementById('term-data');
  var body = document.querySelector('.term-body');
  var tabs = document.querySelector('.term-tabs');
  if (!data || !body || !tabs) return;
  var sessions;
  try { sessions = JSON.parse(data.textContent); } catch (e) { return; }
  if (!sessions || !sessions.length) return;
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var playing = true, timer = null;
  function label(command) {
    return command.split(/\s+/)[1] || command;
  }
  function show(index, animate) {
    clearTimeout(timer);
    var s = sessions[index];
    tabs.querySelectorAll('button').forEach(function (b, i) { b.setAttribute('aria-selected', String(i === index)); });
    body.scrollTop = 0;
    body.classList.remove('done');
    var cmd = document.createElement('span'); cmd.className = 'cmd';
    var out = document.createElement('span'); out.className = 'out';
    body.replaceChildren(cmd, document.createTextNode('\n'), out);
    var lines = s.html.split('\n');
    var next = function (ms) { if (playing && !reduced) timer = setTimeout(function () { show((index + 1) % sessions.length, true); }, ms); };
    if (!animate || reduced) { cmd.textContent = s.command; out.innerHTML = lines.join('\n'); next(7000); return; }
    var caret = document.createElement('span'); caret.className = 'caret';
    var i = 0;
    cmd.after(caret);
    var start = function () { timer = setTimeout(type, 650); };   // the prompt and its caret a moment first
    var type = function () {
      cmd.textContent = s.command.slice(0, ++i);
      if (i < s.command.length) { timer = setTimeout(type, 28 + Math.random() * 40); return; }
      timer = setTimeout(function () { caret.remove(); reveal(0); }, 420);
    };
    var reveal = function (n) {
      out.innerHTML = lines.slice(0, n + 1).join('\n');
      body.scrollTop = body.scrollHeight;   // the newest line in sight, as in a terminal
      if (n + 1 < lines.length) { timer = setTimeout(function () { reveal(n + 1); }, 45); return; }
      next(6500);
    };
    start();
  }
  sessions.forEach(function (s, i) {
    var b = document.createElement('button');
    b.type = 'button'; b.setAttribute('role', 'tab'); b.textContent = label(s.command);
    b.addEventListener('click', function () { playing = false; show(i, false); });
    tabs.appendChild(b);
  });
  body.addEventListener('wheel', function () { playing = false; clearTimeout(timer); }, { passive: true });
  document.addEventListener('visibilitychange', function () { if (document.hidden) { playing = false; clearTimeout(timer); } });
  show(0, true);
})();
