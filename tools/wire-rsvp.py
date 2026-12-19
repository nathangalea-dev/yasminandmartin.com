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
  - plays assets/flying.mp3 when the card is opened, if that file exists.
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

# Music: when assets/flying.mp3 sits beside index.html, opening the card (the click on the oval) starts it.
if (out.parent / 'assets' / 'flying.mp3').exists():
    old = "if (this.opening || this.state.open) return;\n    this.opening = true;\n"
    rep(old, old + "    try { if (!this.music) this.music = new Audio(new URL('assets/flying.mp3', window.location.href.split(/[?#]/)[0]).href); this.music.play().catch(() => {}); } catch (e) {}\n")

out.write_text(s, encoding='utf-8')
print('wrote', out, '| sheet URL', 'set' if url else 'EMPTY')
