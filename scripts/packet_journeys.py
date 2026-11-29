"""Render the original, self-contained packet-journey companion lesson."""
import html
import json
import re
from pathlib import Path

NAMES = ["home-bootstrap", "local-file-transfer", "slack-message", "email-message"]
LAYER_NAMES = [
    ("l7", "7", "Application", "What the applications mean"),
    ("l6", "6", "Presentation", "Encoding and protection"),
    ("l5", "5", "Session", "Conversation and identity"),
    ("l4", "4", "Transport", "Ports, segments and delivery"),
    ("l3", "3", "Network", "Addresses, routes and NAT"),
    ("l2", "2", "Data link", "Local frames and MACs"),
    ("l1", "1", "Physical", "Signals on the medium"),
]


def esc(value):
    return html.escape(str(value), quote=True)


def prose(value):
    text = re.sub(r"\x60([^\x60]+)\x60", r"<code>\1</code>", esc(value))
    return "".join("<p>" + p.replace("\n", "<br>") + "</p>" for p in text.split("\n\n") if p.strip())


def load_journeys(root):
    journeys = []
    for name in NAMES:
        path = root / "curriculum" / "examples" / (name + ".json")
        journey = json.loads(path.read_text())
        if journey["id"] != name:
            raise ValueError("Journey id must match filename: " + name)
        seen = set()
        if not journey["steps"]:
            raise ValueError("Journey has no steps: " + name)
        for step in journey["steps"]:
            if not re.fullmatch(r"[a-z0-9-]+", step["id"]) or step["id"] in seen:
                raise ValueError("Invalid or duplicated step: " + name)
            seen.add(step["id"])
            for field in ["title", "from", "to", "purpose", "wire", "result", "visibility"]:
                if not isinstance(step.get(field), str) or not step[field].strip():
                    raise ValueError("Missing " + field + ": " + name + "/" + step["id"])
            if not isinstance(step.get("route"), list) or len(step["route"]) < 2:
                raise ValueError("Packet route must show endpoints: " + name)
            if set(step["layers"]) != {layer[0] for layer in LAYER_NAMES}:
                raise ValueError("Every step must explain all seven layer positions: " + name)
            if any(not isinstance(value, str) or not value.strip() for value in step["layers"].values()):
                raise ValueError("Empty layer description: " + name)
        journeys.append(journey)
    return journeys


