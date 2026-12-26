"""Local, standard-library dashboard. Run: python app.py"""
import argparse
import html
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from engine import run

NUMBER = 155
TITLE = 'Vision Defect Segmentation'
DESCRIPTION = 'Synthetic pixel mask threshold and intersection-over-union'
ACCENT = '#f5c76d'

def esc(x): return html.escape(str(x), quote=True)

def render(scenario=2, view='overview', static=False):
    if scenario not in (1,2,3): raise ValueError('Scenario must be 1, 2 or 3')
    data=run(scenario)
    labels=data['chart']; points=data['points']; rows=data['rows']; cols=data['columns']
    metric_html=''.join(f'<article class="metric"><span>{esc(a)}</span><strong>{esc(b)}</strong><small>{esc(c)}</small></article>' for a,b,c in data['metrics'])
    vals=[float(v) for _,a,b in points for v in (a,b)];lo=min(0,min(vals));hi=max(0,max(vals));span=max(1e-9,hi-lo);zero=100*(0-lo)/span
    def bar(v,cls):
        p=100*(v-lo)/span; bottom=min(zero,p);height=max(.35,abs(p-zero));return f'<i class="{cls}" style="bottom:{bottom:.3f}%;height:{height:.3f}%" title="{esc(round(v,4))}"></i>'
    bars=''.join(f'<div class="group"><div class="bars">{bar(a,"baseline")}{bar(b,"candidate")}</div><div class="tick">{esc(label)}</div></div>' for label,a,b in points)
    table='<table><thead><tr>'+''.join(f'<th>{esc(h)}</th>' for h in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{esc(v)}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'
    home='index.html' if static else f'/?scenario={scenario}';detail='details.html' if static else f'/?scenario={scenario}&view=details'
    controls='' if static else f'<form action="/" method="get"><label for="scenario">Scenario</label><select id="scenario" name="scenario">'+''.join(f'<option value="{s}" {"selected" if s==scenario else ""}>Scenario {s}</option>' for s in (1,2,3))+f'</select><input type="hidden" name="view" value="{esc(view)}"><button type="submit">Run analysis</button></form>'
    content=f'''<section class="metrics">{metric_html}</section><section class="panel"><div class="paneltop"><div><h2>{esc(labels[0])}</h2><p>Deterministic results · scenario {scenario}</p></div><div class="legend"><span><b class="baseline"></b>{esc(labels[1])}</span><span><b class="candidate"></b>{esc(labels[2])}</span></div></div><div class="plot"><div class="axis"><span>{hi:.2f}</span><span>{(hi+lo)/2:.2f}</span><span>{lo:.2f}</span></div><div class="chart" style="--zero:{zero:.3f}%">{bars}</div></div><div class="foot"><span>{len(points)} chart points</span><a href="{detail}">Inspect full result table →</a></div></section>''' if view=='overview' else f'''<section class="panel"><div class="paneltop"><div><h2>Run details</h2><p>{len(rows)} observations · scenario {scenario}</p></div><a href="{home}">Back to overview</a></div><div class="tablewrap">{table}</div></section>'''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(TITLE)}</title><style>
