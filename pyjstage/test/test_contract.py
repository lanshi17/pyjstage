import os
from datetime import datetime
from types import SimpleNamespace
from unittest import TestCase, mock

from lxml import etree

from pyjstage import errors
from pyjstage.entry import ListEntry, SearchEntry
from pyjstage.order import ListOrder, SearchOrder
from pyjstage.parser import Parser
from pyjstage.pyjstage import Pyjstage
from pyjstage.query import ListQuery, SearchQuery
from pyjstage.result import (
    Result,
    _lang_dict,
    _localname,
    _safe_int,
    _safe_text,
)
from pyjstage.status import Status


RESOURCES_DIR = os.path.join(os.path.dirname(__file__), 'resources')

SEARCH_METADATA = {
    'encoding': 'UTF-8',
    'xml_version': '1.0',
    'xml_lang': 'ja',
    'status': '0',
    'message': None,
    'title': 'Articles',
    'link': 'http://api.jstage.jst.go.jp/searchapi/do?service=3'
            '&abst=%E7%B5%B1%E5%90%88%E5%A4%B1%E8%AA%BF%E7%97%87&count=3',
    'id': 'http://api.jstage.jst.go.jp/searchapi/do?service=3'
          '&abst=%E7%B5%B1%E5%90%88%E5%A4%B1%E8%AA%BF%E7%97%87&count=3',
    'servicecd': 3,
    'updated': datetime.fromisoformat('2020-01-14T15:20+09:00'),
    'total_results': 677,
    'start_index': 1,
    'items_per_page': 3,
}

LIST_METADATA = {
    'encoding': 'UTF-8',
    'xml_version': '1.0',
    'xml_lang': 'ja',
    'status': '0',
    'message': None,
    'title': 'Volumes and Issues',
    'link': 'http://xxx.xxx.xx/do?service=2&system=1&pubyearfrom=&pubyearto='
            '&material=%E6%83%85%E5%A0%B1%E7%AE%A1%E7%90%86&issn=&cdjournal=&volorder='
            '&article=&author=&affil=&keyword=&abst=&text=&sortflg=&vol=&no=&start=&count=100',
    'id': 'http://xxx.xxx.xx/do?service=2&system=1&pubyearfrom=&pubyearto='
          '&material=%E6%83%85%E5%A0%B1%E7%AE%A1%E7%90%86&issn=&cdjournal=&volorder='
          '&article=&author=&affil=&keyword=&abst=&text=&sortflg=&vol=&no=&start=&count=100',
    'servicecd': 2,
    'updated': datetime.fromisoformat('2010-04-24T15:09+09:00'),
    'total_results': 1,
    'start_index': 1,
    'items_per_page': 1,
}

XML_NAMESPACES = {
    None: 'http://www.w3.org/2005/Atom',
    'prism': 'http://prismstandard.org/namespaces/basic/2.0/',
    'opensearch': 'http://a9.com/-/spec/opensearch/1.1/',
    'xml': 'http://www.w3.org/XML/1998/namespace',
}


def _parse(filename: str) -> Result:
    with open(os.path.join(RESOURCES_DIR, filename), 'rb') as fixture:
        return Parser().parse(fixture.read())


def _fake_response(filename: str):
    with open(os.path.join(RESOURCES_DIR, filename), encoding='utf-8') as fixture:
        return SimpleNamespace(text=fixture.read(), raise_for_status=lambda: None)