STYLE = r"""
:root{--bg:#faf9f7;--surface:#fff;--soft:#f0ebe5;--ink:#2d2b28;--muted:#6b6560;--line:#d9d2cb;--accent:#a94e32;--accent-soft:#f9e8e0;--code:#242320;--code-ink:#f1ece6;--blue:#28658e;--green:#316b45;--shadow:0 8px 30px rgba(34,29,24,.06)}
[data-theme=dark]{--bg:#1a1915;--surface:#252220;--soft:#302c28;--ink:#e8e2dc;--muted:#b4aba1;--line:#51483f;--accent:#f0a181;--accent-soft:#392820;--code:#12120f;--code-ink:#f1ece6;--blue:#86bedf;--green:#93c6a0;--shadow:none}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:100px}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
a{color:var(--accent);text-underline-offset:3px}button,select{font:inherit}button,a,summary{touch-action:manipulation}button{cursor:pointer}button:disabled{cursor:default;opacity:.45}
button:focus-visible,a:focus-visible,summary:focus-visible,select:focus-visible,[tabindex]:focus-visible{outline:3px solid var(--accent);outline-offset:4px}
button{color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 16px}h1,h2,h3,h4,p{margin:0}h1,h2,h3,h4{line-height:1.22}h1{font-size:clamp(2.1rem,4vw,3.3rem);letter-spacing:-.04em;max-width:700px}h2{font-size:clamp(1.5rem,3vw,2rem)}h3{font-size:1.2rem}p+p{margin-top:12px}
.topbar{max-width:1360px;margin:auto;padding:18px 30px;display:flex;align-items:center;justify-content:space-between;gap:20px;border-bottom:1px solid var(--line)}.topbar a{font-weight:650;text-decoration:none}.topbar span{font-size:.88rem;color:var(--muted)}.topbar button{width:44px;height:44px;padding:0;font-size:1.25rem}
.page{max-width:1360px;margin:auto;padding:36px 30px 70px}.eyebrow{font-size:.76rem;text-transform:uppercase;letter-spacing:.14em;font-weight:750;color:var(--accent);margin-bottom:10px}
.lead{font-size:1.1rem;color:var(--muted);margin-top:18px;max-width:800px}.hero{display:grid;grid-template-columns:minmax(280px,.8fr) minmax(0,1.2fr);gap:32px;align-items:center}.hero-copy{padding-bottom:16px}
.facts{display:flex;gap:20px;flex-wrap:wrap;margin-top:24px}.fact strong{display:block;font-size:1.35rem;color:var(--accent)}.fact span{font-size:.85rem;color:var(--muted)}
.topology{border:1px solid var(--line);background:var(--surface);border-radius:18px;padding:14px;box-shadow:var(--shadow)}.topology svg{width:100%;height:auto;display:block}.topology figcaption{font-size:.78rem;color:var(--muted);margin:8px 4px 0}.topology figure{margin:0}
.network-node{fill:var(--surface);stroke:var(--line);stroke-width:1.5}.network-router{fill:var(--accent-soft);stroke:var(--accent)}.network-text{fill:var(--ink);font:600 15px system-ui,sans-serif}.network-small{fill:var(--muted);font:12px system-ui,sans-serif}.network-line{stroke:var(--blue);stroke-width:2;fill:none}.network-wifi{stroke-dasharray:7 5}.topology-mobile{display:none}
.orientation{margin-top:25px;border:1px solid var(--line);border-radius:12px;background:var(--surface);padding:15px 20px}.orientation summary{font-weight:650;cursor:pointer}.orientation[open] summary{margin-bottom:14px}.orientation p,.orientation li{font-size:.94rem}.orientation ul{padding-left:20px;margin:12px 0}.orientation li+li{margin-top:8px}
.scenario-tabs{position:sticky;top:0;z-index:20;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;padding:15px 0;background:var(--bg);margin:26px 0 20px;border-bottom:1px solid var(--line)}
.scenario-link{display:flex;gap:10px;align-items:center;padding:12px 14px;border:1px solid var(--line);border-radius:11px;color:var(--ink);background:var(--surface);text-decoration:none;font-size:.95rem;font-weight:650}.scenario-link span{font-size:.78rem;width:25px;height:25px;display:grid;place-items:center;border-radius:50%;background:var(--soft);flex-shrink:0}.scenario-link[aria-current=true]{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.journey-heading{display:flex;gap:18px;justify-content:space-between;align-items:flex-start}.journey-intro{max-width:920px;margin:12px 0 18px;color:var(--muted)}
.assumptions{margin:18px 0;border:1px solid var(--line);border-radius:10px;padding:12px 16px;background:var(--surface)}.assumptions summary{cursor:pointer;font-size:.9rem;font-weight:650}.assumptions ul{padding-left:20px;margin:12px 0 0}.assumptions li{font-size:.9rem;margin:7px 0}
.journey-layout{display:grid;grid-template-columns:250px minmax(0,1fr);gap:24px;align-items:start;margin-top:24px}.step-nav{position:sticky;top:98px;border:1px solid var(--line);border-radius:12px;background:var(--surface);max-height:calc(100vh - 118px);overflow:auto;padding:12px}.step-nav h3{font-size:.8rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);padding:5px 9px 12px}.step-list{list-style:none;padding:0;margin:0}.step-list li+li{margin-top:4px}
.step-link{display:flex;align-items:flex-start;gap:9px;border:1px solid transparent;border-radius:8px;padding:9px;color:var(--ink);text-decoration:none;font-size:.87rem;line-height:1.45}.step-link .number{min-width:22px;height:22px;display:grid;place-items:center;background:var(--soft);border-radius:6px;font-size:.75rem;font-weight:700}.step-link[aria-current=step]{background:var(--accent-soft);border-color:var(--accent);font-weight:650}.step-link[aria-current=step] .number{color:var(--accent)}
.step-panel{scroll-margin-top:100px;min-width:0}.step-topline{display:flex;justify-content:space-between;gap:15px;align-items:center;margin-bottom:11px}.step-count{font-size:.8rem;font-weight:700;color:var(--accent)}.step-topline button{font-size:.8rem;padding:6px 10px}.purpose{font-size:1.02rem;line-height:1.75;margin:15px 0 18px}.packet-route{list-style:none;display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:15px;margin:18px 0 22px;background:var(--soft);border-radius:12px}.packet-route li{display:flex;gap:10px;align-items:center;font-size:.88rem;font-weight:650}.packet-route li+li:before{content:"→";font-size:1.2rem;color:var(--accent)}.packet-route li span{padding:5px 9px;background:var(--surface);border:1px solid var(--line);border-radius:7px}
.layer-box{border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--surface)}.layer-heading{padding:15px 18px;background:var(--soft);display:flex;flex-wrap:wrap;gap:10px;align-items:baseline;justify-content:space-between}.layer-heading h3{font-size:1rem}.layer-heading p{font-size:.78rem;color:var(--muted)}
.layer-row{display:grid;grid-template-columns:170px minmax(0,1fr);border-top:1px solid var(--line)}.layer-label{padding:14px;display:flex;align-items:flex-start;gap:9px;background:var(--bg)}.layer-number{width:25px;height:25px;display:grid;place-items:center;flex-shrink:0;font-weight:750;font-size:.85rem;border-radius:7px;background:var(--soft);color:var(--accent)}.layer-label strong{font-size:.84rem;display:block}.layer-label small{font-size:.71rem;line-height:1.35;color:var(--muted);display:block;margin-top:3px}.layer-detail{padding:13px 17px;font-size:.92rem;min-width:0;overflow-wrap:anywhere}.layer-detail code{font-size:.9em}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--soft);color:var(--accent);padding:1px 4px;border-radius:4px;font-size:.91em;overflow-wrap:anywhere}
.wire{margin:22px 0;border-radius:12px;overflow:hidden;background:var(--code);color:var(--code-ink)}.wire-heading{display:flex;justify-content:space-between;align-items:center;gap:15px;padding:10px 16px;border-bottom:1px solid #514d45}.wire-heading span{font-size:.73rem;letter-spacing:.05em}.wire-heading button{font-size:.78rem;padding:5px 9px;background:transparent;color:var(--code-ink);border-color:#756b60}.wire pre{margin:0;padding:18px 20px;overflow:auto;white-space:pre;font: .87rem/1.7 ui-monospace,SFMono-Regular,Menlo,monospace;tab-size:2}.wire pre code{padding:0;background:none;color:inherit;overflow-wrap:normal;font:inherit}.wire-caption{padding:0 18px 13px;font-size:.75rem;color:#c9c0b6}
.outcomes{display:grid;grid-template-columns:1fr 1fr;gap:14px}.outcome{border:1px solid var(--line);border-radius:11px;padding:17px;background:var(--surface)}.outcome h3{font-size:.85rem;margin-bottom:9px;color:var(--green)}.outcome:last-child h3{color:var(--blue)}.outcome p{font-size:.9rem;overflow-wrap:anywhere}
.step-footer{display:flex;justify-content:space-between;gap:12px;align-items:center;margin:22px 0}.step-footer a{display:inline-flex;align-items:center;justify-content:center;text-decoration:none;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 16px;font-size:.9rem;font-weight:650}.step-footer a.next-step{background:var(--accent);color:var(--bg);border-color:var(--accent)}.step-footer a[aria-disabled=true]{pointer-events:none;opacity:.4}.step-footer span{font-size:.8rem;color:var(--muted);text-align:center}
.takeaways{margin:28px 0 14px;padding:22px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}.takeaways h3{margin-bottom:10px;font-size:1rem}.takeaways ul{padding-left:20px;margin:0}.takeaways li{font-size:.92rem;margin-top:8px}.sources{margin-top:16px}.sources summary{font-weight:650;cursor:pointer;font-size:.9rem}.sources ul{padding-left:20px}.sources li{font-size:.85rem;margin:7px 0}
.page-footer{border-top:1px solid var(--line);padding-top:22px;margin-top:40px;color:var(--muted);font-size:.85rem}.page-footer a{font-weight:650}
.section-nav{position:sticky;top:0;z-index:25;display:flex;flex-wrap:wrap;gap:8px;padding:12px 0;margin-top:24px;background:var(--bg);border-bottom:1px solid var(--line)}.section-nav a{padding:8px 14px;border-radius:8px;border:1px solid var(--line);background:var(--surface);font-size:.9rem;font-weight:650;text-decoration:none}.section-nav a:hover{background:var(--accent-soft)}
.scenario-tabs{position:static;margin-top:14px}.step-nav{top:80px;max-height:calc(100vh - 100px)}.reference-section,.terms-section{margin-top:48px;scroll-margin-top:85px}.section-intro{max-width:900px;margin:14px 0 20px;color:var(--muted)}.reference-tools{display:flex;align-items:end;gap:20px;flex-wrap:wrap;margin:18px 0}.reference-tools label{display:block;font-size:.9rem;font-weight:650}.reference-tools input{display:block;margin-top:6px;width:min(430px,100%);min-width:260px;max-width:100%;padding:11px 13px;border:1px solid var(--line);border-radius:9px;background:var(--surface);color:var(--ink);font:inherit}.reference-tools p{font-size:.88rem;color:var(--muted)}
.reference-scroll{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:var(--surface)}.rfc-table{width:100%;min-width:780px;border-collapse:collapse;table-layout:fixed;font-size:.92rem}.rfc-table th,.rfc-table td{padding:15px;vertical-align:top;text-align:left;border-bottom:1px solid var(--line);overflow-wrap:anywhere}.rfc-table thead th{background:var(--soft);font-size:.85rem}.rfc-table tbody th{font-weight:650}.rfc-table th:nth-child(1){width:13%}.rfc-table th:nth-child(2){width:14%}.rfc-table th:nth-child(3){width:38%}.rfc-table th:nth-child(4){width:35%}.rfc-table p+p{margin-top:8px}.rfc-table a{display:inline-block;margin-bottom:5px}.rfc-table tr:last-child>*{border-bottom:none}.rfc-table caption{text-align:left;padding:15px;color:var(--muted);font-size:.85rem}.reference-note{margin-top:16px;font-size:.9rem;color:var(--muted)}
.term-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.term-card{padding:22px;background:var(--surface);border:1px solid var(--line);border-radius:12px;scroll-margin-top:85px;min-width:0;overflow-wrap:anywhere}.term-card h3{font-size:1.07rem;margin-bottom:10px}.term-card p{font-size:.92rem}.term-card .term-example{margin-top:15px;padding-top:12px;border-top:1px solid var(--line)}.term-example strong{font-size:.82rem;color:var(--accent);display:block;margin-bottom:5px}.term-card:target{outline:3px solid var(--accent);outline-offset:3px}.term-link{text-decoration-style:dotted;text-decoration-thickness:1px}
@media(max-width:720px){.section-nav{gap:6px}.section-nav a{padding:8px 10px;font-size:.84rem}.step-nav{max-height:250px}.term-grid{grid-template-columns:1fr}.reference-tools{display:block}.reference-tools p{margin-top:10px}.reference-tools input{min-width:0;width:100%}.reference-scroll{border-radius:9px}.section-intro{font-size:.95rem}}
@media print{.section-nav,.reference-tools{display:none!important}.term-card[hidden],.rfc-table tr[hidden]{display:table-row!important}.term-card[hidden]{display:block!important}.term-card{break-inside:avoid}.reference-scroll{overflow:visible}.rfc-table{min-width:0}}
[hidden]{display:none!important}.skip-link{position:absolute;left:15px;top:-90px;padding:10px;background:var(--surface);z-index:100}.skip-link:focus{top:12px}
@media(max-width:1000px){.hero{grid-template-columns:1fr}.hero-copy{max-width:850px}.topology{max-width:820px}.journey-layout{grid-template-columns:215px minmax(0,1fr);gap:18px}.layer-row{grid-template-columns:145px minmax(0,1fr)}.layer-label{padding:12px 9px}}
@media(max-width:720px){.page{padding:25px 16px 45px}.topbar{padding:12px 16px}.topbar span{display:none}.hero{gap:14px}.scenario-tabs{grid-template-columns:1fr 1fr;gap:6px;padding:10px 0;top:0}.scenario-link{font-size:.84rem;padding:9px}.journey-layout{display:block;margin-top:18px}.step-nav{position:static;max-height:250px;margin-bottom:22px}.step-list{display:grid;grid-template-columns:1fr 1fr;gap:3px}.step-list li+li{margin:0}.step-link{font-size:.82rem;padding:7px}.layer-row{grid-template-columns:120px minmax(0,1fr)}.layer-label{gap:6px}.layer-number{width:20px;height:20px;font-size:.72rem}.layer-label small{display:none}.layer-label strong{font-size:.76rem}.layer-detail{padding:11px;font-size:.88rem}.outcomes{grid-template-columns:1fr}.step-panel{scroll-margin-top:132px}.step-footer a{padding:10px 12px;font-size:.83rem}.wire pre{font-size:.79rem}.topology svg{display:none}.topology-mobile{display:grid;grid-template-columns:1fr 1fr;gap:9px}.topology-mobile div{border:1px solid var(--line);border-radius:9px;padding:11px;font-size:.8rem}.topology-mobile strong{display:block}.topology-mobile span{display:block;color:var(--muted)}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{body{background:#fff;color:#111}.topbar,.scenario-tabs,.step-nav,.step-footer,.wire-heading button{display:none!important}.hero,.journey-layout,.outcomes{display:block}.journey[hidden],.step-panel[hidden]{display:block!important}.journey{break-before:page}.step-panel{break-before:page}.layer-row{break-inside:avoid}.wire pre{white-space:pre-wrap}.topology svg{display:block}.topology-mobile{display:none}.sources>*{display:block}}
"""

