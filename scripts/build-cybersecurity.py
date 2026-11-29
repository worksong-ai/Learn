#!/usr/bin/env python3
"""Build the independent cybersecurity pathway from reviewed JSON content.

No runtime dependencies, network requests, or server are required by the courses.
Run: python scripts/build-cybersecurity.py
"""
import ast
import html
import json
import re
from pathlib import Path
from packet_journeys import build as build_packet_journeys

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'curriculum'
CODES = ['XE101', 'XE103', 'XE105', 'XE107', 'XE109', 'NX201',
         'NX212', 'NX220', 'ZX301', 'NX215', 'NX216', 'ZX305']
DATE = '2026-11-29'


def esc(value):
    return html.escape(str(value), quote=True)


def prose(value):
    """Escape text, allowing only author-written backticks as inline code."""
    result = re.sub(r'`([^`]+)`', r'<code>\1</code>', esc(value))
    return ''.join('<p>' + p.replace('\n', '<br>') + '</p>'
                   for p in result.split('\n\n') if p.strip())


def js(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c').replace('&', '\\u0026')


def items(values, ordered=False):
    tag = 'ol' if ordered else 'ul'
    return f'<{tag}>' + ''.join('<li>' + prose(v) + '</li>' for v in values) + f'</{tag}>'


def codeblock(value, label='Example code or data'):
    if not value:
        return ''
    return f'<div class="code-wrap"><button class="copy-code" type="button">Copy</button><pre aria-label="{esc(label)}"><code>{esc(value)}</code></pre></div>'


def link(url, label):
    if not url.startswith('https://'):
        raise ValueError('Reference must be HTTPS: ' + url)
    return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'


def slide(title, body, kind='', module='', active=False):
    heading = f'<h2 class="animate" tabindex="-1">{esc(title)}</h2>' if title else ''
    return f'<div class="slide{" active" if active else ""}" data-kind="{esc(kind)}" data-module="{esc(module)}">{heading}<div class="content animate">{body}</div></div>'


def reference_guide(name):
    """Read an explicitly registered guide shared by related course pages."""
    files = {'networking': CONTENT / 'references' / 'networking.json'}
    return json.loads(files[name].read_text())


def render_reference_guide(guide):
    rows = []
    for row in guide['rows']:
        citations = '<br>'.join(link(r['url'], f'RFC {r["number"]}') for r in row['rfcs'])
        rows.append(f'<tr><th scope="row">{esc(row["group"])}</th><td>{citations}</td><td>{prose(row["meaning"])}</td><td>{prose(row["example"])}</td></tr>')
    sources = ''.join('<li>' + link(r['url'], r['title']) + '</li>' for r in guide['additionalSources'])
    return f'''<section class="rfc-guide" aria-labelledby="rfc-guide-heading"><h3 id="rfc-guide-heading">{esc(guide['title'])}</h3>{prose(guide['intro'])}
<div class="rfc-table-wrap" role="region" aria-label="RFC reference table" tabindex="0"><table class="rfc-table"><caption>{esc(guide['caption'])}</caption><thead><tr><th scope="col">Group</th><th scope="col">RFC</th><th scope="col">What it means</th><th scope="col">Course example</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p class="source-note">{esc(guide['note'])}</p><details><summary>Additional primary sources and reading notes</summary><ul class="reference-list">{sources}</ul></details></section>'''


RFC_GUIDE_CSS = r'''
.rfc-guide { margin-bottom:32px; }
.rfc-table-wrap { max-width:100%; overflow-x:auto; margin:20px 0; }
.rfc-table { width:100%; max-width:none; min-width:760px; margin:0; table-layout:fixed; }
.rfc-table caption { text-align:left; color:var(--text-muted); font-size:.9rem; padding:0 0 12px; }
.rfc-table th,.rfc-table td { padding:14px 12px; vertical-align:top; overflow-wrap:anywhere; }
.rfc-table th { font-size:.85rem; }
.rfc-table th:first-child { width:12%; }
.rfc-table th:nth-child(2) { width:12%; }
.rfc-table th:nth-child(3) { width:43%; }
.rfc-table th:nth-child(4) { width:33%; }
.rfc-table tbody th { color:var(--text-muted); text-transform:none; letter-spacing:normal; }
.slide .rfc-table td p { font-size:.92rem; line-height:1.65; margin:0; }
.rfc-table td a { font-size:.9rem; white-space:nowrap; }
@media (max-width:768px) { .rfc-table { display:table; } .rfc-table-wrap { overscroll-behavior-x:contain; } }
@media print { .rfc-table { min-width:0; } .rfc-table-wrap { overflow:visible; } .rfc-table tr { break-inside:avoid; } }
'''

RFC_GUIDE_JS = r'''
// Keep table scrolling separate from slide navigation on touch and keyboards.
document.querySelectorAll('.rfc-table-wrap').forEach(region=>{
  for(const type of ['touchstart','touchend'])region.addEventListener(type,e=>e.stopPropagation(),{passive:true});
  region.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight','Home','End',' '].includes(e.key))e.stopPropagation();});
});
'''


BASE_CSS = re.search(r'<style>(.*?)</style>', (ROOT / 'linux-foundation.html').read_text(), re.S).group(1)
BASE_CSS = '\n'.join(line.rstrip() for line in BASE_CSS.splitlines())
EXTRA_CSS = r'''
/* These additions keep the hub's established palette and slide vocabulary. */
.slide { display:none; padding:104px 7vw 100px; opacity:1; transition:none; }
.slide.active { display:flex; }
.slide .content { max-width:1080px; }
.slide h2 { max-width:1080px; font-size:2rem; }
.slide h3 { font-size:1.3rem; }
.slide p,.slide li { font-size:1.05rem; line-height:1.75; }
.slide p+p { margin-top:12px; }
.slide li p { margin:0; }
.slide .card { margin-bottom:18px; border:1px solid var(--border-color); }
.slide .two-col { gap:20px; max-width:none; align-items:start; }
.slide code { font-size:.95em; overflow-wrap:anywhere; }
.slide pre { max-width:none; font-size:.9rem; white-space:pre; overflow:auto; line-height:1.6; }
.slide pre code { padding:0; background:none; color:var(--code-text); white-space:pre; word-break:normal; overflow-wrap:normal; font-size:inherit; }
.slide ol { padding-left:1.5rem; }
.slide ol li { padding-left:.25rem; list-style:decimal; }
.slide ol li::before { display:none; }
.eyebrow { text-transform:uppercase; letter-spacing:.12em; font-size:.9rem!important; color:var(--text-muted); font-weight:650; }
.hero { text-align:center; padding:28px 0; }
.hero h1 { font-size:clamp(2rem,5vw,3.4rem); }
.hero .subtitle { max-width:840px; margin:12px auto; }
.hero .logo-icon { font-size:3.5rem; margin-bottom:16px; }
.hero-actions,.button-row { display:flex; justify-content:center; gap:12px; flex-wrap:wrap; margin:24px 0; }
.btn,.module-link,.quiz-option,.copy-code { font:inherit; cursor:pointer; border-radius:8px; border:1px solid var(--border-color); background:var(--card-bg); color:var(--text); padding:12px 18px; }
.btn.primary { background:#a94e32; border-color:#a94e32; color:white; }
.btn:hover,.module-link:hover { border-color:var(--accent); }
.btn:focus-visible,button:focus-visible,a:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible,summary:focus-visible { outline:3px solid var(--accent); outline-offset:3px; }
.course-toolbar { position:fixed; top:16px; left:78px; right:78px; height:48px; display:flex; align-items:center; gap:12px; z-index:120; background:var(--bg); }
.course-toolbar label { font-size:.9rem; color:var(--text-muted); }
.course-toolbar select { max-width:440px; width:100%; min-width:0; padding:10px 30px 10px 12px; border:1px solid var(--border-color); border-radius:8px; color:var(--text); background:var(--card-bg); font-size:.95rem; }
.module-status { color:var(--text-muted); white-space:nowrap; font-size:.875rem; }
.path-link { font-size:.95rem; color:var(--text); white-space:nowrap; }
.notice { border-left:4px solid var(--accent); background:var(--accent2); padding:18px 22px; border-radius:0 8px 8px 0; margin:18px 0; }
.muted,.source-note { color:var(--text-muted); }
.source-note { font-size:.9rem!important; margin-top:12px!important; }
.module-list { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
.module-link { display:flex; flex-direction:column; text-align:left; gap:5px; width:100%; }
.module-link small { color:var(--text-muted); font-size:.875rem; }
.module-link[data-complete="true"] { border-color:var(--success); }
.source-table { width:100%; max-width:none; margin-top:16px; }
.source-table td,.source-table th { font-size:.95rem; }
.source-table td { vertical-align:top; }
.source-table td:first-child { width:26%; }
.code-wrap { position:relative; margin:16px 0; }
.copy-code { position:absolute; top:8px; right:8px; padding:5px 10px; font-size:.875rem; background:var(--code-bg); color:var(--code-text); }
.code-wrap pre { padding-top:48px; }
details { margin:18px 0; border:1px solid var(--border-color); border-radius:10px; padding:16px 20px; background:var(--card-bg); }
summary { cursor:pointer; font-weight:650; font-size:1rem; }
details[open] summary { margin-bottom:16px; }
.lab-check { margin:20px 0; padding:22px; border:1px solid var(--border-color); border-radius:10px; background:var(--card-bg); }
.lab-check label { display:block; font-weight:600; line-height:1.6; margin-bottom:10px; }
.lab-input-row { display:flex; gap:10px; align-items:stretch; }
.lab-input-row input { flex:1; min-width:0; padding:12px; font:inherit; color:var(--text); background:var(--bg); border:1px solid var(--border-color); border-radius:8px; }
.feedback { margin-top:12px!important; font-weight:550; }
.feedback.success { color:var(--success); }
.quiz-card { border:1px solid var(--border-color); background:var(--card-bg); padding:24px; margin:20px 0; border-radius:12px; }
.quiz-options { display:grid; gap:10px; margin:16px 0; }
.quiz-option { display:flex; align-items:start; gap:12px; width:100%; text-align:left; line-height:1.6; padding:14px 18px; }
.quiz-option .choice-letter { font-weight:700; color:var(--text-muted); }
.quiz-option.chosen { border:2px solid var(--accent); }
.quiz-option.correct { border-color:var(--success); }
.quiz-option.wrong { border-color:#b34c37; }
.quiz-result:empty { display:none; }
.module-completion { font-weight:600; margin:20px 0; }
.note-label { display:block; margin:24px 0 8px; font-weight:600; }
.module-notes { width:100%; min-height:110px; resize:vertical; font:inherit; line-height:1.6; padding:14px; color:var(--text); background:var(--card-bg); border:1px solid var(--border-color); border-radius:8px; }
.reference-list a,.notice a,.slide a { color:var(--text); text-underline-offset:3px; overflow-wrap:anywhere; }
.metrics { display:flex; flex-wrap:wrap; gap:22px; justify-content:center; margin:24px 0; }
.metric { padding:18px 24px; background:var(--card-bg); border:1px solid var(--border-color); border-radius:10px; min-width:130px; }
.metric strong { display:block; font-size:1.8rem; color:var(--accent); }
.metric span { color:var(--text-muted); font-size:.9rem; }
.summary-status { padding:20px; background:var(--accent2); border-radius:10px; margin:22px 0; }
.cheat-intro { color:var(--text-muted); margin-bottom:24px; }
.cheat-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:20px; align-items:start; }
.slide .cheat-card { min-width:0; margin:0; padding:24px; }
.slide .cheat-card h3 { font-size:1.2rem; margin-bottom:16px; }
.cheat-list { margin:0; }
.cheat-item + .cheat-item { margin-top:14px; padding-top:12px; border-top:1px solid var(--border-color); }
.cheat-item dt { font-weight:650; font-size:1rem; }
.cheat-item dd { margin:5px 0 0; }
.slide .cheat-item p { font-size:.95rem; line-height:1.6; }
.slide .cheat-card pre { font-size:.8rem; }
.small { font-size:.875rem!important; }
.slide-counter { font-size:.875rem; }
.nav button { background:#a94e32; }
.nav button:disabled { opacity:.45; cursor:default; }
.print-only { display:none; }
@media (prefers-reduced-motion:reduce) { .slide.active .animate { animation:none; } * { scroll-behavior:auto!important; } }
@media (max-width:768px) {
  .slide { padding:120px 20px 100px; }
  .slide h2 { font-size:1.8rem; }
  .slide p,.slide li { font-size:1.05rem; }
  .slide pre { font-size:.85rem; }
  .course-toolbar { top:66px; left:16px; right:16px; height:40px; }
  .course-toolbar label,.course-toolbar .path-link { display:none; }
  .course-toolbar select { max-width:none; }
  .module-status { font-size:.875rem; }
  .module-list { grid-template-columns:1fr; }
  .cheat-grid { grid-template-columns:1fr; }
  .nav-toggle { display:flex; }
  .close-btn { display:flex; }
  .nav { display:flex; bottom:16px; right:68px; }
  .nav button { padding:10px 14px; }
  .slide-counter { bottom:22px; }
  [data-nav="hidden"] .nav { display:none; }
  [data-nav="visible"] .slide { padding-bottom:110px; }
  .slide .two-col { grid-template-columns:1fr; }
  .lab-input-row { flex-direction:column; }
  .metrics { gap:10px; }
  .metric { padding:14px; min-width:100px; }
  .quiz-card { padding:18px; }
}
@media print {
  body,.deck { overflow:visible!important; height:auto!important; }
  .slide { position:static!important; display:block!important; opacity:1!important; padding:24px!important; overflow:visible!important; page-break-before:always; }
  .slide:first-child { page-break-before:auto; }
  .progress,.nav,.close-btn,.theme-toggle,.nav-toggle,.course-toolbar,.slide-counter,.copy-code,.button-row,.hero-actions { display:none!important; }
  .animate { animation:none!important; }
  details>* { display:block!important; }
  .print-only { display:block; }
  pre { white-space:pre-wrap!important; }
  .cheat-card { break-inside:avoid; }
}
'''

COURSE_JS = r'''
const STORE_KEY='learn-cyber:'+COURSE.code+':v1';
let state={answers:{},labs:{},notes:{},lastSlide:0};
let storageAvailable=true;
try { const saved=JSON.parse(localStorage.getItem(STORE_KEY)||'null');
  if(saved&&typeof saved==='object') {
    for(const key of ['answers','labs','notes']) if(saved[key]&&typeof saved[key]==='object'&&!Array.isArray(saved[key])) state[key]=saved[key];
    if(Number.isInteger(saved.lastSlide)) state.lastSlide=saved.lastSlide;
  }
} catch(e) { storageAvailable=false; }
function saveState(){try{localStorage.setItem(STORE_KEY,JSON.stringify(state));storageAvailable=true;}catch(e){storageAvailable=false;} updateStorageStatus();}
function updateStorageStatus(){document.querySelectorAll('.storage-status').forEach(el=>el.textContent=storageAvailable?'Progress and notes are saved in this browser. Export notes before changing devices.':'Browser storage is unavailable. Your work lasts for this session; export your notes to keep it.');}
function preference(key,fallback){try{return localStorage.getItem(key)||fallback;}catch(e){return fallback;}}
function setPreference(key,value){try{localStorage.setItem(key,value);}catch(e){}}
function toggleTheme(){const next=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';document.documentElement.setAttribute('data-theme',next);setPreference('theme',next);updateToggleIcon(next);}
function updateToggleIcon(theme){const button=document.getElementById('themeToggle');button.innerHTML=theme==='dark'?'&#x2600;':'&#x263E;';button.setAttribute('aria-label',theme==='dark'?'Use light theme':'Use dark theme');}
function toggleNav(){const value=document.documentElement.getAttribute('data-nav')==='visible'?'hidden':'visible';document.documentElement.setAttribute('data-nav',value);setPreference('navVisible',value);document.getElementById('navToggle').setAttribute('aria-expanded',String(value==='visible'));}
const initialTheme=preference('theme',window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
document.documentElement.setAttribute('data-theme',initialTheme);updateToggleIcon(initialTheme);
document.documentElement.setAttribute('data-nav',preference('navVisible','visible'));
document.getElementById('navToggle').setAttribute('aria-expanded',String(document.documentElement.getAttribute('data-nav')==='visible'));
const slides=document.querySelectorAll('.slide');
const progress=document.getElementById('progress');
const counter=document.getElementById('counter');
let current=0;
const rememberedSlide=Math.max(0,Math.min(state.lastSlide,slides.length-1));
function showSlide(index,initial=false){
  const next=Math.max(0,Math.min(Number(index)||0,slides.length-1));
  slides.forEach((s,i)=>{s.classList.toggle('active',i===next);s.inert=i!==next;s.setAttribute('aria-hidden',String(i!==next));});
  current=next;slides[current].scrollTop=0;
  progress.style.width=(current/(slides.length-1)*100)+'%';
  counter.textContent=(current+1)+' / '+slides.length;
  document.getElementById('prevButton').disabled=current===0;
  document.getElementById('nextButton').disabled=current===slides.length-1;
  const jump=document.getElementById('moduleJump');
  const module=slides[current].dataset.module;
  const value=module?String(COURSE.modules.find(m=>m.id===module).start):String(current);
  if(Array.from(jump.options).some(o=>o.value===value))jump.value=value;
  if(!initial){state.lastSlide=current;saveState();}
}
function navigate(dir){showSlide(current+dir);}
function isDone(m){return state.labs[m.id]===true&&m.quiz.every((q,i)=>state.answers[m.id+':'+i]===q.correct);}
function updateCompletion(){
  const done=COURSE.modules.filter(isDone).length;
  document.getElementById('moduleStatus').textContent=done+' / '+COURSE.modules.length+' modules passed';
  document.querySelectorAll('[data-completion]').forEach(el=>{const m=COURSE.modules.find(x=>x.id===el.dataset.completion);el.textContent=isDone(m)?'Module passed: lab check and both knowledge checks are correct.':'Pass the lab check and both knowledge checks to complete this module.';});
  document.querySelectorAll('.module-link').forEach(el=>{const m=COURSE.modules.find(x=>x.id===el.dataset.id);el.dataset.complete=String(isDone(m));el.querySelector('.module-state').textContent=isDone(m)?'Passed':'Open module';});
  const summary=document.getElementById('completionSummary');
  summary.textContent=done+' of '+COURSE.modules.length+' modules passed. '+(done===COURSE.modules.length?'All automated checks passed. Complete and assess your capstone with the rubric below.':'Use the module map to finish the remaining labs and knowledge checks.');
}
function renderQuiz(module,index){
  const question=module.quiz[index],key=module.id+':'+index,selected=state.answers[key];
  const wrapper=document.querySelector('[data-quiz="'+key+'"]');
  wrapper.querySelectorAll('.quiz-option').forEach((button,i)=>{button.classList.toggle('chosen',i===selected);button.classList.toggle('correct',i===selected&&i===question.correct);button.classList.toggle('wrong',i===selected&&i!==question.correct);button.setAttribute('aria-pressed',String(i===selected));});
  const feedback=wrapper.querySelector('.quiz-result');
  feedback.textContent=Number.isInteger(selected)?(selected===question.correct?'Correct. ':'Try again. ')+question.explanation:'';
  feedback.classList.toggle('success',selected===question.correct);
}
function normalizeAnswer(value){return String(value).normalize('NFKC').trim().toLowerCase().replace(/\s+/g,' ');}
function checkLab(form){
  const module=COURSE.modules.find(m=>m.id===form.dataset.lab),check=module.check;
  const field=form.querySelector('input');
  const passed=[check.answer,...(check.aliases||[])].some(answer=>normalizeAnswer(answer)===normalizeAnswer(field.value));
  state.labs[module.id]=passed;
  const feedback=form.querySelector('.lab-result');
  feedback.textContent=passed?'Correct. '+check.explanation:'Not yet. Review the supplied data and your working, or open the worked solution.';
  feedback.classList.toggle('success',passed);saveState();updateCompletion();
}
document.addEventListener('submit',e=>{if(e.target.matches('.lab-check')){e.preventDefault();checkLab(e.target);}});
document.addEventListener('click',async e=>{
  const jump=e.target.closest('[data-jump]');if(jump){showSlide(Number(jump.dataset.jump));return;}
  const answer=e.target.closest('.quiz-option');if(answer){const wrapper=answer.closest('[data-quiz]'),[id,index]=wrapper.dataset.quiz.split(':'),module=COURSE.modules.find(m=>m.id===id);state.answers[wrapper.dataset.quiz]=Number(answer.dataset.option);renderQuiz(module,Number(index));saveState();updateCompletion();return;}
  const copy=e.target.closest('.copy-code');if(copy){try{await navigator.clipboard.writeText(copy.parentElement.querySelector('pre').textContent);copy.textContent='Copied';}catch(err){copy.textContent='Select code to copy';}setTimeout(()=>copy.textContent='Copy',2500);return;}
  if(e.target.closest('[data-export]')){exportNotes();return;}
  if(e.target.closest('[data-resume]'))showSlide(rememberedSlide);
});
document.getElementById('moduleJump').addEventListener('change',e=>showSlide(Number(e.target.value)));
document.querySelectorAll('[data-note]').forEach(field=>{field.value=typeof state.notes[field.dataset.note]==='string'?state.notes[field.dataset.note]:'';field.addEventListener('input',()=>{state.notes[field.dataset.note]=field.value;saveState();});});
function exportNotes(){
  const lines=['# '+COURSE.title+' ('+COURSE.code+')','', 'Independent Learning Hub course — personal study notes','Exported: '+new Date().toISOString(),''];
  COURSE.modules.forEach(m=>{lines.push('## '+m.title,'Status: '+(isDone(m)?'Automated checks passed':'In progress'),'',state.notes[m.id]||'(No notes recorded)','','');});
  lines.push('## Capstone',state.notes.capstone||'(No capstone notes recorded)');
  const blob=new Blob([lines.join('\n')],{type:'text/markdown;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=COURSE.code.toLowerCase()+'-study-notes.md';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
document.addEventListener('keydown',e=>{
  if(e.target.closest('input,textarea,select,button,a,summary,[contenteditable="true"]')||e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==='ArrowRight'||e.key===' '){e.preventDefault();navigate(1);}
  if(e.key==='ArrowLeft'){e.preventDefault();navigate(-1);}
  if(e.key==='Home'){e.preventDefault();showSlide(0);}
  if(e.key==='End'){e.preventDefault();showSlide(slides.length-1);}
});
let touchStart=null;
document.getElementById('deck').addEventListener('touchstart',e=>{if(e.target.closest('input,textarea,select,button,a,summary,pre')){touchStart=null;return;}const t=e.changedTouches[0];touchStart={x:t.screenX,y:t.screenY};},{passive:true});
document.getElementById('deck').addEventListener('touchend',e=>{if(!touchStart)return;const t=e.changedTouches[0],dx=t.screenX-touchStart.x,dy=t.screenY-touchStart.y;if(Math.abs(dx)>70&&Math.abs(dx)>Math.abs(dy)*1.8)navigate(dx<0?1:-1);touchStart=null;},{passive:true});
COURSE.modules.forEach(m=>{m.quiz.forEach((_,i)=>renderQuiz(m,i));if(state.labs[m.id]===true){const form=document.querySelector('[data-lab="'+m.id+'"]');form.querySelector('.lab-result').textContent='Lab check passed in this browser.';form.querySelector('.lab-result').classList.add('success');}});
document.querySelector('[data-resume]').hidden=rememberedSlide===0;
showSlide(0,true);updateCompletion();updateStorageStatus();
'''


def lesson_example(lesson):
    if not lesson.get('concreteExample'):
        return ''
    return '<div class="notice"><strong>Concrete example</strong>' + prose(lesson['concreteExample']) + '</div>'


def worked_solution(lab):
    result = ''
    worksheet = lab.get('solutionKind') == 'worksheet'
    if lab.get('solutionCode'):
        result += ('<h3>Work through the worksheet</h3>' + codeblock(lab['solutionCode'], 'Worked solution worksheet')) if worksheet else ('<h3>Run these commands</h3>' + codeblock(lab['solutionCode'], 'Worked solution commands or code'))
    if lab.get('solutionOutput'):
        result += ('<h3>Example result</h3>' + codeblock(lab['solutionOutput'], 'Illustrative worksheet result')) if worksheet else ('<h3>Example output</h3>' + codeblock(lab['solutionOutput'], 'Illustrative solution output'))
    if result:
        result += '<h3>Interpret the result</h3>'
    return result + prose(lab['solution'])


def render_course(course):
    c = course
    source = c['source']
    modules = c['modules']
    guide = reference_guide(c['referenceGuide']) if c.get('referenceGuide') else None
    slides = []
    quiz_count = sum(len(m['quiz']) for m in modules)
    title = f'''<div class="hero"><p class="eyebrow">Cybersecurity pathway · Level {c['level']} · {esc(c['code'])}</p>
      <span class="logo-icon">{esc(c['icon'])}</span><h1>{esc(c['title'])}</h1>
      <p class="subtitle">{esc(c['description'])}</p>
      <div class="metrics"><div class="metric"><strong>{len(modules)}</strong><span>learning modules</span></div><div class="metric"><strong>{len(modules)}</strong><span>original labs</span></div><div class="metric"><strong>{quiz_count}</strong><span>knowledge checks</span></div><div class="metric"><strong>1</strong><span>capstone project</span></div></div>
      <div class="hero-actions"><button class="btn primary" data-jump="1">Start course</button><button class="btn" data-resume hidden>Resume learning</button><a class="btn" href="cybersecurity-pathway.html">Explore the pathway</a></div>
      <p class="small muted">Original Learning Hub material aligned to the public {esc(c['code'])} subject outline. Independent of ThinkCyber; no vendor certification or Cyberium access is included.</p></div>'''
    slides.append(slide('', title, 'title', active=True))
    orientation = f'''<div class="two-col"><div class="card"><h3>What you will be able to do</h3>{items(c['outcomes'])}</div><div><div class="card"><h3>Before you start</h3>{items(c['prerequisites'])}</div><div class="card"><h3>Tools and materials</h3>{items(c['tools'])}</div></div></div>
      <div class="notice"><p>Each module follows four steps: learn the concepts, inspect a worked example, complete the practical task, and answer two knowledge checks. Use the supplied data or an isolated system you own. Commands are learning material; this page does not execute them.</p><p>Pass the lab answer and both questions to mark a module complete. The capstone is assessed with a separate self-review rubric.</p></div>
      <p class="storage-status source-note"></p>'''
    slides.append(slide('Your learning plan', orientation, 'orientation'))
    module_buttons = ''.join(f'<button class="module-link" data-jump="{3+i*4}" data-id="{esc(m["id"])}"><strong>{i+1:02d} · {esc(m["title"])}</strong><small>{esc(m["sourceTitle"])}</small><small class="module-state">Open module</small></button>' for i,m in enumerate(modules))
    mapping = f'<p>Choose a module or follow the sequence. The source outline lists {source["moduleCount"]} modules; all are represented here.</p><div class="module-list" style="margin-top:20px">{module_buttons}</div><p class="source-note">Scope checked {esc(source["checkedAt"])} · Public outline {esc(source["version"])}. The source comparison near the end records unpublished topics and source differences.</p>'
    slides.append(slide('Module map', mapping, 'map'))
    for index, m in enumerate(modules):
        module = m['id']
        eyebrow = f'<p class="eyebrow">Module {index+1} of {len(modules)} · {esc(m["sourceTitle"])}</p>'
        lessons = ''.join(f'<section class="card"><h3>{esc(l["title"])}</h3>{prose(l["body"])}{lesson_example(l)}</section>' for l in m['lessons'])
        slides.append(slide(m['title'], eyebrow + f'<div class="notice">{prose(m["objective"])}</div>' + lessons, 'lesson', module))
        ex = m['example']
        slides.append(slide(ex['title'], eyebrow + codeblock(ex['code']) + f'<div class="card"><h3>Read the evidence</h3>{prose(ex["explanation"])}</div>' + f'<p class="source-note">Public topic mapping: {esc(" · ".join(m["sourceTopics"]))}</p>', 'example', module))
        lab = m['lab']
        lab_body = eyebrow + f'<div class="notice"><h3>Setup</h3>{prose(lab["setup"])}</div>'
        lab_body += codeblock(lab.get('code', ''), 'Lab fixture or commands')
        lab_body += f'<div class="card"><h3>Your task</h3>{items(lab["steps"], ordered=True)}<h3>Expected result</h3>{prose(lab["expected"])}</div>'
        lab_body += f'''<form class="lab-check" data-lab="{esc(module)}"><label for="answer-{esc(module)}">{esc(lab['check']['question'])}</label><div class="lab-input-row"><input id="answer-{esc(module)}" name="answer" autocomplete="off" required placeholder="Enter your answer"><button type="submit" class="btn primary">Check answer</button></div><p class="lab-result feedback" role="status" aria-live="polite"></p></form>
          <details><summary>Reveal the worked solution</summary>{worked_solution(lab)}</details>
          <label class="note-label" for="note-{esc(module)}">Your investigation notes</label><textarea class="module-notes" id="note-{esc(module)}" data-note="{esc(module)}" placeholder="Record your working, observations and remaining questions."></textarea><p class="storage-status source-note"></p>'''
        slides.append(slide(lab['title'], lab_body, 'lab', module))
        questions = ''
        for qi, q in enumerate(m['quiz']):
            options = ''.join(f'<button type="button" class="quiz-option" data-option="{oi}" aria-pressed="false"><span class="choice-letter">{chr(65+oi)}</span><span>{esc(o)}</span></button>' for oi,o in enumerate(q['options']))
            questions += f'<section class="quiz-card" data-quiz="{esc(module)}:{qi}"><h3>{qi+1}. {esc(q["question"])}</h3><div class="quiz-options">{options}</div><p class="quiz-result feedback" role="status" aria-live="polite"></p></section>'
        questions += f'<p class="module-completion" data-completion="{esc(module)}"></p>'
        slides.append(slide('Check your understanding', eyebrow + questions, 'quiz', module))
    tail_start = len(slides)
    cap = c['capstone']
    rubric = ''.join(f'<tr><td>{esc(r["criterion"])}</td><td>{r["points"]}</td></tr>' for r in cap['rubric'])
    cap_body = f'<div class="notice">{prose(cap["scenario"])}</div><div class="two-col"><div class="card"><h3>Deliverables</h3>{items(cap["deliverables"],True)}</div><div class="card"><h3>Self-review rubric</h3><table><thead><tr><th>Criterion</th><th>Points</th></tr></thead><tbody>{rubric}</tbody></table><p class="small">Score your evidence against each criterion. This project is not automatically graded.</p></div></div><details><summary>Model approach and review notes</summary>{prose(cap["solution"])}</details><label class="note-label" for="capstone-notes">Your capstone record</label><textarea id="capstone-notes" class="module-notes" data-note="capstone" placeholder="Record your results and rubric score."></textarea>'
    slides.append(slide(cap['title'], cap_body, 'capstone'))
    rows = ''.join(f'<tr><td>{esc(m["sourceTitle"])}</td><td>{esc("; ".join(m["sourceTopics"]))}</td><td>{esc(m["title"])}</td></tr>' for m in modules)
    limitations = source['limitations']
    coverage = f'''<div class="notice"><p><strong>What is verified:</strong> {source['moduleCount']} public module headings and {source['visibleTopicCount']} displayed topic headings from the dated official outline. The supplier advertises {source['topicCount']} topics in total; {source['topicCount']-source['visibleTopicCount']} headings are not disclosed in that outline.</p><p>These independent lessons cover the public scope with new explanations, synthetic examples and exercises. Undisclosed topics, paid books, proprietary labs, simulator access and certification are outside the verified mapping.</p></div>
      <p>{link(source['courseUrl'],'Innovations course listing')} · {link(source['syllabusUrl'],'Official public syllabus PDF')} · Version {esc(source['version'])}, dated {esc(source['date'])}; checked {esc(source['checkedAt'])}.</p>
      <details><summary>Source differences and limits</summary>{items(limitations)}</details>
      <table class="source-table"><thead><tr><th>Public module</th><th>Public topics covered</th><th>Original lesson</th></tr></thead><tbody>{rows}</tbody></table>'''
    slides.append(slide('Source and coverage record', coverage, 'sources'))
    references = '<ul class="reference-list">' + ''.join('<li>'+link(r['url'],r['title'])+'</li>' for r in c['references']) + '</ul>'
    glossary = ''
    for g in c['glossary']:
        example = f'<div class="notice"><strong>Example</strong>{prose(g["example"])}</div>' if g.get('example') else ''
        glossary += f'<div class="card"><h3>{esc(g["term"])}</h3>{prose(g["definition"])}{example}</div>'
    guide_body = render_reference_guide(guide) + '<h3>Further reading</h3>' if guide else ''
    reference_title = 'RFC reference and key terms' if guide else 'Further study and key terms'
    slides.append(slide(reference_title, guide_body + references + '<h3 style="margin-top:28px">Key terms</h3>' + glossary, 'references'))
    review_index = len(slides)
    cheat_index = review_index + 1
    complete = f'<div class="hero"><h2>Course review</h2><p>Use your evidence and the checks to assess your progress. Keep the final cheat sheet handy for practice.</p><div class="summary-status" id="completionSummary" role="status"></div><div class="button-row"><button class="btn primary" data-jump="{cheat_index}">Open cheat sheet</button><button class="btn" data-jump="2">Review module progress</button><button class="btn" data-export>Export study notes</button><a class="btn" href="cybersecurity-pathway.html">Continue the pathway</a><a class="btn" href="index.html">All courses</a></div><p class="storage-status source-note"></p><p class="small muted">Completion records are personal study aids, not a professional certification or an assessment of workplace readiness.</p></div>'
    slides.append(slide('', complete, 'complete'))
    cheat = c['cheatSheet']
    cheat_cards = []
    for section in cheat['sections']:
        entries = ''.join(f'<div class="cheat-item"><dt>{esc(entry["label"])}</dt><dd>{prose(entry["detail"])}</dd></div>' for entry in section['items'])
        commands = codeblock(section.get('code', ''), 'Cheat sheet commands')
        cheat_cards.append(f'<section class="card cheat-card"><h3>{esc(section["title"])}</h3><dl class="cheat-list">{entries}</dl>{commands}</section>')
    reference_action = f'<button class="btn" data-jump="{tail_start+2}">Open RFC reference</button>' if guide else ''
    companion = ''
    if c.get('packetJourneys'):
        companion = '<section class="card" style="margin:22px 0"><h3>Worked packet examples: one home network, four journeys</h3><p>Follow fresh Wi-Fi and DHCP setup, a local SFTP file transfer, a Slack conversation and email between providers. Inspect all seven layer positions, protocol fields, addresses, ports and encryption at each step.</p><div class="button-row"><a class="btn primary" href="network-packet-journeys.html">Open the interactive packet journeys</a><a class="btn" href="network-packet-journeys.html#rfc-reference">RFC reference table</a><a class="btn" href="network-packet-journeys.html#key-terms">Key terms with examples</a></div></section>'
    cheat_body = f'<p class="eyebrow">LEVEL {c["level"]} · {esc(c["code"])} · QUICK REFERENCE</p><div class="cheat-intro">{prose(cheat["intro"])}</div>{companion}<div class="cheat-grid">{"".join(cheat_cards)}</div><div class="button-row">{reference_action}<button class="btn" data-jump="{review_index}">Back to course review</button><a class="btn" href="cybersecurity-pathway.html">Continue the pathway</a></div>'
    slides.append(slide(c['title'] + ' — Cheat Sheet', cheat_body, 'cheatsheet'))
    metadata = {'code':c['code'],'title':c['title'],'modules':[{'id':m['id'],'title':m['title'],'start':3+i*4,'check':m['lab']['check'],'quiz':m['quiz']} for i,m in enumerate(modules)]}
    options = '<option value="0">Course overview</option><option value="1">Learning plan</option><option value="2">Module map</option>'
    options += ''.join(f'<option value="{3+i*4}">{i+1:02d} · {esc(m["title"])}</option>' for i,m in enumerate(modules))
    reference_label = 'RFC reference + key terms' if guide else 'Further study'
    options += ''.join(f'<option value="{tail_start+i}">{label}</option>' for i,label in enumerate(['Capstone project','Sources and coverage',reference_label,'Course review','Cheat Sheet']))
    extra_css = EXTRA_CSS + ('\n' + RFC_GUIDE_CSS if guide else '')
    course_js = COURSE_JS + ('\n' + RFC_GUIDE_JS if guide else '')
    page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><link rel="icon" type="image/svg+xml" href="favicon.svg"><title>{esc(c['title'])} · {c['code']} · Learning Hub</title><meta name="description" content="{esc(c['description'])}"><style>{BASE_CSS}\n{extra_css}</style></head><body>
<div class="progress" id="progress"></div><a href="index.html" class="close-btn" aria-label="Back to all courses">&times;</a>
<button class="theme-toggle" id="themeToggle" onclick="toggleTheme()" aria-label="Toggle theme">&#x263E;</button><button class="nav-toggle" id="navToggle" onclick="toggleNav()" aria-label="Toggle navigation" aria-expanded="true">&#x2630;</button>
<nav class="course-toolbar" aria-label="Course sections"><a href="cybersecurity-pathway.html" class="path-link">Cyber pathway</a><label for="moduleJump">Jump to</label><select id="moduleJump" aria-label="Jump to course section">{options}</select><span class="module-status" id="moduleStatus"></span></nav>
<main class="deck" id="deck">{''.join(slides)}</main><div class="slide-counter" id="counter" aria-live="polite">1 / {len(slides)}</div><div class="nav"><button id="prevButton" onclick="navigate(-1)">Prev</button><button id="nextButton" onclick="navigate(1)">Next</button></div>
<script>const COURSE={js(metadata)};\n{course_js}</script><script src="glossary-terms.js"></script></body></html>'''
    return page, len(slides)


def render_pathway(courses):
    level_names = {1:'Foundations',2:'Network research',3:'Professional practice',4:'Advanced investigation and security'}
    level_intro = {1:'Build the networking, Linux, programming, web and AI vocabulary used throughout the pathway.',2:'Connect the foundations to network inspection, service discovery, authentication and defensive controls.',3:'Choose a specialization: Windows investigation, SOC operations or authorized penetration testing.',4:'Extend your practice into Linux evidence, network investigations and Active Directory security.'}
    sections=[]
    for level in range(1,5):
        cards=[]
        for c in courses:
            if c['level'] != level: continue
            count=len(c['modules'])
            cards.append(f'''<a class="path-card" href="{esc(c['filename'])}" data-course="{esc(c['code'])}"><p class="eyebrow">{esc(c['code'])} · Level {level}</p><h3>{esc(c['icon'])} {esc(c['title'])}</h3><p>{esc(c['description'])}</p><p class="card-meta">{count} modules · {count} labs · {count*2} knowledge checks</p><p class="card-meta" data-progress="{esc(c['code'])}">Start learning</p></a>''')
        sections.append(f'<section class="level-section" data-level="{level}"><div class="level-heading"><span class="level-number">L{level}</span><div><h2>{level_names[level]}</h2><p>{level_intro[level]}</p></div></div><div class="path-grid">{"".join(cards)}</div></section>')
    count=sum(len(c['modules']) for c in courses)
    records=''.join(f'<tr><td>{esc(c["code"])}</td><td>{esc(c["title"])}</td><td>{c["source"]["moduleCount"]}</td><td>{c["source"]["visibleTopicCount"]} / {c["source"]["topicCount"]}</td><td>{link(c["source"]["syllabusUrl"],c["source"]["version"])}</td></tr>' for c in courses)
    path_meta=[{'code':c['code'],'modules':[{'id':m['id'],'correct':[q['correct'] for q in m['quiz']]} for m in c['modules']]} for c in courses]
    page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><link rel="icon" type="image/svg+xml" href="favicon.svg"><title>Cybersecurity L1–L4 · Learning Hub</title><meta name="description" content="12 original cybersecurity courses, 108 modules, practical labs and knowledge checks."><style>{BASE_CSS}
body{{height:auto;overflow:auto;}} main{{max-width:1140px;margin:auto;padding:40px 28px 80px;}} .path-header{{padding:34px 0;text-align:center;}}.path-header h1{{font-size:clamp(2.3rem,5vw,3.5rem);}}.path-header p{{max-width:850px;margin:14px auto;font-size:1.1rem;}}.eyebrow{{font-size:.875rem!important;text-transform:uppercase;letter-spacing:.12em;color:var(--text-muted);font-weight:650;}}.path-stats{{display:flex;justify-content:center;flex-wrap:wrap;gap:36px;margin:28px 0;}}.path-stats strong{{font-size:2.2rem;display:block;color:var(--accent);}}.path-stats span{{font-size:.95rem;color:var(--text-muted);}}.path-controls{{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin:24px 0 38px;}}.path-controls button,.home-link{{font:inherit;border:1px solid var(--border-color);background:var(--card-bg);color:var(--text);padding:12px 20px;border-radius:9px;cursor:pointer;text-decoration:none;}}.path-controls button[aria-pressed="true"]{{background:#a94e32;color:white;border-color:#a94e32;}}.level-section{{margin-bottom:46px;}}.level-heading{{display:flex;gap:18px;align-items:center;margin:22px 0;}}.level-heading h2{{font-size:1.6rem;text-align:left;margin-bottom:6px;}}.level-heading p{{font-size:1rem;color:var(--text-muted);}}.level-number{{border:1px solid var(--border-color);border-radius:12px;padding:14px;background:var(--accent2);font-size:1.3rem;font-weight:700;}}.path-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;}}.path-card{{display:flex;flex-direction:column;gap:12px;padding:26px;border:1px solid var(--border-color);border-top:4px solid var(--accent);border-radius:14px;background:var(--card-bg);color:var(--text);text-decoration:none;box-shadow:0 3px 12px var(--shadow);}}.path-card:hover{{border-color:var(--accent);}}.path-card h3{{font-size:1.4rem;}}.path-card p{{font-size:1rem;line-height:1.6;}}.path-card .card-meta{{font-size:.875rem;color:var(--text-muted);}}.path-card .card-meta:first-of-type{{margin-top:auto;}}.path-guide{{background:var(--card-bg);border:1px solid var(--border-color);border-radius:12px;padding:24px;margin:24px 0;}}.path-guide h2{{font-size:1.5rem;text-align:left;}}.path-guide p,.path-guide li{{font-size:1rem;}}.path-guide a{{color:var(--text);overflow-wrap:anywhere;}}.path-guide summary{{font-size:1.1rem;font-weight:650;cursor:pointer;}}.path-guide table{{max-width:none;}}.path-guide td,.path-guide th{{font-size:.9rem;}}button:focus-visible,a:focus-visible,summary:focus-visible{{outline:3px solid var(--accent);outline-offset:3px;}}[hidden]{{display:none!important;}}@media(max-width:900px){{.path-grid{{grid-template-columns:repeat(2,minmax(0,1fr));}}}}@media(max-width:600px){{main{{padding:28px 16px 60px;}}.path-grid{{grid-template-columns:1fr;}}.path-header{{padding-top:45px;}}.path-stats{{gap:20px;}}.path-header p{{font-size:1rem;}}.path-guide table{{display:block;overflow-x:auto;}}.path-controls button{{padding:10px 16px;}}}}</style></head><body>
<button class="theme-toggle" id="themeToggle" aria-label="Toggle theme">&#x263E;</button><main><a class="home-link" href="index.html">All courses</a><header class="path-header"><p class="eyebrow">Learning Hub · Independent study pathway</p><h1>Cybersecurity, from L1 to L4</h1><p>Learn the foundations, inspect evidence, practice investigations and develop security judgment. Each course includes original lessons, worked examples, reproducible exercises and checks with explanations.</p><div class="path-stats"><div><strong>{len(courses)}</strong><span>courses</span></div><div><strong>{count}</strong><span>modules and labs</span></div><div><strong>{count*2}</strong><span>knowledge checks</span></div><div><strong>{len(courses)}</strong><span>capstone projects</span></div></div></header>
<nav class="path-controls" aria-label="Filter by level"><button data-filter="all" aria-pressed="true">All levels</button>{''.join(f'<button data-filter="{i}" aria-pressed="false">L{i}</button>' for i in range(1,5))}</nav>
<div class="path-guide"><h2>Choose your starting point</h2><p>New to cyber? Start with Intro to Cyber, then Linux and Python. Web and AI provide complementary foundations. Continue with Network Research before selecting a Level 3 specialization. Move to Level 4 when you can interpret network traffic, authentication events and host evidence.</p><p>Each module has a lab answer check and two knowledge checks. Progress and notes stay in your browser. Export notes from the course review page. The hub’s optional Offline mode saves these courses for reading; external reference sites and local lab tools need their own access or installation.</p></div>
{''.join(sections)}
<section class="path-guide"><h2>Source scope and independence</h2><p>The 12 courses map to the L1–L4 offerings in the {link('https://www.thinkcyber-innovations.com/cybersecurity-training-catalog','ThinkCyber Innovations catalog')}, checked {DATE}. Web Fundamentals and AI Fundamentals are listed there on request. Security Awareness is outside the level structure; the Group-only SOC AI and AI Engineering entries are not part of this catalog scope.</p><p>The official public PDFs list all 108 module headings and 330 of 841 advertised topic headings. The remaining 511 headings, private books and Cyberium labs are not publicly disclosed. This pathway teaches the verified public scope with independently authored material; it does not include ThinkCyber delivery, endorsement, commercial lab access or certification.</p><details><summary>Compare the verified source outlines</summary><table><thead><tr><th>Code</th><th>Course</th><th>Modules</th><th>Public / advertised topics</th><th>Official PDF</th></tr></thead><tbody>{records}</tbody></table><p>Network Research has 11 headings on its Innovations page versus 10 in its dated PDF; TCP/IP is included within the traffic module here. Linux Forensics uses the dated PDF sequence and also covers the website’s scripting, live-analysis and security topics. Each course records its specific source differences.</p></details></section>
</main><script>const PATH_COURSES={js(path_meta)};
function readPreference(key,fallback){{try{{return localStorage.getItem(key)||fallback;}}catch(e){{return fallback;}}}}
function applyTheme(value){{document.documentElement.setAttribute('data-theme',value);document.getElementById('themeToggle').innerHTML=value==='dark'?'&#x2600;':'&#x263E;';}}
applyTheme(readPreference('theme',matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'));
document.getElementById('themeToggle').addEventListener('click',()=>{{const value=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';applyTheme(value);try{{localStorage.setItem('theme',value);}}catch(e){{}}}});
document.querySelectorAll('[data-filter]').forEach(button=>button.addEventListener('click',()=>{{document.querySelectorAll('[data-filter]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));document.querySelectorAll('[data-level]').forEach(section=>section.hidden=button.dataset.filter!=='all'&&section.dataset.level!==button.dataset.filter);}}));
function updateProgress(){{PATH_COURSES.forEach(c=>{{try{{const state=JSON.parse(localStorage.getItem('learn-cyber:'+c.code+':v1')||'null');if(!state)return;const done=c.modules.filter(m=>state.labs?.[m.id]===true&&m.correct.every((answer,i)=>state.answers?.[m.id+':'+i]===answer)).length;document.querySelector('[data-progress="'+c.code+'"]').textContent=done+' / '+c.modules.length+' modules passed';}}catch(e){{}}}});}}
updateProgress();window.addEventListener('pageshow',updateProgress);window.addEventListener('storage',updateProgress);
</script></body></html>'''
    return page


def update_index(courses, counts):
    path=ROOT/'index.html'
    text=path.read_text()
    start='  // CYBERSECURITY_COURSES_START\n'
    end='  // CYBERSECURITY_COURSES_END\n'
    entries=[]
    for c in courses:
        entries.append({'name':f'L{c["level"]} · {c["title"]} ({c["code"]})','href':c['filename'],'icon':c['icon'],'desc':c['description'],'tags':['Cybersecurity',f'L{c["level"]}',c['code']],'published':DATE,'slides':counts[c['code']],'modules':len(c['modules'])})
    block=start+''.join('  '+js(e)+',\n' for e in entries)+end
    if start in text:
        a=text.index(start);b=text.index(end,a)+len(end);text=text[:a]+block+text[b:]
    else:
        text=text.replace('const COURSES = [\n','const COURSES = [\n'+block,1)
    text=text.replace('20 slides &middot; ${c.published}', '${c.slides || 20} slides${c.modules ? " &middot; " + c.modules + " modules" : ""} &middot; ${c.published}')
    if 'href="cybersecurity-pathway.html"' not in text:
        marker='<div class="course-count" id="courseCount">'
        if marker not in text:
            marker='<div id="courseCount"'
        # Insert the pathway invitation before the catalog count, preserving the hub.
        where=text.find('<div class="course-count"')
        if where<0:where=text.find('<div id="courseCount"')
        if where<0:
            match=re.search(r'<[^>]+id="courseCount"[^>]*>',text)
            if not match:raise ValueError('Course count marker missing')
            where=match.start()
        invitation='<div style="max-width:1200px;margin:24px auto;text-align:center;padding:18px;border:1px solid var(--border-color);border-radius:12px;background:var(--card-bg)"><a href="cybersecurity-pathway.html" style="color:var(--text);font-size:1.1rem;font-weight:600">Cybersecurity L1–L4 pathway</a><p style="margin-top:8px;color:var(--text-muted);font-size:.95rem">12 courses · 108 modules · practical labs and knowledge checks</p></div>\n'
        text=text[:where]+invitation+text[where:]
    extra_pages = re.search(r'const EXTRA_PAGES = (\[[^\]]*\]);', text)
    if not extra_pages:
        raise ValueError('Offline extra pages list missing')
    pages = list(dict.fromkeys(ast.literal_eval(extra_pages.group(1)) + ['cybersecurity-pathway.html', 'network-packet-journeys.html']))
    replacement = '[' + ', '.join(repr(page) for page in pages) + ']'
    text = text[:extra_pages.start(1)] + replacement + text[extra_pages.end(1):]
    path.write_text(text)


def update_glossary(courses):
    path=ROOT/'glossary-terms.js';text=path.read_text()
    start='  // CYBERSECURITY_GLOSSARY_START\n';end='  // CYBERSECURITY_GLOSSARY_END\n'
    if start in text:
        a=text.index(start);b=text.index(end,a)+len(end);text=text[:a]+text[b:]
    # Compare exact existing term values; preserve their established definitions.
    names=set(re.findall(r'\{t:\s*"([^"]+)"',text))
    records=[]
    for c in courses:
        for g in c['glossary']:
            if g['term'].lower() in {n.lower() for n in names}:continue
            names.add(g['term']);records.append({'t':g['term'],'d':g['definition'],'tags':['Cybersecurity',c['code']]})
    block=start+''.join('  '+js(r)+',\n' for r in records)+end
    text=text.replace('const GLOSSARY_TERMS = [\n','const GLOSSARY_TERMS = [\n'+block,1)
    path.write_text(text)
    return len(records)


def main():
    missing=[c for c in CODES if not (CONTENT/(c.lower()+'.json')).exists()]
    if missing:raise SystemExit('Content still missing: '+', '.join(missing))
    courses=[json.loads((CONTENT/(c.lower()+'.json')).read_text()) for c in CODES]
    counts={}
    for c in courses:
        page,count=render_course(c);(ROOT/c['filename']).write_text(page);counts[c['code']]=count
    (ROOT/'cybersecurity-pathway.html').write_text(render_pathway(courses))
    networking = ROOT / 'networking.html'
    text = networking.read_text()
    marker = r'(<!-- NETWORK_RFC_REFERENCE_START -->).*?(<!-- NETWORK_RFC_REFERENCE_END -->)'
    text, replacements = re.subn(marker, lambda m: m[1] + '\n' + render_reference_guide(reference_guide('networking')) + '\n' + m[2], text, flags=re.S)
    if replacements != 1:
        raise ValueError('Networking course must have one shared RFC reference block')
    networking.write_text(text)
    build_packet_journeys(ROOT)
    update_index(courses,counts);terms=update_glossary(courses)
    stats={'courses':len(courses),'modules':sum(len(c['modules']) for c in courses),'labs':sum(len(c['modules']) for c in courses),'knowledgeChecks':sum(len(m['quiz']) for c in courses for m in c['modules']),'capstones':len(courses),'cheatSheets':len(courses),'slides':sum(counts.values()),'slidesByCourse':counts,'glossaryTermsAdded':terms,'sourceCheckedAt':DATE}
    (CONTENT/'build-summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(json.dumps(stats,indent=2))


if __name__=='__main__':main()
