import json,time
from fastapi import FastAPI,HTTPException,Header,Depends
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.schemas.health import HealthResponse
from backend.app.schemas.research import ResearchRequest,ResearchResponse,Credentials
from backend.app.services.research_service import ResearchServiceError,generate_research_report
from backend.app.services.store import connect,init_db,hash_password,verify_password,issue_token,read_token
app=FastAPI(title=settings.app_name,version='1.0.0',description='Gemini-powered multi-agent research workspace with source discovery and private research history.')
app.add_middleware(CORSMiddleware,allow_origins=list(settings.frontend_origins),allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
@app.on_event('startup')
def startup():init_db()
def current_user(authorization:str|None=Header(default=None)):
 if not authorization or not authorization.lower().startswith('bearer '):raise HTTPException(401,'Please sign in to access your private research workspace.')
 uid=read_token(authorization.split(' ',1)[1]);
 if not uid:raise HTTPException(401,'Your session has expired. Please sign in again.')
 return uid
@app.get('/')
def root():return {'name':settings.app_name,'status':'running','version':'1.0.0'}
@app.get('/api/health',response_model=HealthResponse)
def health():return HealthResponse(status='healthy',service=settings.app_name,version='1.0.0')
@app.post('/api/auth/register')
def register(data:Credentials):
 email=data.email.strip().lower()
 if '@' not in email or '.' not in email.rsplit('@',1)[-1]:raise HTTPException(422,'Enter a valid email address.')
 try:
  with connect() as c:uid=c.execute('INSERT INTO users(email,password_hash,created_at) VALUES(?,?,?) RETURNING id',(email,hash_password(data.password),int(time.time()))).fetchone()['id']
 except Exception as e:
  if 'unique' in str(e).lower():raise HTTPException(409,'An account with this email already exists.')
  raise
 try:return {'token':issue_token(uid),'email':email}
 except RuntimeError as e:raise HTTPException(503,str(e))
@app.post('/api/auth/login')
def login(data:Credentials):
 with connect() as c:u=c.execute('SELECT * FROM users WHERE email=?',(data.email.strip().lower(),)).fetchone()
 if not u or not verify_password(data.password,u['password_hash']):raise HTTPException(401,'Email or password is incorrect.')
 try:return {'token':issue_token(u['id']),'email':u['email']}
 except RuntimeError as e:raise HTTPException(503,str(e))
@app.get('/api/auth/me')
def me(uid:int=Depends(current_user)):
 with connect() as c:u=c.execute('SELECT email FROM users WHERE id=?',(uid,)).fetchone()
 if not u:raise HTTPException(401,'Account no longer exists.')
 return {'email':u['email']}
@app.post('/api/research',response_model=ResearchResponse)
def research(data:ResearchRequest,uid:int=Depends(current_user)):
 try:result=generate_research_report(data.question)
 except ValueError as e:raise HTTPException(422,str(e))
 except ResearchServiceError as e:raise HTTPException(e.status_code,str(e))
 with connect() as c:
  cur=c.execute('INSERT INTO research(user_id,question,title,model,report,verification_status,limitations,agents_json,sources_json,created_at) VALUES(?,?,?,?,?,?,?,?,?,?) RETURNING id',(uid,result['question'],result['question'],result['model'],result['report'],result['verification_status'],result['limitations'],json.dumps(result['agents']),json.dumps(result['sources']),int(time.time())))
  result['id']=cur.fetchone()['id']
 return result
@app.get('/api/research')
def history(uid:int=Depends(current_user)):
 with connect() as c:rows=c.execute('SELECT id,question,title,model,verification_status,created_at FROM research WHERE user_id=? ORDER BY created_at DESC',(uid,)).fetchall()
 return [dict(r) for r in rows]
@app.get('/api/research/{research_id}',response_model=ResearchResponse)
def get_research(research_id:int,uid:int=Depends(current_user)):
 with connect() as c:r=c.execute('SELECT * FROM research WHERE id=? AND user_id=?',(research_id,uid)).fetchone()
 if not r:raise HTTPException(404,'Research report was not found in your account.')
 return {'id':r['id'],'question':r['question'],'model':r['model'],'report':r['report'],'verification_status':r['verification_status'],'limitations':r['limitations'],'agents':json.loads(r['agents_json']),'sources':json.loads(r['sources_json'])}
@app.patch('/api/research/{research_id}')
def rename_research(research_id:int,data:dict,uid:int=Depends(current_user)):
 title=str(data.get('title','')).strip()[:200]
 if not title:raise HTTPException(422,'A non-empty title is required.')
 with connect() as c:cur=c.execute('UPDATE research SET title=? WHERE id=? AND user_id=?',(title,research_id,uid))
 if not cur.rowcount:raise HTTPException(404,'Research report not found.')
 return {'status':'updated'}
@app.delete('/api/research/{research_id}')
def delete_research(research_id:int,uid:int=Depends(current_user)):
 with connect() as c:cur=c.execute('DELETE FROM research WHERE id=? AND user_id=?',(research_id,uid))
 if not cur.rowcount:raise HTTPException(404,'Research report not found.')
 return {'status':'deleted'}