TOPOLOGY = r"""
<div class="topology"><figure><svg viewBox="0 0 820 335" role="img" aria-labelledby="topology-title topology-description">
<title id="topology-title">One home network and its internet gateway</title>
<desc id="topology-description">Laptop A and phone C join by Wi-Fi. Desktop B uses Ethernet. A combined access point and router connects the LAN to internet services. Local device traffic is bridged; internet traffic is routed and translated.</desc>
<path class="network-line network-wifi" d="M140 222 L337 124"/><path class="network-line" d="M410 222 L410 144"/><path class="network-line network-wifi" d="M680 222 L480 124"/><path class="network-line" d="M515 87 L595 87"/>
<text class="network-small" x="193" y="161">Wi-Fi</text><text class="network-small" x="422" y="186">Ethernet</text><text class="network-small" x="588" y="163">Wi-Fi</text><text class="network-small" x="528" y="73">WAN</text>
<rect class="network-node network-router" x="300" y="32" width="215" height="112" rx="12"/><text class="network-text" x="320" y="58">Router + access point</text><text class="network-small" x="320" y="80">LAN: 192.168.50.1/24</text><text class="network-small" x="320" y="100">DHCP · DNS forwarder · NAT</text><text class="network-small" x="320" y="121">WAN: 198.51.100.10*</text>
<rect class="network-node" x="595" y="40" width="205" height="98" rx="12"/><text class="network-text" x="613" y="67">Internet services</text><text class="network-small" x="613" y="90">Slack · mail providers · DNS</text><text class="network-small" x="613" y="112">Separate server connections</text>
<rect class="network-node" x="28" y="222" width="220" height="91" rx="12"/><text class="network-text" x="46" y="248">Laptop A</text><text class="network-small" x="46" y="270">192.168.50.10 · Wi-Fi</text><text class="network-small" x="46" y="291">02:00:00:00:00:0A</text>
<rect class="network-node" x="300" y="222" width="220" height="91" rx="12"/><text class="network-text" x="318" y="248">Desktop B</text><text class="network-small" x="318" y="270">192.168.50.20 · Ethernet</text><text class="network-small" x="318" y="291">02:00:00:00:00:0B</text>
<rect class="network-node" x="573" y="222" width="220" height="91" rx="12"/><text class="network-text" x="591" y="248">Phone C</text><text class="network-small" x="591" y="270">192.168.50.30 · Wi-Fi</text><text class="network-small" x="591" y="291">02:00:00:00:00:0C</text>
</svg><div class="topology-mobile"><div><strong>Laptop A · Wi-Fi</strong><span>192.168.50.10</span><span>MAC ends :0A</span></div><div><strong>Desktop B · Ethernet</strong><span>192.168.50.20</span><span>MAC ends :0B</span></div><div><strong>Phone C · Wi-Fi</strong><span>192.168.50.30</span><span>MAC ends :0C</span></div><div><strong>Router + AP</strong><span>LAN 192.168.50.1</span><span>WAN 198.51.100.10*</span></div></div>
<figcaption>* Fictional WAN and service addresses use documentation ranges. The home addresses are also illustrative. Solid line: Ethernet/WAN link; dashed line: Wi-Fi. The combined router/AP uses MAC 02:00:00:00:00:01 in this simplified model.</figcaption></figure></div>
"""

