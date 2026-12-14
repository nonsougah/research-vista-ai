import sys,types,unittest
from unittest.mock import patch
from backend.app.core.config import settings
from backend.app.services import research_service
from backend.app.services.research_service import ResearchServiceError
class FakeModels:
 def __init__(self):self.calls=[]
 def generate_content(self,model,contents):
  self.calls.append(contents.splitlines()[0]); return types.SimpleNamespace(text=f'Output {len(self.calls)}: careful analysis.')
class AgentPipelineTests(unittest.TestCase):
 def test_five_specialist_handoffs_use_one_gemini_client(self):
  models=FakeModels(); fake_genai=types.SimpleNamespace(Client=lambda **kwargs:types.SimpleNamespace(models=models)); fake_google=types.ModuleType('google'); fake_google.genai=fake_genai
  old=settings.gemini_api_key; object.__setattr__(settings,'gemini_api_key','test-key')
  try:
   with patch.dict(sys.modules,{'google':fake_google}),patch.object(research_service,'discover_sources',return_value=[{'title':'A real metadata record','authors':'A. Author','year':2024,'publication':'Journal','doi':'10.1234/example','url':'https://doi.org/10.1234/example','provider':'Crossref'}]):
    result=research_service.generate_research_report('How does careful evaluation improve AI research?')
   self.assertEqual(len(result['agents']),5);self.assertEqual(len(models.calls),5);self.assertEqual(result['agents'][-1]['name'],'Research Report Writer');self.assertEqual(len(result['sources']),1)
  finally:object.__setattr__(settings,'gemini_api_key',old)

 def test_transient_gemini_error_retries_then_succeeds(self):
  class RetryModels:
   def __init__(self): self.calls=0
   def generate_content(self,model,contents):
    self.calls+=1
    if self.calls<3: raise RuntimeError('503 high demand')
    return types.SimpleNamespace(text='Recovered output')
  models=RetryModels(); client=types.SimpleNamespace(models=models)
  with patch.object(research_service.time,'sleep'):
   self.assertEqual(research_service.call(client,'gemini-test','Research Coordinator','prompt'),'Recovered output')
  self.assertEqual(models.calls,3)

 def test_exhausted_gemini_retries_raise_clear_service_error(self):
  class DownModels:
   def generate_content(self,model,contents): raise RuntimeError('503 unavailable')
  with patch.object(research_service.time,'sleep'):
   with self.assertRaises(ResearchServiceError) as caught:
    research_service.call(types.SimpleNamespace(models=DownModels()),'gemini-test','Research Coordinator','prompt')
  self.assertEqual(caught.exception.status_code,503)
  self.assertIn('No incomplete report was saved',str(caught.exception))

if __name__=='__main__':unittest.main()
