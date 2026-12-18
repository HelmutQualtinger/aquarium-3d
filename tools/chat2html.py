#!/usr/bin/env python3
"""Convert an exported chat transcript (prompt.md) into a compact, collapsible HTML page.

Usage: python3 tools/chat2html.py prompt.md [prompt.html]
Needs pandoc for the Markdown -> HTML conversion of each block.
"""
import html, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

src = Path(sys.argv[1])
dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix('.html')
lines = src.read_text(encoding='utf-8').split('\n')

HEADER = re.compile(r'^## (User|Assistant|Message from .*)\s*$')

# ---------------------------------------------------------------- split into turns (ignore headers inside code fences)
turns, cur, fence = [], None, False
for ln in lines:
    if ln.lstrip().startswith('```'):
        fence = not fence
    m = HEADER.match(ln) if not fence else None
    if m:
        cur = {'role': m.group(1), 'lines': []}
        turns.append(cur)
    elif cur is not None:
        cur['lines'].append(ln)

# ---------------------------------------------------------------- split each turn into text / thinking / tool segments
def segments(body):
    segs, buf, i = [], [], 0
    def flush():
        if any(l.strip() for l in buf):
            segs.append(('text', '\n'.join(buf)))
        buf.clear()
    while i < len(body):
        ln = body[i]
        if ln.strip() == '<thinking>':
            flush(); j = i + 1; t = []
            while j < len(body) and body[j].strip() != '</thinking>':
                t.append(body[j]); j += 1
            segs.append(('thinking', '\n'.join(t))); i = j + 1; continue
        if ln.startswith('**Tool Call:'):
            flush()
            # header may span several lines, it ends with "**"
            head = [ln[len('**Tool Call:'):].strip()]
            j = i
            while not head[-1].endswith('**') and j + 1 < len(body):
                j += 1; head.append(body[j])
            head[-1] = head[-1][:-2] if head[-1].endswith('**') else head[-1]
            # body runs until the next tool call or thinking block
            k = j + 1; out = []; f = False
            while k < len(body):
                b = body[k]
                if b.lstrip().startswith('```'):
                    f = not f
                if not f and (b.startswith('**Tool Call:') or b.strip() == '<thinking>'):
                    break
                out.append(b); k += 1
            status = ''
            for n, o in enumerate(out):
                if o.startswith('Status:'):
                    status = o.split(':', 1)[1].strip(); out.pop(n); break
            segs.append(('tool', '\n'.join(head).strip(), status, '\n'.join(out)))
            i = k; continue
        buf.append(ln); i += 1
    flush()
    return segs

for t in turns:
    t['segs'] = segments(t['lines'])

# ---------------------------------------------------------------- markdown -> html via pandoc (parallel)
jobs = {}
for t in turns:
    for s in t['segs']:
        if s[0] in ('text', 'thinking'):
            jobs[s[1]] = None
        elif s[0] == 'tool' and s[3].strip():
            jobs[s[3]] = None

def pandoc(md):
    r = subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html', '--wrap=none'], input=md, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else '<pre>' + html.escape(md) + '</pre>'

with ThreadPoolExecutor(8) as ex:
    for md, out in zip(list(jobs), ex.map(pandoc, list(jobs))):
        jobs[md] = out

# ---------------------------------------------------------------- render
def plain(md, n=140):
    s = re.sub(r'```.*?```', ' ', md, flags=re.S)
    s = re.sub(r'\|?\s*:?-{3,}:?\s*', ' ', s)  # table separator rows
    s = re.sub(r'[*_`#>|]', '', s)
    s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
    s = ' '.join(s.split())
    s = re.sub(r'^\d\d\.\d\d\.\d{4}, \d\d:\d\d Uhr\s*', '', s)  # drop leading timestamp
    return (s[:n] + '…') if len(s) > n else s

