#!/usr/bin/env python3
"""Turn a design export into the site's index.html.

Usage: tools/wire-rsvp.py "<path to export>" [sheet web app URL] [reply-by date]

The reply-by date (e.g. "1st March") overrides the export's own `rsvpDeadline` for this build only;
leave it out to keep what the design says. Pass "" as the URL to keep the current one.

The export is either the loose "Wedding RSVP Site.dc.html" (needs support.js and assets/ beside
index.html) or the single-file "... - Wedding RSVP Site.html" (everything packed inside it; the
page is stored there as a JSON string, so the same edits are applied in JSON-escaped form).

The design sends replies itself (name field, POST to its `sheetUrl` setting). This script only:
  - adds a page title and a no-index tag,
  - sets `sheetUrl` (the Google Apps Script web app URL ending in /exec; kept from the
    current index.html when not given),
  - makes a reply count as sent only when the sheet answers {"ok": true}, and fail when no
    sheet URL is set (the export pretends to succeed in that case, which suits a preview only),
  - pre-fills the name from a ?guest= link,
  - plays assets/flying.mp3 when the card is opened, if that file exists, and adds a round
    music on/off button in the bottom right corner,
  - rewords the three questions (FAQS below),
  - puts the sketches tools/chapel.png and tools/palazzo.png above the two venues,
  - makes the name hint and the decline button easier to read on the olive oval.
Fails loudly if the export no longer contains the markup it expects.
"""
import json, re, sys, pathlib

src = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')
out = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
URL_RE = r'(sheetUrl&quot;:\{&quot;editor&quot;:&quot;text&quot;,&quot;default&quot;:&quot;)(.*?)(&quot;)'
url = sys.argv[2] if len(sys.argv) > 2 else ''
if not url and out.exists():
    m = re.search(URL_RE, out.read_text(encoding='utf-8'))
    url = m.group(2) if m else ''
assert re.fullmatch(r'(https://script\.google\.com/macros/s/[\w-]+/exec)?', url), 'unexpected sheet URL: ' + url

s = src
packed = '<script type="__bundler/template">' in s
TITLE = '<title>Martin &amp; Yasmin · 20 March 2027</title>'
ROBOTS = '<meta name="robots" content="noindex">'
def esc(x):
    """Spell x the way it appears inside the packed page's JSON string."""
    return json.dumps(x, ensure_ascii=False)[1:-1].replace('</', '<\\u002F') if packed else x
def rep(a, b, raw=False):
    global s
    if not raw: a, b = esc(a), esc(b)
    assert s.count(a) == 1, ('expected exactly once', a[:70], s.count(a))
    s = s.replace(a, b)

if packed:
    rep('<html>\n<head>\n  <meta charset="utf-8">', '<html lang="en">\n<head>\n  <meta charset="utf-8">\n  ' + ROBOTS, raw=True)
    rep('<title>Bundled Page</title>', TITLE, raw=True)
    rep('<html><head><script data-packed-page=', '<html lang="en"><head>' + TITLE + ROBOTS + '<script data-packed-page=')
