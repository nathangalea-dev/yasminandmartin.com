#!/usr/bin/env python3
"""Turn a design export ("Wedding RSVP Site.dc.html") into the site's index.html.

Usage: tools/wire-rsvp.py "<path to exported .dc.html>" [sheet web app URL]

The design sends replies itself (name field, POST to its `sheetUrl` setting). This script only:
  - adds a page title and a no-index tag,
  - sets `sheetUrl` (the Google Apps Script web app URL ending in /exec; kept from the
    current index.html when not given),
  - makes a reply count as sent only when the sheet answers {"ok": true}, and fail when no
    sheet URL is set (the export pretends to succeed in that case, which suits a preview only),
  - pre-fills the name from a ?guest= link.
Fails loudly if the export no longer contains the markup it expects.
"""
import re, sys, pathlib

src = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')
out = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
URL_RE = r'(sheetUrl&quot;:\{&quot;editor&quot;:&quot;text&quot;,&quot;default&quot;:&quot;)(.*?)(&quot;)'
url = sys.argv[2] if len(sys.argv) > 2 else ''
if not url and out.exists():
    m = re.search(URL_RE, out.read_text(encoding='utf-8'))
    url = m.group(2) if m else ''
assert re.fullmatch(r'(https://script\.google\.com/macros/s/[\w-]+/exec)?', url), 'unexpected sheet URL: ' + url

s = src
def rep(a, b):
    global s
    assert s.count(a) == 1, ('expected exactly once', a[:70], s.count(a))
    s = s.replace(a, b)

rep('<html>\n<head>\n<meta charset="utf-8">',
    '<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Martin &amp; Yasmin · 20 March 2027</title>\n<meta name="robots" content="noindex">')

assert len(re.findall(URL_RE, s)) == 1, 'sheetUrl setting not found'
s = re.sub(URL_RE, lambda m: m.group(1) + url + m.group(3), s)

rep(".then(r => { if (!r.ok) throw new Error('send failed'); }) : new Promise(res => setTimeout(res, 700));",
    ".then(r => { if (!r.ok) throw new Error('send failed'); return r.json(); }).then(d => { if (!d || d.ok !== true) throw new Error('not saved'); }) : Promise.reject(new Error('no sheet URL'));")

old = "if (saved && saved.name) this.setState({ name: saved.name, reply: saved.reply || null }); } catch (e) {}\n"
rep(old, old + "    try { const g = (new URLSearchParams(window.location.search).get('guest') || '').trim().slice(0, 80); if (g && !this.state.name) this.setState(st => st.name ? null : { name: g }); } catch (e) {}\n")

out.write_text(s, encoding='utf-8')
print('wrote', out, '| sheet URL', 'set' if url else 'EMPTY')
