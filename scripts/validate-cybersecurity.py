#!/usr/bin/env python3
"""Check curriculum completeness, answer schemas, links and generated scripts."""
import json
import re
import subprocess
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EXPECTED={'XE101':(1,9,50,27),'XE103':(1,7,44,28),'XE105':(1,8,47,32),
          'XE107':(1,5,39,25),'XE109':(1,6,73,24),'NX201':(2,10,73,30),
          'NX212':(3,11,82,22),'NX220':(3,10,73,30),'ZX301':(3,9,85,27),
          'NX215':(4,9,84,27),'NX216':(4,14,123,28),'ZX305':(4,10,68,30)}
errors=[]

def check(condition,message):
    if not condition:errors.append(message)

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.ids=[];self.slides=[];self.links=[];self.scripts=[];self.inline=False;self.buffer=[];self.quizzes=0;self.labs=0
        self.options=[];self.option=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='div' and 'slide' in a.get('class','').split():self.slides.append(a)
        if tag in ('a','script','link'):
            value=a.get('href',a.get('src'))
            if value:self.links.append(value)
        if tag=='section' and 'data-quiz' in a:self.quizzes+=1
        if tag=='form' and 'data-lab' in a:self.labs+=1
        if tag=='option':self.option={'value':a.get('value',''),'label':''}
        if tag=='script' and 'src' not in a:self.inline=True;self.buffer=[]
    def handle_data(self,data):
        if self.inline:self.buffer.append(data)
        if self.option is not None:self.option['label']+=data
    def handle_endtag(self,tag):
        if tag=='script' and self.inline:self.scripts.append(''.join(self.buffer));self.inline=False
        if tag=='option' and self.option is not None:
            self.options.append(self.option);self.option=None

lesson_bodies=[]
all_courses=[]
syntax=[]
summaries=[]
for code,(level,modules,topics,visible) in EXPECTED.items():
    file=ROOT/'curriculum'/(code.lower()+'.json')
    if not file.exists():errors.append(f'{code}: content file missing');continue
    try:c=json.loads(file.read_text())
    except Exception as e:errors.append(f'{code}: invalid JSON: {e}');continue
    all_courses.append(c)
    check(c['code']==code and c['level']==level,f'{code}: incorrect identity or level')
    check(len(c['modules'])==modules,f'{code}: wrong module count')
    check((c['source']['moduleCount'],c['source']['topicCount'],c['source']['visibleTopicCount'])==(modules,topics,visible),f'{code}: source counts differ from independently checked PDFs')
    check(c['source']['syllabusUrl']==f'https://thinkcybergroup.com/assets/syllabus/{code}-syllabus.pdf',f'{code}: unexpected source URL')
    check(c['source']['version']==('V261109' if code=='XE109' else 'V261012'),f'{code}: unexpected source version')
    check(len(c['source']['limitations'])>0,f'{code}: source limitations absent')
    check(sum(r['points'] for r in c['capstone']['rubric'])==100,f'{code}: capstone rubric must total 100')
    check(len(c['capstone']['deliverables'])>=3,f'{code}: insufficient capstone deliverables')
    check(len(c['references'])>=2,f'{code}: technical primary references absent')
    check(len({m['id'] for m in c['modules']})==modules,f'{code}: duplicate module IDs')
    check(sum(len(m['sourceTopics']) for m in c['modules'])==visible,f'{code}: public topic mapping count does not match the verified outline')
    cheat=c.get('cheatSheet',{})
    check(bool(cheat.get('intro','').strip()),f'{code}: cheat sheet introduction missing')
    sections=cheat.get('sections',[])
    check(len(sections)>=4,f'{code}: cheat sheet needs practical reference sections')
    check(len({s['title'] for s in sections})==len(sections),f'{code}: duplicate cheat sheet section headings')
    module_ids={m['id'] for m in c['modules']}
    covered=set()
    entry_count=0
    for section in sections:
        ids=set(section.get('moduleIds',[]));covered.update(ids)
        check(bool(ids) and ids<=module_ids,f'{code}: cheat sheet references unknown or no modules')
        check(bool(section.get('title','').strip()) and bool(section.get('items')),f'{code}: empty cheat sheet section')
        for entry in section.get('items',[]):
            entry_count+=1
            check(bool(entry.get('label','').strip()) and len(entry.get('detail','').split())>=4,f'{code}: incomplete cheat sheet entry')
    check(covered==module_ids,f'{code}: cheat sheet does not cover all modules')
    check(entry_count>=12,f'{code}: cheat sheet needs at least twelve useful entries')
    check(all(bool(g.get('example','').strip()) for g in c['glossary']),f'{code}: glossary term example missing')
    wordcounts=[]
    for i,m in enumerate(c['modules']):
        label=f'{code}/{m["id"]}'
        check(m['id']==f'm{i+1:02d}',label+': nonsequential module ID')
        check(len(m['lessons'])>=3,label+': fewer than three lessons')
        check(bool(m['sourceTopics']),label+': no public topic mapping')
        for lesson in m['lessons']:
            check(len(lesson['body'].split())>=30,label+': lesson explanation is too thin')
            check(bool(lesson.get('concreteExample','').strip()),label+': lesson example missing')
            lesson_bodies.append(lesson['body'])
        lab=m['lab'];check(len(lab['steps'])>=3,label+': lab needs at least three actionable steps')
        check(len(lab['solution'].split())>=15,label+': missing worked solution')
        check(bool(lab.get('solutionCode','').strip()),label+': runnable solution or worksheet missing')
        check(bool(lab.get('solutionOutput','').strip()),label+': sample solution output missing')
        check(len(m['example']['explanation'].split())>=12,label+': missing example interpretation')
        check(isinstance(lab['check']['answer'],str) and bool(lab['check']['answer'].strip()),label+': invalid lab answer')
        check(all(isinstance(a,str) for a in lab['check'].get('aliases',[])),label+': invalid lab answer alias')
        check(len(m['quiz'])==2,label+': must have two questions')
        for q in m['quiz']:
            check(isinstance(q['correct'],int) and 0<=q['correct']<len(q['options']),label+': invalid correct option index')
            check(len(set(q['options']))==len(q['options'])>=3,label+': duplicate or too few options')
            check(len(q['explanation'].split())>=7,label+': explanation too short')
        text=' '.join(l['body'] for l in m['lessons'])+' '+m['example']['explanation']+' '+' '.join(lab['steps'])+' '+lab['solution']
        wordcounts.append(len(text.split()))
        check(len(text.split())>=230,label+': insufficient substantive instructional content')
    page_path=ROOT/c['filename']
    if not page_path.exists():errors.append(f'{code}: generated HTML missing');continue
    raw=page_path.read_text();page=Page();page.feed(raw)
    check(len(page.slides)==modules*4+8,f'{code}: incorrect generated slide count')
    check(page.slides[-1].get('data-kind')=='cheatsheet',f'{code}: final slide must be the cheat sheet')
    check(sum(s.get('data-kind')=='cheatsheet' for s in page.slides)==1,f'{code}: must have one cheat sheet')
    reference_label='RFC reference + key terms' if c.get('referenceGuide') else 'Further study'
    for label,kind in {'Capstone project':'capstone','Sources and coverage':'sources',reference_label:'references','Course review':'complete','Cheat Sheet':'cheatsheet'}.items():
        option=next((o for o in page.options if o['label']==label),None)
        valid=option is not None and option['value'].isdigit() and 0<=int(option['value'])<len(page.slides)
        check(valid and page.slides[int(option['value'])].get('data-kind')==kind,f'{code}: section navigation targets the wrong slide for {label}')
    check(sum('active' in s.get('class','').split() for s in page.slides)==1,f'{code}: must have one initially active slide')
    check('active' in page.slides[0].get('class','').split(),f'{code}: first slide must be active')
    check(len(page.ids)==len(set(page.ids)),f'{code}: duplicate HTML IDs')
    check(page.labs==modules and page.quizzes==modules*2,f'{code}: generated exercise count mismatch')
    check(f'1 / {len(page.slides)}</div>' in raw,f'{code}: static slide counter mismatch')
    for target in page.links:
        if target.startswith(('http:','https:','#','mailto:','data:')):continue
        check((ROOT/target.split('#')[0]).exists(),f'{code}: missing local link {target}')
    for number,script in enumerate(page.scripts):syntax.append({'name':f'{c["filename"]}#{number}','code':script})
    check(not re.search(r'\b(?:TODO|FIXME|Lorem ipsum)\b',raw),f'{code}: unfinished placeholder')
    summaries.append({'code':code,'modules':modules,'slides':len(page.slides),'minTeachingWordsPerModule':min(wordcounts),'teachingWords':sum(wordcounts)})