else:
    rep('<html>\n<head>\n<meta charset="utf-8">',
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n' + TITLE + '\n' + ROBOTS)

assert len(re.findall(URL_RE, s)) == 1, 'sheetUrl setting not found'
s = re.sub(URL_RE, lambda m: m.group(1) + url + m.group(3), s)

deadline = sys.argv[3] if len(sys.argv) > 3 else None
if deadline is not None:
    DL_RE = r'(rsvpDeadline&quot;:\{&quot;editor&quot;:&quot;text&quot;,&quot;default&quot;:&quot;)(.*?)(&quot;)'
    assert re.fullmatch(r'[\w ,.-]*', deadline), 'unexpected deadline text: ' + deadline
    assert len(re.findall(DL_RE, s)) == 1, 'rsvpDeadline setting not found'
    s = re.sub(DL_RE, lambda m: m.group(1) + deadline + m.group(3), s)

rep(".then(r => { if (!r.ok) throw new Error('send failed'); }) : new Promise(res => setTimeout(res, 700));",
    ".then(r => { if (!r.ok) throw new Error('send failed'); return r.json(); }).then(d => { if (!d || d.ok !== true) throw new Error('not saved'); }) : Promise.reject(new Error('no sheet URL'));")

old = "if (saved && saved.name) this.setState({ name: saved.name, reply: saved.reply || null }); } catch (e) {}\n"
rep(old, old + "    try { const g = (new URLSearchParams(window.location.search).get('guest') || '').trim().slice(0, 80); if (g && !this.state.name) this.setState(st => st.name ? null : { name: g }); } catch (e) {}\n")

# Questions: wording agreed with the couple on 2026-12-19. Remove a pair once the design itself carries it.
FAQS = [
    ('What time should I arrive?', 'When should we arrive?'),
    ('The ceremony begins at 4:00 PM. Please arrive a little earlier to find your seat.',
     'The ceremony begins at 4:00 PM. Kindly arrive a little before, so that everyone is seated in good time.'),
    ('How do I get to the reception?', 'Where is the reception?'),
    ('Palazzo Guarena is also in Qrendi, a few minutes from the chapel by car.',
     'The celebration continues at Palazzo Guarena, also in Qrendi, a few minutes by car from the chapel.'),
    ('Can I bring a guest?', 'May I bring a guest?'),
    ('Places are reserved for the guests named on your invitation.',
     'We have reserved places for the guests named on each invitation, and we look forward to celebrating with every one of you.'),
]
for a, b in FAQS:
    if b not in s: rep(a, b)

# Easier to read on the olive oval: the name hint, the decline button, and both buttons while they wait for a name.
rep('input::placeholder{color:rgba(228,202,177,.75);font-style:italic}', 'input::placeholder{color:#f6ead9;opacity:1;font-style:italic}')
rep('.btn.idle{opacity:.45;pointer-events:none}', '.btn.idle{opacity:.8;pointer-events:none}')
rep('margin:0 auto;background:transparent;color:#e4cab1" style-hover="background:rgba(228,202,177,.16)">{{ declineLabel }}',
    'margin:0 auto;background:rgba(60,27,34,.22);color:#f6ead9;border-color:#f6ead9" style-hover="background:rgba(60,27,34,.4)">{{ declineLabel }}')

# Venue drawings: one above each venue's details. The PNGs are cream line art on a transparent ground,
# cut from the couple's sketch image by tools/cut-sketches.py, and are packed into the page itself.
import base64
tools = pathlib.Path(__file__).resolve().parent
for png, w, h, anchor in [('chapel.png', 640, 400, '<div style="font-style:italic;font-size:1.12em">Wedding Ceremony</div>'),
                          ('palazzo.png', 640, 392, '<div style="font-style:italic;font-size:1.12em;text-wrap:balance">followed by a reception at</div>')]:
    uri = 'data:image/png;base64,' + base64.b64encode((tools / png).read_bytes()).decode()
    rep(anchor, '<img src="%s" alt="" width="%d" height="%d" style="display:block;width:min(340px,100%%);height:auto;margin:0 auto 10px">' % (uri, w, h) + anchor)

# Music: when assets/flying.mp3 sits beside index.html, opening the card (the click on the oval) starts it,
# and a round button fixed in the bottom right corner turns it off and on again.
if (out.parent / 'assets' / 'flying.mp3').exists():
    old = "if (this.opening || this.state.open) return;\n    this.opening = true;\n"
    rep(old, old + """    try {
      if (!this.music) {
        const m = this.music = new Audio(new URL('assets/flying.mp3', window.location.href.split(/[?#]/)[0]).href);
        const b = document.createElement('button');
        b.type = 'button';
        b.style.cssText = 'position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom, 0px));z-index:60;width:44px;height:44px;padding:0;border:1px solid #e4cab1;border-radius:50%;background:rgba(60,27,34,.85);color:#e4cab1;cursor:pointer;display:flex;align-items:center;justify-content:center;opacity:0;transition:opacity .8s ease';
        const draw = () => {
          const on = !m.paused && !m.ended, label = on ? 'Turn music off' : 'Turn music on';
          b.setAttribute('aria-label', label); b.title = label;
          b.innerHTML = '<svg width="22" height="22" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8.5h3.2L11 4.8v12.4L6.2 13.5H3z"/>' + (on ? '<path d="M14 8.2a4 4 0 0 1 0 5.6M16.4 5.8a7.4 7.4 0 0 1 0 10.4"/>' : '<path d="M14.5 8.5l5 5M19.5 8.5l-5 5"/>') + '</svg>';
        };
        b.addEventListener('click', () => { if (m.paused || m.ended) m.play().catch(() => {}); else m.pause(); });
        ['play', 'playing', 'pause', 'ended'].forEach(ev => m.addEventListener(ev, draw));
        draw(); document.body.appendChild(b); setTimeout(() => { b.style.opacity = '1'; }, 60);
      }
      this.music.play().catch(() => {});
    } catch (e) {}
""")

out.write_text(s, encoding='utf-8')
print('wrote', out, '| sheet URL', 'set' if url else 'EMPTY')