class TestParsedContract(TestCase):
    def test_search_metadata(self):
        ret = _parse('search.xml')
        for attribute, expected in SEARCH_METADATA.items():
            with self.subTest(attribute=attribute):
                self.assertEqual(getattr(ret, attribute), expected)
        self.assertEqual(ret.xmlns, XML_NAMESPACES)

    def test_list_metadata(self):
        ret = _parse('list.xml')
        for attribute, expected in LIST_METADATA.items():
            with self.subTest(attribute=attribute):
                self.assertEqual(getattr(ret, attribute), expected)
        self.assertEqual(ret.xmlns, XML_NAMESPACES)

    def test_search_entry_fields(self):
        entry = _parse('search.xml').entries[0]
        self.assertEqual(entry.issn, '2186-6619')
        self.assertEqual(entry.eissn, '2186-6465')
        self.assertEqual(entry.cdjournal, 'jsbpjjpp')
        self.assertEqual(entry.material_title, {
            'en': 'Japanese Journal of Biological Psychiatry',
            'ja': '日本生物学的精神医学会誌',
        })
        self.assertEqual(entry.volume, 23)
        self.assertEqual(entry.number, 1)
        self.assertEqual(entry.starting_page, '53')
        self.assertEqual(entry.ending_page, '59')
        self.assertEqual(entry.pubyear, '2012')
        self.assertEqual(entry.doi, '10.11249/jsbpjjpp.23.1_53')
        self.assertEqual(entry.systemcode, 1)
        self.assertEqual(entry.systemname, 'J-STAGE')
        self.assertEqual(entry.title, '進化論の見地からみる統合失調症')
        self.assertEqual(
            entry.link,
            'https://www.jstage.jst.go.jp/article/jsbpjjpp/23/1/23_53/_article/-char/ja/',
        )
        self.assertEqual(entry.id, entry.link)
        self.assertEqual(entry.updated, datetime.fromisoformat('2017-02-16T09:00+09:00'))
        self.assertEqual(entry.article_title, {
            'en': 'Schizophrenia from viewpoint of the evolutionary psychiatry',
            'ja': '進化論の見地からみる統合失調症',
        })
        self.assertEqual(entry.article_link, {
            'en': 'https://www.jstage.jst.go.jp/article/jsbpjjpp/23/1/23_53/_article',
            'ja': 'https://www.jstage.jst.go.jp/article/jsbpjjpp/23/1/23_53/_article/-char/ja/',
        })
        self.assertEqual(entry.author, {
            'en': ['Satoshi Kato', 'Kenji Takaesu'],
            'ja': ['加藤 敏', '高江洲 健次'],
        })

    def test_list_entry_fields(self):
        entry = _parse('list.xml').entries[0]
        self.assertEqual(entry.issn, '0021-7298')
        self.assertEqual(entry.eissn, '1347-1597')
        self.assertEqual(entry.cdjournal, 'johokanri')
        self.assertEqual(entry.material_title, {
            'en': 'Journal of Information Processing and Management',
            'ja': '情報管理',
        })
        self.assertEqual(entry.volume, 39)
        self.assertEqual(entry.number, 1)
        self.assertEqual(entry.starting_page, 1)
        self.assertEqual(entry.pubyear, '1996')
        self.assertEqual(entry.systemcode, 1)
        self.assertEqual(entry.systemname, 'J-STAGE')
        self.assertEqual(entry.title, 'Vol. 39 (1996) , No. 1')
        self.assertEqual(
            entry.link,
            'http://www.jstage.jst.go.jp/browse/johokanri/39/1/_contents/-char/ja/',
        )
        self.assertEqual(entry.id, entry.link)
        self.assertEqual(entry.updated, datetime.fromisoformat('2001-04-01T00:00+09:00'))
        self.assertEqual(entry.vols_title, {
            'en': 'Vol. 39 (1996) , No. 1',
            'ja': 'Vol. 39 (1996) , No. 1',
        })
        self.assertEqual(entry.vols_link, {
            'en': 'http://www.jstage.jst.go.jp/browse/johokanri/39/1/_contents',
            'ja': 'http://www.jstage.jst.go.jp/browse/johokanri/39/1/_contents/-char/ja/',
        })
        self.assertEqual(entry.publisher_name, {})
        self.assertEqual(entry.publisher_url, {
            'en': 'http://xxx.xxxx.xx.xx',
            'ja': 'http://xxx.xxxx.xx.xx',
        })


class TestQueryContract(TestCase):
    def test_list_query_kwargs(self):
        self.assertEqual(
            ListQuery(
                pubyearfrom=2017,
                pubyearto=2018,
                material='material',
                issn='issn',
                cdjournal='cdjournal',
                volorder=ListOrder.DESCENDING,
            ).to_kwargs(),
            {
                'service': 2,
                'pubyearfrom': 2017,
                'pubyearto': 2018,
                'material': 'material',
                'issn': 'issn',
                'cdjournal': 'cdjournal',
                'volorder': 2,
            },
        )
        self.assertIsNone(ListQuery().to_kwargs()['volorder'])

    def test_search_query_kwargs(self):
        self.assertEqual(
            SearchQuery(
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
                sortfig=SearchOrder.NUMBER,
                vol=1,
                no=2,
                start=3,
                count=4,
            ).to_kwargs(),
            {
                'service': 3,
                'pubyearfrom': 2015,
                'pubyearto': 2019,
                'material': 'material',
                'article': 'article',
                'author': 'author',
                'affile': 'affile',
                'keyword': 'keyword',
                'abst': 'abst',
                'text': 'text',
                'issn': 'issn',
                'cdjournal': 'cdjournal',
                'sortfig': 2,
                'vol': 1,
                'no': 2,
                'start': 3,
                'count': 4,
            },
        )
        self.assertIsNone(SearchQuery().to_kwargs()['sortfig'])


