import os,tempfile,unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.app.core.config import settings
from backend.app.main import app

class ResearchVistaAPITests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.old=settings.database_path
  object.__setattr__(settings,'database_path',os.path.join(self.tmp.name,'test.db'))
  self.client=TestClient(app); self.client.__enter__()
 def tearDown(self):
  self.client.__exit__(None,None,None); object.__setattr__(settings,'database_path',self.old); self.tmp.cleanup()
 def account(self,email):
  r=self.client.post('/api/auth/register',json={'email':email,'password':'strong-password-123'}); self.assertEqual(r.status_code,200,r.text); return r.json()['token']
 def test_health_does_not_depend_on_gemini(self):
  r=self.client.get('/api/health'); self.assertEqual(r.status_code,200); self.assertEqual(r.json()['status'],'healthy')
 def test_registration_login_and_private_history(self):
  token=self.account('one@example.com'); other=self.account('two@example.com')
  result={'question':'Test research question','model':'gemini-test','report':'## Findings\nA careful result.','verification_status':'no_sources_retrieved','limitations':'Test limitations.','agents':[{'name':'Coordinator','status':'completed','task':'Plan'}],'sources':[]}
  with patch('backend.app.main.generate_research_report',return_value=result):
   saved=self.client.post('/api/research',headers={'Authorization':'Bearer '+token},json={'question':'Test research question'})
  self.assertEqual(saved.status_code,200,saved.text); rid=saved.json()['id']
  self.assertEqual(len(self.client.get('/api/research',headers={'Authorization':'Bearer '+token}).json()),1)
  self.assertEqual(self.client.get('/api/research',headers={'Authorization':'Bearer '+other}).json(),[])
  self.assertEqual(self.client.get(f'/api/research/{rid}',headers={'Authorization':'Bearer '+other}).status_code,404)
  loaded=self.client.get(f'/api/research/{rid}',headers={'Authorization':'Bearer '+token})
  self.assertEqual(loaded.status_code,200)
  renamed=self.client.patch(f'/api/research/{rid}',headers={'Authorization':'Bearer '+token},json={'title':'A better title'})
  self.assertEqual(renamed.status_code,200)
  self.assertEqual(self.client.get('/api/research',headers={'Authorization':'Bearer '+token}).json()[0]['question'],'Test research question')
  self.assertEqual(self.client.get('/api/research',headers={'Authorization':'Bearer '+token}).json()[0]['title'],'A better title')
  self.assertEqual(self.client.delete(f'/api/research/{rid}',headers={'Authorization':'Bearer '+token}).status_code,200)
 def test_auth_required(self):
  self.assertEqual(self.client.get('/api/research').status_code,401)
 def test_both_local_frontend_origins_pass_cors_preflight(self):
  for origin in ('http://localhost:5173','http://127.0.0.1:5173'):
   r=self.client.options('/api/health',headers={'Origin':origin,'Access-Control-Request-Method':'GET'})
   self.assertIn(r.status_code,(200,204)); self.assertEqual(r.headers.get('access-control-allow-origin'),origin)
 def test_duplicate_email_rejected(self):
  self.account('unique@example.com')
  r=self.client.post('/api/auth/register',json={'email':'unique@example.com','password':'strong-password-123'})
  self.assertEqual(r.status_code,409)
if __name__=='__main__':unittest.main()