SCRIPT = r"""
const journeys=Array.from(document.querySelectorAll('.journey'));
const navigation=document.getElementById('scenarioNavigation');
const themeButton=document.getElementById('themeToggle');
function applyTheme(theme){document.documentElement.dataset.theme=theme;themeButton.textContent=theme==='dark'?'☀':'☾';themeButton.setAttribute('aria-label',theme==='dark'?'Use light theme':'Use dark theme');}
let theme=window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';
try{theme=localStorage.getItem('theme')||theme;}catch(e){}
applyTheme(theme);
themeButton.addEventListener('click',()=>{const value=document.documentElement.dataset.theme==='dark'?'light':'dark';applyTheme(value);try{localStorage.setItem('theme',value);}catch(e){}});
function renderRoute(scroll){
  const parts=location.hash.slice(1).split('/');
  if(['packet-flows','journey-workspace','rfc-reference','key-terms'].includes(parts[0])||parts[0].startsWith('term-')){
    const target=document.getElementById(parts[0]);
    if(parts[0].startsWith('term-')){document.getElementById('termSearch').value='';filterTerms();}
    if(scroll&&target){
      target.scrollIntoView({block:'start',behavior:'instant'});
      const focusTarget=target.classList.contains('term-card')?target:target.querySelector('h2');
      if(focusTarget){focusTarget.setAttribute('tabindex','-1');focusTarget.focus({preventScroll:true});}
    }
    return;
  }
  const journey=journeys.find(item=>item.dataset.journey===parts[0])||journeys[0];
  const panels=Array.from(journey.querySelectorAll('.step-panel'));
  const panel=panels.find(item=>item.dataset.step===parts[1])||panels[0];
  journeys.forEach(item=>{item.hidden=item!==journey;});
  document.querySelectorAll('.scenario-link').forEach(link=>link.setAttribute('aria-current',String(link.dataset.journeyLink===journey.dataset.journey)));
  panels.forEach(item=>{item.hidden=item!==panel;});
  journey.querySelectorAll('.step-link').forEach(link=>{if(link.dataset.stepLink===panel.dataset.step)link.setAttribute('aria-current','step');else link.removeAttribute('aria-current');});
  document.title=journey.querySelector('h2').textContent+' · Packet Journeys · Learning Hub';
  const route='#'+journey.dataset.journey+'/'+panel.dataset.step;
  if(location.hash!==route)history.replaceState(null,'',route);
  if(scroll){panel.scrollIntoView({block:'start',behavior:'instant'});panel.querySelector('h3').focus({preventScroll:true});}
}
document.addEventListener('click',async event=>{
  const copy=event.target.closest('[data-copy]');
  if(copy){const code=copy.closest('.wire').querySelector('pre');try{await navigator.clipboard.writeText(code.textContent);copy.textContent='Copied';}catch(e){copy.textContent='Select text to copy';}setTimeout(()=>copy.textContent='Copy',2000);return;}
  const next=event.target.closest('a[data-journey-route]');
  if(!next||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
  if(next.getAttribute('aria-disabled')==='true'){event.preventDefault();return;}
  event.preventDefault();const target=next.getAttribute('href');
  if(location.hash!==target)history.pushState(null,'',target);
  renderRoute(true);
});
window.addEventListener('popstate',()=>renderRoute(true));
window.addEventListener('hashchange',()=>renderRoute(true));
const referenceRows=Array.from(document.querySelectorAll('.rfc-table tbody tr'));
const termCards=Array.from(document.querySelectorAll('.term-card'));
function filterReferences(){
  const value=document.getElementById('rfcSearch').value.trim().toLowerCase();
  let visible=0;
  referenceRows.forEach(row=>{row.hidden=!row.textContent.toLowerCase().includes(value);if(!row.hidden)visible++;});
  document.getElementById('rfcCount').textContent=visible+' of '+referenceRows.length+' reference rows';
}
function filterTerms(){
  const value=document.getElementById('termSearch').value.trim().toLowerCase();
  let visible=0;
  termCards.forEach(card=>{card.hidden=!card.textContent.toLowerCase().includes(value);if(!card.hidden)visible++;});
  document.getElementById('termCount').textContent=visible+' of '+termCards.length+' terms';
}
document.getElementById('rfcSearch').addEventListener('input',filterReferences);
document.getElementById('termSearch').addEventListener('input',filterTerms);
filterReferences();filterTerms();
const termMap=new Map(termCards.map(card=>[card.dataset.term.toLowerCase(),card]));
const aliases={'mac':'mac address','ip':'ip (internet protocol)','ipv4':'ip (internet protocol)','ipv6':'ip (internet protocol)','nat':'nat mapping','dhcp':'dhcpv4','osi':'osi model','websocket':'websocket and wss','wss':'websocket and wss','lan':'lan and wan','wan':'lan and wan','gateway':'default gateway and router','resolver':'resolver and dns forwarder'};
Object.entries(aliases).forEach(([alias,label])=>{const card=termMap.get(label);if(card&&!termMap.has(alias))termMap.set(alias,card);});
const escapeRegex=value=>Array.from(value).map(ch=>'\\^$.*+?()[]{}|'.includes(ch)?'\\'+ch:ch).join('');
const termPattern=new RegExp('\\b('+Array.from(termMap.keys()).sort((a,b)=>b.length-a.length).map(escapeRegex).join('|')+')\\b','gi');
document.querySelectorAll('.layer-detail,.purpose,.outcome').forEach(container=>{
  const walker=document.createTreeWalker(container,NodeFilter.SHOW_TEXT);
  const nodes=[];let node;
  while((node=walker.nextNode()))if(!node.parentElement.closest('a,code,pre'))nodes.push(node);
  nodes.forEach(textNode=>{
    const source=textNode.textContent;termPattern.lastIndex=0;
    if(!termPattern.test(source))return;termPattern.lastIndex=0;
    const fragment=document.createDocumentFragment();let last=0;let match;
    while((match=termPattern.exec(source))){
      fragment.append(document.createTextNode(source.slice(last,match.index)));
      const target=termMap.get(match[0].toLowerCase());const link=document.createElement('a');
      link.className='term-link';link.href='#'+target.id;link.textContent=match[0];link.title=target.dataset.definition;
      fragment.append(link);last=match.index+match[0].length;
    }
    fragment.append(document.createTextNode(source.slice(last)));textNode.replaceWith(fragment);
  });
});
const hadRoute=Boolean(location.hash);
renderRoute(false);
if(hadRoute)requestAnimationFrame(()=>renderRoute(true));
"""