class TestUrlContract(TestCase):
    def test_list_sends_every_parameter(self):
        with mock.patch('requests.get') as mock_get:
            mock_get.return_value = _fake_response('list.xml')
            Pyjstage().list(
                pubyearfrom=2017,
                pubyearto=2018,
                material='material',
                issn='issn',
                cdjournal='cdjournal',
                volorder=ListOrder.DESCENDING,
            )
        self.assertEqual(
            mock_get.call_args.args[0],
            'http://api.jstage.jst.go.jp/searchapi/do?service=2'
            '&pubyearfrom=2017&pubyearto=2018&material=material'
            '&issn=issn&cdjournal=cdjournal&volorder=2',
        )

    def test_search_sends_every_parameter(self):
        with mock.patch('requests.get') as mock_get:
            mock_get.return_value = _fake_response('search.xml')
            Pyjstage().search(
                pubyearfrom=2015,
                pubyearto=2019,
                material='material',
                article='article',
                author='author',
                affile='affile',
                keyword='keyword',
                abst='abst',
                text=['one', 'two'],
                issn='issn',
                cdjournal='cdjournal',
                sortfig=SearchOrder.SCORE,
                vol=1,
                no=2,
                start=3,
                count=4,
            )
        self.assertEqual(
            mock_get.call_args.args[0],
            'http://api.jstage.jst.go.jp/searchapi/do?service=3'
            '&pubyearfrom=2015&pubyearto=2019&material=material&article=article'
            '&author=author&affile=affile&keyword=keyword&abst=abst'
            '&text=one%20two&issn=issn&cdjournal=cdjournal&sortfig=1'
            '&vol=1&no=2&start=3&count=4',
        )


class TestStatusContract(TestCase):
    def test_exception_messages(self):
        cases = [
            (Status.NO_RESULTS, errors.NoResultsError, 'boom'),
            (Status.TOO_MANY_REQUESTS, errors.TooManyRequestsError, 'boom'),
            (Status.INVALID_QUERY, errors.InvalidQueryError, 'boom invalid.'),
            (Status.EMPTY_REQUIRED_FIELD, errors.EmptyRequiredFieldError, 'boom required.'),
            (Status.INVALID_YEAR_VALUE, errors.InvalidYearValueError, 'boom invalid.'),
            (Status.INVALID_COUNTS, errors.InvalidCountsError, 'boom invalid'),
            (Status.INVALID_ISSN, errors.InvalidIssnError, 'boom invalid'),
            (Status.SYSTEM_FATAL, errors.SystemFatalError, 'boom'),
            (Status.INVALID_URL, errors.InvalidUrlError, 'boom'),
            (Status.LIST_NO_QUERY, errors.ListNoQueryError, 'boom required'),
            (Status.SEARCH_NO_QUERY, errors.SearchNoQueryError, 'boom: any parameter is required'),
            (Status.LIST_UNSPECIFIED, errors.ListUnspecifiedError, 'boom'),
            (Status.SEARCH_UNSORTABLE, errors.SearchUnsortableError, 'boom'),
        ]
        for status, exception_type, expected in cases:
            with self.subTest(status=status.value):
                with self.assertRaises(exception_type) as context:
                    Status.divide(status.value, 'boom')
                self.assertEqual(str(context.exception), expected)

    def test_pass_through_statuses(self):
        self.assertIsNone(Status.divide(Status.OK.value, None))
        self.assertIsNone(Status.divide(Status.TOO_MANY_RESULTS.value, ''))

    def test_unknown_status_message(self):
        with self.assertRaises(errors.UnknownStatusError) as context:
            Status.divide('ERR_999', 'boom')
        self.assertEqual(str(context.exception), 'boom')


