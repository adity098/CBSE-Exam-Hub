from pathlib import Path
import json, io, zipfile, urllib.request, urllib.parse, threading, hashlib, os
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
app=FastAPI(title='CBSE Class 10 Exam Hub',version='1.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_methods=['GET'],allow_headers=['*'])
CACHE=ROOT/'.cache'
LOCK=threading.Lock()
def records(): return json.loads((DATA/'papers.json').read_text())
def paper(pid):
    r=next((r for r in records() if r['id']==pid),None)
    if not r: raise HTTPException(404,'Paper not found')
    return r
def document(pid,kind):
    if kind not in ('question','marking'): raise HTTPException(404,'Unknown document type')
    source=paper(pid)[kind]
    if not source.get('url'): raise HTTPException(404,'Not Available')
    return source
def load_archive(pid,kind):
    source=document(pid,kind); url=source['url']
    if urllib.parse.urlparse(url).hostname not in ('www.cbse.gov.in','cbse.gov.in','cbseacademic.nic.in'): raise HTTPException(502,'Untrusted source')
    CACHE.mkdir(exist_ok=True)
    path=CACHE/(hashlib.sha256(url.encode()).hexdigest()+'.'+source['format'])
    with LOCK:
        if not path.exists():
            try:
                safe=urllib.parse.quote(url,safe=':/%?=&')
                with urllib.request.urlopen(urllib.request.Request(safe,headers={'User-Agent':'Mozilla/5.0'}),timeout=90) as res:
                    if urllib.parse.urlparse(res.url).hostname not in ('www.cbse.gov.in','cbse.gov.in','cbseacademic.nic.in'): raise ValueError('Unexpected redirect')
                    b=res.read(125*1024*1024+1)
                if len(b)>125*1024*1024: raise ValueError('Archive too large')
                if source['format']=='zip' and not zipfile.is_zipfile(io.BytesIO(b)): raise ValueError('Invalid ZIP')
                if source['format']=='pdf' and not b.startswith(b'%PDF'): raise ValueError('Invalid PDF')
                path.write_bytes(b)
            except Exception as e: raise HTTPException(502,'Could not load official document. Try the CBSE source link.') from e
    return path
@app.get('/api/health')
def health(): return {'status':'ok'}
@app.get('/api/papers')
def list_papers(subject:str|None=None,year:int|None=None,q:str=''):
    return [r for r in records() if (not subject or r['code']==subject) and (not year or r['year']==year) and q.lower() in (r['subject']+' '+str(r['year'])+' '+r['code']+' '+r['paper_set']).lower()]
@app.get('/api/papers/{pid}')
def get_paper(pid:str): return paper(pid)
@app.get('/api/papers/{pid}/{kind}/files')
def files(pid:str,kind:str):
    path=load_archive(pid,kind)
    if path.suffix=='.pdf': return [{'id':0,'name':'Official document.pdf'}]
    try:
        with zipfile.ZipFile(path) as z:
            return [{'id':i,'name':n.filename} for i,n in enumerate(z.infolist()) if n.filename.lower().endswith('.pdf') and n.file_size<=60*1024*1024]
    except Exception as e: raise HTTPException(502,'Unable to read official ZIP') from e
@app.get('/api/papers/{pid}/{kind}/pdf/{index}')
def pdf(pid:str,kind:str,index:int,download:bool=False):
    path=load_archive(pid,kind)
    try:
        if path.suffix=='.pdf':
            if index!=0: raise ValueError()
            data=path.read_bytes(); name='official-document.pdf'
        else:
            with zipfile.ZipFile(path) as z:
                if index<0: raise ValueError()
                n=z.infolist()[index]
                if not n.filename.lower().endswith('.pdf') or n.file_size>60*1024*1024: raise ValueError()
                data=z.read(n); name=Path(n.filename).name
        if not data.startswith(b'%PDF'): raise ValueError()
    except Exception as e: raise HTTPException(404,'PDF unavailable') from e
    return Response(data,media_type='application/pdf',headers={'Content-Disposition':('attachment' if download else 'inline')+"; filename*=UTF-8''"+urllib.parse.quote(name)})
@app.get('/api/mcq/{subject}')
def mcq(subject:str):
    bank=json.loads((DATA/'mcq.json').read_text())
    if subject not in bank: raise HTTPException(404,'Subject not found')
    return bank[subject]
DIST=ROOT.parent/'frontend/dist'
if DIST.exists():
    app.mount('/assets',StaticFiles(directory=DIST/'assets'),name='assets')
    @app.get('/{route:path}')
    def frontend(route:str): return FileResponse(DIST/'index.html')