def render_step(journey, step, index):
    key = journey["id"]
    route = "".join("<li><span>" + esc(node) + "</span></li>" for node in step["route"])
    layers = ""
    for field, number, name, caption in LAYER_NAMES:
        layers += f'<div class="layer-row"><div class="layer-label"><span class="layer-number">{number}</span><div><strong>{name}</strong><small>{caption}</small></div></div><div class="layer-detail">{prose(step["layers"][field])}</div></div>'
    count = len(journey["steps"])
    previous = journey["steps"][max(index - 1, 0)]["id"]
    next_id = journey["steps"][min(index + 1, count - 1)]["id"]
    previous_disabled = ' aria-disabled="true" tabindex="-1"' if index == 0 else ""
    next_disabled = ' aria-disabled="true" tabindex="-1"' if index == count - 1 else ""
    return f'''<article class="step-panel" data-step="{esc(step['id'])}" aria-labelledby="{key}-{esc(step['id'])}-title"{' hidden' if index else ''}>
<div class="step-topline"><span class="step-count">STEP {index+1} OF {count}</span><a href="#{key}/{journey['steps'][0]['id']}" data-journey-route>Restart journey</a></div>
<h3 id="{key}-{esc(step['id'])}-title" tabindex="-1">{esc(step['title'])}</h3><div class="purpose">{prose(step['purpose'])}</div>
<ol class="packet-route" aria-label="Route for this exchange">{route}</ol>
<div class="layer-box"><div class="layer-heading"><h3>Read this exchange through every layer</h3><p>OSI is a teaching map, not seven mandatory headers.</p></div>{layers}</div>
<div class="wire"><div class="wire-heading"><span>ILLUSTRATIVE PROTOCOL VIEW</span><button type="button" data-copy>Copy</button></div><pre><code>{esc(step['wire'])}</code></pre><p class="wire-caption">Invented teaching transcript. Read the visibility note for which fields would be encrypted in a capture.</p></div>
<div class="outcomes"><section class="outcome"><h3>What changed after this step?</h3>{prose(step['result'])}</section><section class="outcome"><h3>What can a capture reveal?</h3>{prose(step['visibility'])}</section></div>
<nav class="step-footer" aria-label="Steps for {esc(journey['title'])}"><a href="#{key}/{previous}" data-journey-route{previous_disabled}>← Previous exchange</a><span>{index+1} / {count}</span><a class="next-step" href="#{key}/{next_id}" data-journey-route{next_disabled}>Next exchange →</a></nav></article>'''