class TestDefaultsAndHelpers(TestCase):
    def test_result_defaults(self):
        result = Result()
        for attribute in (
            'encoding', 'xml_version', 'xml_lang', 'status', 'message',
            'title', 'link', 'id', 'servicecd', 'updated', 'total_results',
            'start_index', 'items_per_page',
        ):
            with self.subTest(attribute=attribute):
                self.assertIsNone(getattr(result, attribute))
        self.assertEqual(result.xmlns, {})
        self.assertEqual(result.entries, [])

    def test_entry_defaults(self):
        search_entry = SearchEntry()
        for attribute in (
            'issn', 'eissn', 'cdjournal', 'material_title', 'volume', 'number',
            'starting_page', 'pubyear', 'systemcode', 'systemname', 'title',
            'link', 'id', 'updated', 'author', 'ending_page', 'doi',
        ):
            with self.subTest(attribute=attribute):
                self.assertIsNone(getattr(search_entry, attribute))
        self.assertEqual(search_entry.article_title, {})
        self.assertIsNone(search_entry.article_link)

        list_entry = ListEntry()
        self.assertIsNone(list_entry.publisher_name)
        self.assertEqual(list_entry.vols_title, {})
        self.assertEqual(list_entry.vols_link, {})
        self.assertEqual(list_entry.publisher_url, {})

    def test_str_representations(self):
        self.assertIn("'status'", str(Result()))
        self.assertIn("'doi'", str(SearchEntry()))
        self.assertIn("'vols_title'", str(ListEntry()))

    def test_safe_text(self):
        self.assertEqual(_safe_text(None), '')
        self.assertEqual(_safe_text(None, 'default'), 'default')
        self.assertEqual(_safe_text(etree.fromstring('<a/>')), '')
        self.assertEqual(_safe_text(etree.fromstring('<a/>'), 'default'), 'default')
        self.assertEqual(_safe_text(etree.fromstring('<a> a\nb </a>')), 'ab')
        self.assertEqual(_safe_text(etree.fromstring('<a> </a>')), '')

    def test_safe_int(self):
        self.assertEqual(_safe_int(etree.fromstring('<a/>')), 0)
        self.assertEqual(_safe_int(etree.fromstring('<a/>'), 7), 7)
        self.assertEqual(_safe_int(etree.fromstring('<a>abc</a>')), 0)
        self.assertEqual(_safe_int(etree.fromstring('<a>abc</a>'), 7), 7)
        self.assertEqual(_safe_int(etree.fromstring('<a>42</a>')), 42)

    def test_lang_dict(self):
        self.assertEqual(_lang_dict(None), {})
        element = etree.fromstring('<a><en>text</en><ja/></a>')
        self.assertEqual(_lang_dict(element), {'en': 'text', 'ja': ''})

    def test_localname(self):
        self.assertEqual(_localname('{urn:test}tag'), 'tag')
        self.assertEqual(_localname('tag'), 'tag')

    def test_encode_value(self):
        self.assertEqual(Pyjstage._encode_value(['a', 'b']), 'a b')
        self.assertEqual(Pyjstage._encode_value(7), '7')
        self.assertEqual(Pyjstage._encode_value('text'), 'text')

    def test_constructor_defaults(self):
        self.assertEqual(Pyjstage().domain, 'http://api.jstage.jst.go.jp/searchapi/do?')
        self.assertEqual(Pyjstage().timeout, 30.0)
        self.assertEqual(Pyjstage(domain='http://example.test/do?', timeout=5).domain, 'http://example.test/do?')
        self.assertEqual(Pyjstage(domain='http://example.test/do?', timeout=5).timeout, 5)


class TestParserOptionalFields(TestCase):
    def test_missing_optional_search_fields(self):
        xml_text = b'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:prism="http://prismstandard.org/namespaces/basic/2.0/"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xml:lang="en">
  <result><status>0</status><message/></result>
  <title>t</title><link href="h"/><id>i</id>
  <updated>2020-01-01T00:00+09:00</updated>
  <servicecd>3</servicecd>
  <opensearch:totalResults>1</opensearch:totalResults>
  <opensearch:startIndex>1</opensearch:startIndex>
  <opensearch:itemsPerPage>1</opensearch:itemsPerPage>
  <entry><title>x</title></entry>
