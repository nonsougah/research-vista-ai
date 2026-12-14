import unittest
from unittest.mock import patch
from types import SimpleNamespace
from backend.app.services.research_service import discover_sources
class SourceDiscoveryTests(unittest.TestCase):
 @patch('backend.app.services.research_service.requests.get')
 def test_crossref_metadata_is_normalised(self,mock_get):
  mock_get.return_value=SimpleNamespace(raise_for_status=lambda:None,json=lambda:{'message':{'items':[{'title':['A Study'],'author':[{'given':'Ada','family':'Lovelace'}],'published':{'date-parts':[[2024,2,1]]},'container-title':['Journal of Testing'],'DOI':'10.1234/demo','type':'journal-article'}]}})
  found=discover_sources('study research')
  self.assertEqual(len(found),1);self.assertEqual(found[0]['year'],2024);self.assertEqual(found[0]['url'],'https://doi.org/10.1234/demo')

 @patch('backend.app.services.research_service.requests.get')
 def test_unrelated_crossref_titles_are_filtered(self,mock_get):
  mock_get.return_value=SimpleNamespace(raise_for_status=lambda:None,json=lambda:{'message':{'items':[
   {'title':['Artificial Intelligence in Early Cancer Detection'],'DOI':'10.1234/relevant'},
   {'title':['Philosophy of Ancient Music'],'DOI':'10.1234/unrelated'}
  ]}})
  found=discover_sources('artificial intelligence early cancer detection')
  self.assertEqual([x['title'] for x in found],['Artificial Intelligence in Early Cancer Detection'])

 @patch('backend.app.services.research_service.requests.get',side_effect=TimeoutError('offline'))
 def test_source_provider_failure_is_safe_empty_result(self,_):
  self.assertEqual(discover_sources('research topic'),[])
if __name__=='__main__':unittest.main()