def render_journey(journey, index):
    key = journey["id"]
    assumptions = "".join("<li>" + prose(item) + "</li>" for item in journey["assumptions"])
    steps = "".join(f'<li><a class="step-link" href="#{key}/{esc(step["id"])}" data-step-link="{esc(step["id"])}" data-journey-route{" aria-current=\"step\"" if number == 0 else ""}><span class="number">{number+1}</span><span>{esc(step["title"])}</span></a></li>' for number, step in enumerate(journey["steps"]))
    panels = "".join(render_step(journey, step, number) for number, step in enumerate(journey["steps"]))
    takeaways = "".join("<li>" + prose(item) + "</li>" for item in journey["takeaways"])
    sources = []
    for source in journey["sources"]:
        if not source["url"].startswith("https://"):
            raise ValueError("Source URL must be HTTPS")
        sources.append(f'<li><a href="{esc(source["url"])}" target="_blank" rel="noopener noreferrer">{esc(source["title"])}</a></li>')
    return f'''<section class="journey" data-journey="{key}" aria-labelledby="{key}-title"{' hidden' if index else ''}>
<div class="journey-heading"><h2 id="{key}-title">{esc(journey['title'])}</h2></div><div class="journey-intro">{prose(journey['summary'])}</div>
<details class="assumptions"><summary>Scenario setup and assumptions</summary><ul>{assumptions}</ul></details>
<div class="journey-layout"><nav class="step-nav" aria-label="{esc(journey['title'])} exchanges"><h3>Follow the exchanges</h3><ol class="step-list">{steps}</ol></nav><div class="step-content">{panels}</div></div>
<section class="takeaways"><h3>What to carry into the next scenario</h3><ul>{takeaways}</ul></section>
<details class="sources"><summary>Verified primary sources for this journey</summary><ul>{''.join(sources)}</ul></details></section>'''


