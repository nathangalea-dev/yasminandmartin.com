#!/usr/bin/env python3
"""Turn a design export ("Wedding RSVP Site.dc.html") into the site's index.html.

Usage: tools/wire-rsvp.py "<path to exported .dc.html>"
Re-applies the RSVP wiring (name field, posting replies to the Google Sheet web app,
error messages, remembered reply) and keeps the endpoint already set in index.html.
Fails loudly if the export no longer contains the markup it expects.
"""
import re, sys, pathlib

src = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')
out = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
endpoint = ''
if out.exists():
    m = re.search(r"^  endpoint = '([^']*)';", out.read_text(encoding='utf-8'), re.M)
    endpoint = m.group(1) if m else ''

s = src
def rep(a, b):
    global s
    assert s.count(a) == 1, ('expected exactly once', a[:70], s.count(a))
    s = s.replace(a, b)

rep('<html>\n<head>\n<meta charset="utf-8">',
    '<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Martin &amp; Yasmin · 20 March 2027</title>\n<meta name="robots" content="noindex">')

# Guest name from the link, or a name field when the link carries none.
old = """<div style="font-family:Italiana,serif;font-weight:400;font-size:24px;line-height:1.15">{{ guest }}</div></div>
                <button onClick="{{ accept }}\""""
rep(old, """<sc-if value="{{ hasGuest }}" hint-placeholder-val="{{ true }}"><div style="font-family:Italiana,serif;font-weight:400;font-size:24px;line-height:1.15">{{ guest }}</div></sc-if><sc-if value="{{ needsName }}" hint-placeholder-val="{{ false }}"><input ref="{{ nameRef }}" type="text" autocomplete="name" maxlength="120" aria-label="Your name" placeholder="Your name" style="display:block;box-sizing:border-box;width:184px;max-width:100%;height:36px;margin:0 auto;padding:0 6px;border:0;border-bottom:1px solid rgba(228,202,177,.8);border-radius:0;background:transparent;color:#e4cab1;text-align:center;font:400 22px/1 Italiana,serif;outline-offset:3px"></sc-if></div>
                <button onClick="{{ accept }}\"""")

# Error line under the RSVP oval (the oval itself has no room to grow).
old = """              </sc-if>
            </div>
          </div>
"""
rep(old, old + """          <sc-if value="{{ hasError }}" hint-placeholder-val="{{ false }}"><div role="alert" style="font-style:italic;margin-top:14px">{{ error }}</div></sc-if>
""")

m = re.search(r"^  state = \{ (.*reply: null,)(.*)\};$", s, re.M)
assert m, 'state line not found'
s = s[:m.start()] + """  // Google Apps Script web app URL (ends in /exec). Replies are added to the sheet behind it.
  endpoint = '%s';
  state = { %s name: '', error: '',%s};
  nameRef = React.createRef();""" % (endpoint, m.group(1), m.group(2)) + s[m.end():]

rep("""  componentDidMount() {
""", """  componentDidMount() {
    try {
      const saved = JSON.parse(localStorage.getItem(this.storeKey()) || 'null');
      if (saved && (saved.reply === 'yes' || saved.reply === 'no')) this.setState({ reply: saved.reply, name: String(saved.name || '') });
    } catch (e) {}
""")

m = re.search(r"^  guest\(\) \{\n.*?\n  \}\n", s, re.M | re.S)
assert m and 'guestNames' in m.group(0), 'guest() method not found'
a, b = m.start(), m.end()
s = s[:a] + """  urlGuest() {
    try { return (new URLSearchParams(window.location.search).get('guest') || '').trim(); } catch (e) { return ''; }
  }
  guest() { return this.urlGuest() || this.state.name || ''; }
  storeKey() { return 'rsvp:' + this.urlGuest(); }
  forget() { try { localStorage.removeItem(this.storeKey()); } catch (e) {} }
  respond(reply) {
    const typed = this.nameRef.current ? this.nameRef.current.value.trim() : '';
    const name = this.urlGuest() || typed || this.state.name;
    if (!name) { this.setState({ error: 'Please enter your name first.' }); return; }
    if (!this.endpoint) { this.setState({ name, error: 'RSVP is not open yet. Please check back soon.' }); return; }
    this.setState({ reply, name, error: '' });
    try { localStorage.setItem(this.storeKey(), JSON.stringify({ reply, name })); } catch (e) {}
    fetch(this.endpoint, { method: 'POST', body: JSON.stringify({ guest: name, reply }) })
      .then(r => r.json())
      .then(d => { if (!d || !d.ok) throw new Error('not saved'); })
      .catch(() => {
        this.forget();
        this.setState({ reply: null, error: 'Sorry, we could not send your reply. Please try again.' });
      });
  }
""" + s[b:]

rep("""      accept: () => this.setState({ reply: 'yes' }),
      decline: () => this.setState({ reply: 'no' }),
      reset: () => this.setState({ reply: null }),""", """      hasGuest: !!this.urlGuest(), needsName: !this.urlGuest(), nameRef: this.nameRef,
      error: s.error, hasError: !!s.error,
      accept: () => this.respond('yes'),
      decline: () => this.respond('no'),
      reset: () => { this.forget(); this.setState({ reply: null, error: '' }); },""")

out.write_text(s, encoding='utf-8')
print('wrote', out, '| endpoint', 'set' if endpoint else 'EMPTY')