:root{{--accent:{ACCENT};--bg:#10151f;--panel:#191f2b;--line:#2d3545;--text:#e9edf4;--muted:#aab4c7}}*{{box-sizing:border-box}}body{{background:var(--bg);color:var(--text);font-family:system-ui,Segoe UI,sans-serif;margin:0;font-size:15px}}header{{border-bottom:1px solid var(--line);padding:19px 40px;display:flex;justify-content:space-between;align-items:center}}header strong{{font-size:17px}}header span{{color:var(--muted);font-size:12px}}main{{max-width:1440px;margin:auto;padding:36px 40px 44px}}.kicker{{font-size:12px;color:var(--accent);font-weight:700;letter-spacing:.11em}}h1{{font-size:36px;letter-spacing:-1px;margin:8px 0}}h2{{font-size:20px;margin:0 0 5px}}p{{color:var(--muted);margin:0;line-height:1.55}}.head{{display:flex;align-items:end;justify-content:space-between;gap:22px}}form{{display:flex;align-items:center;gap:8px;white-space:nowrap}}select,button{{border:1px solid var(--line);background:#222b3b;color:var(--text);padding:9px 12px;border-radius:7px}}button{{background:var(--accent);color:#10212b;font-weight:700;cursor:pointer}}nav{{display:flex;gap:19px;border-bottom:1px solid var(--line);margin:28px 0 24px}}nav a{{padding:12px 2px;color:var(--muted);text-decoration:none}}nav a.active{{color:var(--accent);border-bottom:2px solid var(--accent);font-weight:700}}a{{color:var(--accent)}}.metrics{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:20px}}.metric,.panel,.note{{background:var(--panel);border:1px solid var(--line);border-radius:12px}}.metric{{padding:20px;min-height:133px;display:flex;flex-direction:column;gap:9px}}.metric span{{color:var(--muted);font-weight:600;font-size:13px}}.metric strong{{font-size:clamp(18px,2.2vw,29px);color:var(--accent);letter-spacing:-.7px;overflow-wrap:anywhere}}.metric small{{font-size:12px;color:var(--muted)}}.panel{{padding:23px}}.paneltop{{display:flex;justify-content:space-between;align-items:center;gap:15px;margin-bottom:26px}}.legend{{display:flex;gap:18px;flex-wrap:wrap;font-size:12px;color:var(--muted)}}.legend span{{display:flex;align-items:center;gap:7px}}.legend b{{display:inline-block;width:12px;height:12px;border-radius:3px}}.baseline{{background:#64748b}}.candidate{{background:var(--accent)}}.plot{{display:flex;gap:10px;height:266px}}.axis{{display:flex;flex-direction:column;justify-content:space-between;color:var(--muted);font-size:11px;width:65px;text-align:right;padding-bottom:30px}}.chart{{display:flex;gap:4px;align-items:stretch;flex:1;min-width:0;position:relative;background:repeating-linear-gradient(to top,transparent 0,transparent calc(25% - 1px),#364053 calc(25% - 1px),#364053 25%);background-size:100% calc(100% - 30px);background-repeat:no-repeat}}.group{{flex:1;min-width:0;display:flex;flex-direction:column}}.bars{{position:relative;height:calc(100% - 30px);display:flex;gap:2px}}.bars:before{{content:'';position:absolute;bottom:var(--zero);border-top:1px solid #8491a6;width:100%;z-index:1}}.bars i{{position:absolute;width:43%;border-radius:2px 2px 0 0}}.bars i:first-child{{left:4%}}.bars i:nth-child(2){{right:4%}}.tick{{font-size:10px;color:var(--muted);padding-top:8px;text-align:center;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}.foot{{display:flex;justify-content:space-between;color:var(--muted);font-size:12px;border-top:1px solid var(--line);padding-top:13px;margin-top:10px}}.note{{padding:17px 20px;margin-top:20px}}.note strong{{color:var(--accent);display:block;margin-bottom:5px;font-size:12px;text-transform:uppercase;letter-spacing:.08em}}.note p{{font-size:13px}}.tablewrap{{overflow:auto;max-height:550px}}table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}}th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);font-size:13px}}th{{position:sticky;top:0;background:#232c3b;color:var(--muted);font-size:12px}}tr:nth-child(even){{background:#1d2635}}footer{{margin-top:22px;color:var(--muted);font-size:12px}}@media(max-width:800px){{header,main{{padding:20px}}.head,.paneltop{{align-items:flex-start;flex-direction:column}}.metrics{{grid-template-columns:repeat(2,1fr)}}h1{{font-size:28px}}.plot{{height:210px}}.axis{{width:40px}}}}
</style></head><body><header><strong>G / Applied AI Labs</strong><span>PROJECT {NUMBER} · PYTHON STANDARD LIBRARY · SYNTHETIC DATA</span></header><main><div class="head"><div><div class="kicker">ENGINEERING LAB / {NUMBER}</div><h1>{esc(TITLE)}</h1><p>{esc(DESCRIPTION)}</p></div>{controls}</div><nav><a class="{'active' if view=='overview' else ''}" href="{home}">Overview</a><a class="{'active' if view=='details' else ''}" href="{detail}">Run details</a></nav>{content}<aside class="note"><strong>Scope & assumptions</strong><p>{esc(data['note'])}</p></aside><footer>Girish Vuyyuru · MIT License · Demo scenario {scenario}</footer></main></body></html>'''

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url=urlsplit(self.path); q=parse_qs(url.query)
        if url.path not in ('/','/api/results'):
            self.send_error(404);return
        try:
            scenario=int(q.get('scenario',['2'])[0]);view=q.get('view',['overview'])[0]
            if scenario not in (1,2,3) or view not in ('overview','details'):raise ValueError()
            output=json.dumps(run(scenario)) if url.path=='/api/results' else render(scenario,view)
        except (ValueError,TypeError):self.send_error(400,'Invalid scenario or view');return
        self.send_response(200);self.send_header('Content-Type','application/json; charset=utf-8' if url.path=='/api/results' else 'text/html; charset=utf-8');self.end_headers();self.wfile.write(output.encode('utf-8'))

def export(directory,scenario):
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    for name,view in [('index.html','overview'),('details.html','details')]:
        (directory/name).write_text(render(scenario,view,static=True),encoding='utf-8')
    (directory/'results.json').write_text(json.dumps(run(scenario),indent=2),encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8501);parser.add_argument('--scenario',type=int,choices=(1,2,3),default=2);parser.add_argument('--export',metavar='DIR');args=parser.parse_args()
    if args.export:export(args.export,args.scenario)
    else:
        print(f'{TITLE}: http://127.0.0.1:{args.port}/',flush=True)
        with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
            try:server.serve_forever()
            except KeyboardInterrupt:pass