def reference_sections(journeys, guide, foundations):
    rows = list(guide["rows"])
    seen = {tuple(r["number"] for r in row["rfcs"]) for row in rows}
    for collection in [foundations] + journeys:
        for row in collection.get("referenceRows", []):
            key = tuple(r["number"] for r in row["rfcs"])
            if key not in seen:
                seen.add(key)
                rows.append(row)
    table_rows = []
    for row in rows:
        links = []
        for rfc in row["rfcs"]:
            if not rfc["url"].startswith("https://"):
                raise ValueError("RFC source URL must use HTTPS")
            links.append(f'<a href="{esc(rfc["url"])}" target="_blank" rel="noopener noreferrer">RFC {int(rfc["number"])}</a>')
        table_rows.append(f'<tr><th scope="row">{esc(row["group"])}</th><td>{"<br>".join(links)}</td><td>{prose(row["meaning"])}</td><td>{prose(row["example"])}</td></tr>')
    terms = {}
    for collection in [foundations] + journeys:
        for term in collection.get("terms", []):
            if not all(isinstance(term.get(field), str) and term[field].strip() for field in ["term", "definition", "example"]):
                raise ValueError("Every key term needs a definition and a concrete example")
            terms.setdefault(term["term"].casefold(), term)
    cards = []
    term_ids = set()
    for key in sorted(terms):
        term = terms[key]
        slug = "term-" + re.sub("[^a-z0-9]+", "-", term["term"].lower()).strip("-")
        if slug in term_ids:
            raise ValueError("Duplicate term anchor: " + slug)
        term_ids.add(slug)
        cards.append(f'<article class="term-card" id="{slug}" data-term="{esc(term["term"])}" data-definition="{esc(term["definition"])}" tabindex="-1"><h3>{esc(term["term"])}</h3>{prose(term["definition"])}<div class="term-example"><strong>Concrete example</strong>{prose(term["example"])}</div></article>')
    return f'''<section class="reference-section" id="rfc-reference" aria-labelledby="rfc-title"><p class="eyebrow">The source behind the protocol</p><h2 id="rfc-title">RFC reference table</h2><div class="section-intro">{prose(guide["intro"])}<p>Read the rule, then connect it to a concrete packet or address example. The links open the original documents; these summaries are original teaching notes.</p></div>
<div class="reference-tools"><label for="rfcSearch">Find a protocol, number or example<input type="search" id="rfcSearch" placeholder="Try DHCP, 9293, TLS or mail" autocomplete="off"></label><p id="rfcCount" role="status" aria-live="polite">{len(rows)} reference rows</p></div>
<div class="reference-scroll" role="region" aria-label="RFC reference table, horizontally scrollable" tabindex="0"><table class="rfc-table"><caption>Core networking references and the protocols used in all four journeys. Checked {esc(guide["checkedAt"])}.</caption><thead><tr><th scope="col">Group</th><th scope="col">RFC</th><th scope="col">What it defines</th><th scope="col">Concrete example</th></tr></thead><tbody>{"".join(table_rows)}</tbody></table></div><div class="reference-note">{prose(guide["note"])}<p>SFTP has no finalized core protocol RFC. The file-transfer journey links to the historical SFTP draft and current OpenSSH documentation. Wi-Fi association and WPA2 use IEEE standards and vendor documentation, linked in the setup journey.</p></div></section>
<section class="terms-section" id="key-terms" aria-labelledby="terms-title"><p class="eyebrow">Vocabulary you can use</p><h2 id="terms-title">Key terms, each with an example</h2><p class="section-intro">Select a dotted term inside an exchange to jump to its definition. Every entry below includes a concrete example from the network or a closely related case.</p><div class="reference-tools"><label for="termSearch">Find a term or example<input type="search" id="termSearch" placeholder="Try ICMP, MAC, NAT, TLS or SMTP" autocomplete="off"></label><p id="termCount" role="status" aria-live="polite">{len(cards)} terms</p></div><div class="term-grid">{"".join(cards)}</div></section>'''