</feed>'''
        entry = Parser().parse(xml_text).entries[0]
        self.assertEqual(entry.title, 'x')
        self.assertEqual(entry.link, '')
        self.assertIsNone(entry.updated)
        self.assertEqual(entry.author, {})
        self.assertEqual(entry.article_title, {})
        self.assertEqual(entry.article_link, {})
        self.assertEqual(entry.issn, '')
        self.assertEqual(entry.volume, 0)
        self.assertEqual(entry.starting_page, '')
        self.assertEqual(entry.doi, '')

    def test_message_is_copied_to_result(self):
        xml_text = b'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:prism="http://prismstandard.org/namespaces/basic/2.0/"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xml:lang="en">
  <result><status>0</status><message>note</message></result>
  <title>t</title><link href="h"/><id>i</id>
  <updated>2020-01-01T00:00+09:00</updated>
  <servicecd>3</servicecd>
  <opensearch:totalResults>0</opensearch:totalResults>
  <opensearch:startIndex>1</opensearch:startIndex>
  <opensearch:itemsPerPage>0</opensearch:itemsPerPage>
</feed>'''
        ret = Parser().parse(xml_text)
        self.assertEqual(ret.message, 'note')

    def test_error_message_reaches_exception(self):
        xml_text = b'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:prism="http://prismstandard.org/namespaces/basic/2.0/"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xml:lang="en">
  <result><status>ERR_001</status><message>no hits</message></result>
  <title>t</title><link href="h"/><id>i</id>
  <updated>2020-01-01T00:00+09:00</updated>
  <servicecd>3</servicecd>
  <opensearch:totalResults>0</opensearch:totalResults>
  <opensearch:startIndex>1</opensearch:startIndex>
  <opensearch:itemsPerPage>0</opensearch:itemsPerPage>
</feed>'''
        with self.assertRaises(errors.NoResultsError) as context:
            Parser().parse(xml_text)
        self.assertEqual(str(context.exception), 'no hits')

    def test_entry_link_without_href_is_empty(self):
        xml_text = b'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:prism="http://prismstandard.org/namespaces/basic/2.0/"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xml:lang="en">
  <result><status>0</status><message/></result>
  <title>t</title><link href="h"/><id>i</id>
  <updated>2020-01-01T00:00+09:00</updated>
  <servicecd>3</servicecd>
  <opensearch:totalResults>1</opensearch:totalResults>
  <opensearch:startIndex>1</opensearch:startIndex>
  <opensearch:itemsPerPage>1</opensearch:itemsPerPage>
  <entry><title>x</title><link/></entry>
</feed>'''
        entry = Parser().parse(xml_text).entries[0]
        self.assertEqual(entry.link, '')

    def test_entry_link_strips_character_reference_newline(self):
        xml_text = b'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:prism="http://prismstandard.org/namespaces/basic/2.0/"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xml:lang="en">
  <result><status>0</status><message/></result>
  <title>t</title><link href="h"/><id>i</id>
  <updated>2020-01-01T00:00+09:00</updated>
  <servicecd>3</servicecd>
  <opensearch:totalResults>1</opensearch:totalResults>
  <opensearch:startIndex>1</opensearch:startIndex>
  <opensearch:itemsPerPage>1</opensearch:itemsPerPage>
  <entry><title>x</title><link href="http://x/a&#10;   b"/></entry>
</feed>'''
        entry = Parser().parse(xml_text).entries[0]
        self.assertEqual(entry.link, 'http://x/a   b')

    def test_present_optional_list_fields(self):
        xml_text = b'''<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:prism="http://prismstandard.org/namespaces/basic/2.0/"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/" xml:lang="en">
  <result><status>0</status><message/></result>
  <title>t</title><link href="h"/><id>i</id>
  <updated>2020-01-01T00:00+09:00</updated>
  <servicecd>2</servicecd>
  <opensearch:totalResults>1</opensearch:totalResults>
  <opensearch:startIndex>1</opensearch:startIndex>
  <opensearch:itemsPerPage>1</opensearch:itemsPerPage>
  <entry>
    <vols_title><en>Vol. 1</en></vols_title>
    <vols_link><en>http://example.test/vol</en></vols_link>
    <publisher><name><en>Publisher</en></name><url><en>http://example.test</en></url></publisher>
    <title>entry</title>
  </entry>
</feed>'''
        entry = Parser().parse(xml_text).entries[0]
        self.assertEqual(entry.vols_title, {'en': 'Vol. 1'})
        self.assertEqual(entry.vols_link, {'en': 'http://example.test/vol'})
        self.assertEqual(entry.publisher_name, {'en': 'Publisher'})
        self.assertEqual(entry.publisher_url, {'en': 'http://example.test'})
        self.assertEqual(entry.starting_page, 0)
        self.assertEqual(entry.pubyear, '')