check(len(lesson_bodies)==len(set(lesson_bodies)),'Repeated lesson paragraphs across modules')
for filename in ['index.html','cybersecurity-pathway.html','networking.html','network-packet-journeys.html']:
    path=ROOT/filename
    if not path.exists():errors.append(filename+': missing');continue
    raw=path.read_text();page=Page();page.feed(raw)
    for number,script in enumerate(page.scripts):syntax.append({'name':f'{filename}#{number}','code':script})
    if filename=='network-packet-journeys.html':
        check(len(page.ids)==len(set(page.ids)),'Packet journeys: duplicate HTML IDs')
        for section in ['packet-flows','journey-workspace','rfc-reference','key-terms']:
            check(section in page.ids,'Packet journeys: missing '+section)
        for target in page.links:
            if target.startswith(('http:','https:','mailto:','data:')):continue
            if target.startswith('#'):
                route=target[1:]
                if '/' not in route:check(route in page.ids,'Packet journeys: broken anchor '+target)
            else:check((ROOT/target.split('#')[0]).exists(),'Packet journeys: missing local target '+target)
    if filename=='index.html':
        for code in EXPECTED:check(raw.count(f'"href":"cyber-{code.lower()}.html"')==1,f'{code}: catalog registration missing/duplicated')
        check("'cybersecurity-pathway.html'" in raw,'Pathway landing page absent from offline cache list')
        check("'network-packet-journeys.html'" in raw,'Packet journeys absent from offline cache list')
        check('${c.slides || 20}' in raw,'Catalog should display actual slide counts for new courses')

syntax.append({'name':'glossary-terms.js','code':(ROOT/'glossary-terms.js').read_text()})
node="const fs=require('fs'),vm=require('vm');let bad=0;for(const x of JSON.parse(fs.readFileSync(0,'utf8'))){try{new vm.Script(x.code,{filename:x.name});}catch(e){console.error(e.message);bad++;}}process.exit(bad?1:0);"
result=subprocess.run(['node','-e',node],input=json.dumps(syntax),text=True,capture_output=True)
check(result.returncode==0,'JavaScript syntax error: '+result.stderr)
if errors:
    print('\n'.join('ERROR '+e for e in errors));sys.exit(1)
print(json.dumps({'status':'pass','courses':len(summaries),'cheatSheets':len(summaries),'modules':sum(x['modules'] for x in summaries),'slides':sum(x['slides'] for x in summaries),'teachingWords':sum(x['teachingWords'] for x in summaries),'details':summaries},indent=2))