def render_page(journeys, guide, foundations):
    labels = ["Join the home network", "Transfer a local file", "Send a Slack message", "Send and receive email"]
    tabs = "".join(f'<a class="scenario-link" href="#{journey["id"]}/{journey["steps"][0]["id"]}" data-journey-link="{journey["id"]}" data-journey-route aria-current="{"true" if i == 0 else "false"}"><span>{i+1}</span>{labels[i]}</a>' for i, journey in enumerate(journeys))
    total = sum(len(journey["steps"]) for journey in journeys)
    body = "".join(render_journey(journey, i) for i, journey in enumerate(journeys))
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="favicon.svg"><title>Home Network Packet Journeys · Learning Hub</title><meta name="description" content="Follow home-network setup, local file transfer, Slack and email through every network layer with original packet-by-packet examples."><style>{STYLE}</style></head>
<body><a class="skip-link" href="#journey-workspace">Skip to packet explorer</a><header class="topbar"><a href="cyber-xe101.html#slide-44">← XE101 Cheat Sheet</a><span>Learning Hub · Original worked examples</span><button type="button" id="themeToggle" aria-label="Use dark theme">☾</button></header>
<div class="page"><section class="hero"><div class="hero-copy"><p class="eyebrow">See how the network actually works</p><h1>One home network.<br>Four complete journeys.</h1><p class="lead">Start with devices that have no address. Then watch a local file, a Slack message and an email travel through the stack. Select an exchange to inspect its addresses, ports, protection and effect.</p><div class="facts"><div class="fact"><strong>4</strong><span>connected scenarios</span></div><div class="fact"><strong>{total}</strong><span>explained exchanges</span></div><div class="fact"><strong>7</strong><span>layer positions per step</span></div></div></div>{TOPOLOGY}</section>
<details class="orientation"><summary>How to read these examples: packets, layers and encryption</summary>
<p>At a sender, an application message is carried by lower-layer protocols, placed into link frames and transmitted as signals. The receiver processes the corresponding layers in reverse. An access point can bridge Wi-Fi and Ethernet frames. A router forwards IP packets between networks; the home NAT also translates the example internet flows.</p>
<ul><li><strong>A message is not one packet.</strong> TCP carries a byte stream. Application messages, TLS/SSH records, TCP segments and link frames can have different boundaries. Retransmissions and acknowledgments add traffic.</li><li><strong>Layers 5 and 6 describe functions.</strong> Session management, representation and encryption are often implemented inside the same protocols as the application. These rows do not imply two extra independent headers on every packet. ARP and Wi-Fi management do not use the entire IP stack.</li><li><strong>A capture has a viewpoint.</strong> The examples show endpoint or bridge views after Wi-Fi link decryption. HTTPS, SSH and mail TLS payloads still appear encrypted unless observed at an endpoint with the appropriate decrypted data. Plain protocol transcripts below explain meaning; they are not claims that a network observer can read that plaintext.</li><li><strong>Topology and addresses are invented.</strong> IPv4, one subnet, a combined router/AP and specific transport choices keep the examples concrete. IPv6, guest/client isolation, proxies, VPNs, cached state and other protocols can change the actual flow.</li><li><strong>Fresh network does not mean new accounts.</strong> DHCP configures network access. File-sharing permissions, Slack membership and mail accounts are separate. Each scenario states which application prerequisites already exist.</li></ul></details>
<nav class="section-nav" aria-label="Page sections"><a href="#packet-flows">Packet flows</a><a href="#rfc-reference">RFC reference</a><a href="#key-terms">Key terms</a></nav>
<div id="packet-flows"><nav class="scenario-tabs" id="scenarioNavigation" aria-label="Packet journey scenarios">{tabs}</nav><main id="journey-workspace">{body}</main></div>
{reference_sections(journeys, guide, foundations)}
<footer class="page-footer"><p>Original Learning Hub teaching material. These are illustrative exchanges, not live captures or a specification of a provider's private implementation. Sources are listed with each scenario.</p><p><a href="cyber-xe101.html#slide-44">Return to the XE101 Cheat Sheet</a> · <a href="networking.html#slide-21">Networking RFC reference</a> · <a href="index.html">All courses</a></p></footer></div><script>{SCRIPT}</script></body></html>'''


def build(root):
    journeys = load_journeys(root)
    guide = json.loads((root / "curriculum" / "references" / "networking.json").read_text())
    foundations = json.loads((root / "curriculum" / "examples" / "foundation-terms.json").read_text())
    # HTML normalizes line endings; retain exact CRLF protocol fixtures in JSON.
    page = render_page(journeys, guide, foundations).replace("\r\n", "\n")
    (root / "network-packet-journeys.html").write_text(page)
    return journeys


if __name__ == "__main__":
    build(Path(__file__).resolve().parents[1])
