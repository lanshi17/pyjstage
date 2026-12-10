import os
from pyjstage.parser import Parser
from pyjstage.service import Service
from pyjstage.status import Status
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