def stamp(md):
    m = re.search(r'\d\d\.\d\d\.\d{4}, (\d\d:\d\d) Uhr', md)
    return m.group(1) if m else ''

parts = []
n_user = n_asst = n_tool = 0
for idx, t in enumerate(turns):
    role = t['role']
    kind = 'user' if role == 'User' else ('asst' if role == 'Assistant' else 'msg')
    texts = [s[1] for s in t['segs'] if s[0] == 'text']
    tools = [s for s in t['segs'] if s[0] == 'tool']
    if not texts and not tools and not any(s[0] == 'thinking' for s in t['segs']):
        continue
    n_tool += len(tools)
    first = texts[0] if texts else ''
    if kind == 'user':
        n_user += 1; label = 'Du'
    elif kind == 'asst':
        n_asst += 1; label = 'Claude'
    else:
        label = 'Nachricht'
    preview = plain(first) or (f'{len(tools)} Tool-Aufruf' + ('e' if len(tools) != 1 else '') if tools else '…')
    meta = []
    if stamp(first): meta.append(stamp(first))
    if tools: meta.append(f'🔧 {len(tools)}')
    body = []
    for s in t['segs']:
        if s[0] == 'text':
            body.append(f'<div class="md">{jobs[s[1]]}</div>')
        elif s[0] == 'thinking':
            body.append(f'<details class="think"><summary>💭 Gedanken</summary><div class="md">{jobs[s[1]]}</div></details>')
        else:
            _, head, status, out = s
            first_line = head.split('\n')[0]
            short = html.escape(first_line[:120] + ('…' if len(first_line) > 120 or '\n' in head else ''))
            st = status.lower()
            badge = f'<span class="st {"ok" if st == "completed" else "err" if st == "failed" else ""}">{html.escape(status)}</span>' if status else ''
            full = f'<pre class="cmd">{html.escape(head)}</pre>' if ('\n' in head or len(first_line) > 120) else ''
            res = f'<div class="md out">{jobs[out]}</div>' if out.strip() else ''
            body.append(f'<details class="tool"><summary><code>{short}</code>{badge}</summary>{full}{res}</details>')
    text_all = html.escape(' '.join(plain(x, 100000) for x in texts).lower(), quote=True)
    parts.append(
        f'<details class="turn {kind}" data-text="{text_all}">'
        f'<summary><span class="who">{label}</span><span class="pv">{html.escape(preview)}</span>'
        f'<span class="meta">{" · ".join(meta)}</span></summary>'
        f'<div class="body">{"".join(body)}</div></details>')

