import os
from unittest import TestCase, mock, skipUnless

import requests

from pyjstage.pyjstage import Pyjstage
from pyjstage.service import Service
from pyjstage.status import Status
from pyjstage.query import ListQuery, SearchQuery
from pyjstage.order import SearchOrder


RESOURCES_DIR = os.path.join(os.path.dirname(__file__), 'resources')
RUN_LIVE_API = os.environ.get('JSTAGE_LIVE') == '1'


class _FakeHttpResponse:
    def __init__(self, body: str):
        self.text = body

    def raise_for_status(self):
        pass


def _fixture_response(filename: str) -> _FakeHttpResponse:
    with open(os.path.join(RESOURCES_DIR, filename), encoding='utf-8') as fixture:
        return _FakeHttpResponse(fixture.read())


class TestPyjstage(TestCase):
    def setUp(self):
        self.pyjstage = Pyjstage()

    @mock.patch('requests.get')
    def test_list(self, mock_get):
        mock_get.return_value = _fixture_response('list.xml')
        ret = self.pyjstage.list(issn='2186-6619')
        self.assertEqual(type(ret).__name__, 'ListResult')
        self.assertEqual(ret.status, Status.OK.value)
        self.assertEqual(ret.servicecd, Service.LIST.value)
        self.assertEqual(len(ret.entries), 1)
        url = mock_get.call_args.args[0]
        self.assertIn('service=2', url)
        self.assertIn('issn=2186-6619', url)
        self.assertEqual(mock_get.call_args.kwargs['timeout'], self.pyjstage.timeout)

    @mock.patch('requests.get')
    def test_search(self, mock_get):
        mock_get.return_value = _fixture_response('search.xml')
        ret = self.pyjstage.search(issn='2186-6619', count=1)
        self.assertEqual(type(ret).__name__, 'SearchResult')
        self.assertEqual(ret.status, Status.OK.value)
        self.assertEqual(ret.servicecd, Service.SEARCH.value)
        self.assertEqual(ret.items_per_page, 3)
        self.assertEqual(len(ret.entries), 3)
        url = mock_get.call_args.args[0]
        self.assertIn('service=3', url)
        self.assertIn('count=1', url)

    @mock.patch('requests.get')
    def test_list_with_typed_query(self, mock_get):
        mock_get.return_value = _fixture_response('list.xml')
        ret = self.pyjstage.list_with(ListQuery(issn='2186-6619'))
        self.assertEqual(type(ret).__name__, 'ListResult')
        self.assertIn('service=2', mock_get.call_args.args[0])

    @mock.patch('requests.get')
    def test_search_with_typed_query(self, mock_get):
        mock_get.return_value = _fixture_response('search.xml')
        query = SearchQuery(issn='2186-6619', count=2, sortfig=SearchOrder.SCORE)
        ret = self.pyjstage.search_with(query)
        self.assertEqual(type(ret).__name__, 'SearchResult')
        url = mock_get.call_args.args[0]
        self.assertIn('issn=2186-6619', url)
        self.assertIn('count=2', url)
        self.assertIn('sortfig=1', url)

    @mock.patch('requests.get')
    def test_http_error_propagates(self, mock_get):
        response = mock.Mock()
        response.raise_for_status.side_effect = requests.HTTPError('500')
        mock_get.return_value = response
        with self.assertRaises(requests.HTTPError):
            self.pyjstage.list_with(ListQuery(issn='2186-6619'))

    def test_build_query(self):
        query = self.pyjstage.build_query(
            service=Service.LIST.value,
            pubyearfrom=2017,
            pubyearto=2018,
            material='material',
            issn='issn',
            cdjournal='cdjournal',
            volorder='volorder'
        )
        self.assertEqual(
            query,
            'http://api.jstage.jst.go.jp/searchapi/do?service=2&pubyearfrom=2017&pubyearto=2018&material=material'
            '&issn=issn&cdjournal=cdjournal&volorder=volorder'
        )

        query = self.pyjstage.build_query(
            service=Service.SEARCH.value,
            pubyearfrom=2015,
            pubyearto=2019,
            material='material',
            article='article',
            author='author',
            affile='affile',
            keyword='keyword',
            abst='abst',
            text='text',
            issn='issn',
            cdjournal='cdjournal',
            sortfig='sortfig',
            vol='vol',
            no='no',
            start='start',
            count='count'
        )
        self.assertEqual(
            query,
            'http://api.jstage.jst.go.jp/searchapi/do?service=3&pubyearfrom=2015&pubyearto=2019&material=material'
            '&article=article&author=author&affile=affile&keyword=keyword&abst=abst&text=text&issn=issn'
            '&cdjournal=cdjournal&sortfig=sortfig&vol=vol&no=no&start=start&count=count'
        )

    def test_build_query_encodes_list_as_space_joined(self):
        query = self.pyjstage.build_query(
            service=Service.SEARCH.value,
            text=['統合失調症', '精神分裂病'],
        )
        self.assertEqual(
            query,
            'http://api.jstage.jst.go.jp/searchapi/do?service=3'
            '&text=%E7%B5%B1%E5%90%88%E5%A4%B1%E8%AA%BF%E7%97%87'
            '%20%E7%B2%BE%E7%A5%9E%E5%88%86%E8%A3%82%E7%97%85'
        )

    def test_build_query_drops_none_values(self):
        query = self.pyjstage.build_query(service=Service.LIST.value, issn=None, count=5)
        self.assertEqual(
            query,
            'http://api.jstage.jst.go.jp/searchapi/do?service=2&count=5'
        )

    @skipUnless(RUN_LIVE_API, 'set JSTAGE_LIVE=1 to run live J-STAGE API checks')
    def test_live_list_and_search(self):
        list_ret = self.pyjstage.list(issn='2186-6619')
        self.assertEqual(
            list_ret.link,
            'https://api.jstage.jst.go.jp/searchapi/do?service=2&issn=2186-6619'
        )
        search_ret = self.pyjstage.search(issn='2186-6619', count=1)
        self.assertEqual(
            search_ret.link,
            'https://api.jstage.jst.go.jp/searchapi/do?service=3&issn=2186-6619&count=1'
        )
        self.assertEqual(len(search_ret.entries), 1)
