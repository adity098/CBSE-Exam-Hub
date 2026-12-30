"""Extract main annual CBSE sources and validate file signatures; optionally inventory archives."""
import argparse, concurrent.futures, datetime, json, re, urllib.request, urllib.parse, zipfile, io
from pathlib import Path
from bs4 import BeautifulSoup
BASE='https://www.cbse.gov.in/CBSENew/'
SUBJECTS={'041':('Mathematics Standard',r'^MATHEMATICS\s+STANDARD$','2027-02-17'),'086':('Science',r'^SCIENCE$','2027-02-22'),'184':('English Language & Literature',r'^ENGLISH\s+(?:LANGUAGE.*LITERATURE|LITERATURE|LANG.*LIT.*)$','2027-02-26'),'087':('Social Science',r'^SOCIAL\s+SCIENCE$','')}
ROOT=Path(__file__).resolve().parents[1]
def request(url, limit=None):
    req=urllib.request.Request(urllib.parse.quote(url,safe=':/%?=&'),headers={'User-Agent':'Mozilla/5.0','Range':'bytes=0-4095'} if limit else {'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=45) as r:
        if urllib.parse.urlparse(r.url).hostname not in ('www.cbse.gov.in','cbse.gov.in','cbseacademic.nic.in'): raise ValueError('Non-official redirect')
        return r.read(limit) if limit else r.read()
def extract(html, title):
    soup=BeautifulSoup(html,'html.parser')
    for year in range(2022,2026):
        h=soup.find('h2',string=lambda x: x and x.strip()==f'{title} for Class X Examination {year}')
        if not h: continue
        for row in h.find_next('table').find_all('tr'):
            cells=row.find_all('td')
            if not cells: continue
            label=' '.join(cells[0].get_text().upper().split())
            a=row.find('a',href=True)
            if a:
                for code,(name,pattern,_) in SUBJECTS.items():
                    if re.fullmatch(pattern,label): yield (year,code),urllib.parse.urljoin(BASE, a['href'])
def validate(url):
    if not url: return {'url':None,'status':'Not Available','format':None}
    try:
        b=request(url,4096)
        fmt='zip' if b.startswith(b'PK') else 'pdf' if b.startswith(b'%PDF') else None
        return {'url':url if fmt else None,'status':'Verified signature' if fmt else 'Not Available','format':fmt,'source_url':url}
    except Exception as e: return {'url':None,'source_url':url,'status':'Not Available','format':None,'error':str(e)}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--local-html',action='store_true');args=parser.parse_args()
    qp=extract(Path('/tmp/cbseqp.html').read_text() if args.local_html else request(BASE+'question-paper.html'),'Question Paper')
    ms=extract(Path('/tmp/cbsems.html').read_text() if args.local_html else request(BASE+'marking-scheme.html'),'Marking Scheme')
    sources=[dict(qp),dict(ms)]
    print(sources,flush=True)
    jobs=[(y,c,k,sources[k].get((y,c))) for y in range(2022,2026) for c in SUBJECTS for k in range(2)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(lambda j: (*j[:3],validate(j[3])),jobs))
    lookup={(y,c,k):v for y,c,k,v in results}
    records=[]
    for y in range(2022,2026):
        for c,(name,_,date) in SUBJECTS.items():
            q,m=lookup[y,c,0],lookup[y,c,1]
            records.append(dict(id=f'{y}-{c}',year=y,subject=name,code=c,exam_type='Main examination · Term 2' if y==2022 else 'Main annual examination',marks=40 if y==2022 else 80,duration_minutes=120 if y==2022 else 180,paper_set='Official subject bundle',question=q,marking=m,solutions_availability='Official marking scheme' if m['url'] else 'Not Available',verification_date=datetime.date.today().isoformat(),source_page=BASE+'question-paper.html',marking_source_page=BASE+'marking-scheme.html'))
    (ROOT/'backend/data/papers.json').write_text(json.dumps(records,indent=2))
    print([(r['id'],r['question']['status'],r['marking']['status']) for r in records])
if __name__=='__main__': main()
