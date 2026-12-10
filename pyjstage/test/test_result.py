import os
from pyjstage.parser import Parser
from pyjstage.service import Service
from pyjstage.status import Status
from pyjstage.errors import UnknownServiceCodeError
from unittest import TestCase


RESOURCES_DIR = os.path.join(os.path.dirname(__file__), 'resources')


class TestResult(TestCase):
    def setUp(self):
        self.parser = Parser()

    def tearDown(self):
        pass

    def test_parse_search(self):
        with open(os.path.join(RESOURCES_DIR, 'search.xml'), 'r') as f:
            xml_result = f.read()
        ret = self.parser.parse(xml_result.encode('utf-8'))
        self.assertEqual(ret.status, Status.OK.value)
        self.assertEqual(ret.servicecd, Service.SEARCH.value)
        self.assertTrue(ret.message is None)
        self.assertTrue(ret.total_results > 0)
        self.assertEqual(ret.start_index, 1)
        self.assertEqual(ret.items_per_page, 3)
        self.assertEqual(len(ret.entries), 3)
        # Co-authors arrive as separate <name> siblings inside one language block.
        first_authors = ret.entries[0].author
        self.assertEqual(first_authors['en'], ['Satoshi Kato', 'Kenji Takaesu'])
        self.assertEqual(first_authors['ja'], ['加藤 敏', '高江洲 健次'])
        self.assertEqual(ret.entries[1].author['en'], ['Kenji Hashimoto'])

    def test_parse_list(self):
        with open(os.path.join(RESOURCES_DIR, 'list.xml'), 'r') as f:
            xml_result = f.read()
        ret = self.parser.parse(xml_result.encode('utf-8'))
        self.assertEqual(ret.status, Status.OK.value)
        self.assertEqual(ret.servicecd, Service.LIST.value)
        self.assertTrue(ret.message is None)
        self.assertTrue(ret.total_results > 0)
        self.assertEqual(ret.start_index, 1)
        self.assertEqual(ret.items_per_page, 1)
        self.assertEqual(len(ret.entries), 1)

    def test_unknown_service_code_raises_domain_error(self):
        xml_text = b'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xml:lang="ja">
  <result><status>0</status><message/></result>
  <title>x</title><link href="h"/><id>i</id>
  <updated>2020-01-01T00:00+09:00</updated>
  <servicecd>9</servicecd>
  <opensearch:totalResults>0</opensearch:totalResults>
  <opensearch:startIndex>1</opensearch:startIndex>
  <opensearch:itemsPerPage>0</opensearch:itemsPerPage>
</feed>'''
        with self.assertRaises(UnknownServiceCodeError) as context:
            self.parser.parse(xml_text)
        self.assertIn('9', str(context.exception))