title = html.escape(src.stem)
page = f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root{{--bg:#fff;--fg:#1d1f23;--mut:#6b7280;--line:#e5e7eb;--user:#eef4ff;--asst:#fff;--msg:#fff8e6;--code:#f5f6f8;--acc:#2563eb}}
@media (prefers-color-scheme:dark){{:root{{--bg:#16181c;--fg:#e6e7ea;--mut:#9aa0aa;--line:#2b2f36;--user:#1c2840;--asst:#16181c;--msg:#2b2618;--code:#1f2227;--acc:#7aa2ff}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
header{{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 14px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}}
header h1{{font-size:15px;margin:0 8px 0 0}}
header .stats{{color:var(--mut);font-size:12px;margin-right:auto}}
button,input{{font:inherit;font-size:12px;border:1px solid var(--line);background:var(--code);color:var(--fg);border-radius:4px;padding:3px 8px}}
button{{cursor:pointer}} input{{width:180px}}
main{{max-width:1000px;margin:0 auto;padding:8px 14px 40px}}
details.turn{{border:1px solid var(--line);border-radius:4px;margin:4px 0;background:var(--asst)}}
details.turn.user{{background:var(--user)}} details.turn.msg{{background:var(--msg)}}
details.turn>summary{{display:flex;gap:8px;align-items:baseline;padding:4px 10px;cursor:pointer;list-style:none;white-space:nowrap;overflow:hidden}}
details>summary::-webkit-details-marker{{display:none}}
details.turn>summary::before{{content:"▸";color:var(--mut);font-size:11px}}
details.turn[open]>summary::before{{content:"▾"}}
.who{{font-weight:600;min-width:62px}} .user .who{{color:var(--acc)}}
.pv{{overflow:hidden;text-overflow:ellipsis;flex:1;color:var(--fg)}}
.user>summary{{white-space:normal}} .user>summary .pv{{font-weight:500}}
details.turn[open]>summary .pv{{color:var(--mut)}}
.meta{{color:var(--mut);font-size:12px}}
.body{{padding:2px 12px 8px 30px;border-top:1px solid var(--line)}}
.md>:first-child{{margin-top:6px}} .md>:last-child{{margin-bottom:4px}}
.md p,.md ul,.md ol{{margin:5px 0}} .md h1,.md h2,.md h3,.md h4{{font-size:14px;margin:8px 0 4px}}
.md table{{border-collapse:collapse;margin:6px 0;font-size:13px}} .md th,.md td{{border:1px solid var(--line);padding:2px 6px;vertical-align:top}}
.md a{{color:var(--acc)}}
code{{font:12px/1.4 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--code);padding:0 3px;border-radius:3px}}
pre{{background:var(--code);padding:6px 8px;border-radius:4px;overflow:auto;max-height:340px;font:12px/1.4 ui-monospace,SFMono-Regular,Menlo,monospace}}
pre code{{background:none;padding:0}}
details.tool,details.think{{margin:3px 0;border-left:2px solid var(--line);padding-left:8px}}
details.tool>summary,details.think>summary{{cursor:pointer;color:var(--mut);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
details.tool>summary::before,details.think>summary::before{{content:"▸ ";}} details.tool[open]>summary::before,details.think[open]>summary::before{{content:"▾ "}}
.st{{margin-left:6px;font-size:11px;padding:0 5px;border-radius:3px;background:var(--code)}} .st.ok{{color:#16a34a}} .st.err{{color:#dc2626}}
.out{{font-size:13px}}
.hide{{display:none}}
</style></head><body>
<header><h1>{title}</h1><span class="stats">{n_user} Anfragen · {n_asst} Antworten · {n_tool} Tool-Aufrufe</span>
<input id="q" type="search" placeholder="Suchen…">
<button id="userOnly">Nur meine Anfragen</button>
<button id="openAll">Alle auf</button><button id="closeAll">Alle zu</button><button id="tools">Tools auf</button></header>
<main>{"".join(parts)}</main>
<script>
const T=[...document.querySelectorAll('details.turn')];
openAll.onclick=()=>T.forEach(d=>d.open=true);
closeAll.onclick=()=>document.querySelectorAll('details').forEach(d=>d.open=false);
let toolsOpen=false;
tools.onclick=()=>{{toolsOpen=!toolsOpen;tools.textContent=toolsOpen?'Tools zu':'Tools auf';document.querySelectorAll('details.tool,details.think').forEach(d=>d.open=toolsOpen);if(toolsOpen)T.forEach(d=>{{if(d.querySelector('details.tool'))d.open=true}})}};
let uo=false;
function filt(){{const q=document.getElementById('q').value.trim().toLowerCase();T.forEach(d=>{{const hit=!q||d.dataset.text.includes(q)||d.textContent.toLowerCase().includes(q);d.classList.toggle('hide',!hit||(uo&&!d.classList.contains('user')))}})}}
q.oninput=filt; userOnly.onclick=()=>{{uo=!uo;userOnly.textContent=uo?'Alles zeigen':'Nur meine Anfragen';filt()}};
</script></body></html>'''
dst.write_text(page, encoding='utf-8')
print(f'{dst}  turns={len(parts)} user={n_user} assistant={n_asst} tools={n_tool}  {dst.stat().st_size//1024} KB')
