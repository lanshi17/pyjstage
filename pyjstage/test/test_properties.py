from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

from hypothesis import given, settings, strategies as st

from pyjstage.pyjstage import Pyjstage
from pyjstage.result import _localname, _safe_int, _safe_text


DOMAIN = 'http://example.test/do?'
EXAMPLES = 50


def _query(url: str) -> dict:
    return parse_qs(urlsplit(url).query, keep_blank_values=True)


@settings(max_examples=EXAMPLES)
@given(st.text(max_size=30))
def test_scalar_query_value_round_trips(value):
    url = Pyjstage(domain=DOMAIN).build_query(k=value)
    assert _query(url)['k'] == [value]


@settings(max_examples=EXAMPLES)
@given(st.lists(st.text(max_size=10), max_size=5))
def test_list_query_values_join_with_single_space(values):
    url = Pyjstage(domain=DOMAIN).build_query(k=values)
    assert _query(url)['k'] == [' '.join(values)]


@settings(max_examples=EXAMPLES)
@given(st.integers())
def test_none_values_are_dropped(value):
    url = Pyjstage(domain=DOMAIN).build_query(service=2, k=None, n=value)
    query = _query(url)
    assert 'k' not in query
    assert query['n'] == [str(value)]


@settings(max_examples=EXAMPLES)
@given(st.text(max_size=30))
def test_safe_text_strips_newlines(text):
    element = SimpleNamespace(text=text)
    assert _safe_text(element) == text.replace('\n', '').strip()


@settings(max_examples=EXAMPLES)
@given(st.one_of(st.none(), st.text(max_size=30)), st.integers())
def test_safe_int_never_raises(text, default):
    element = SimpleNamespace(text=text)
    result = _safe_int(element, default)
    assert isinstance(result, int)
    stripped = text.replace('\n', '').strip() if text else ''
    try:
        expected = int(stripped)
    except ValueError:
        expected = default
    assert result == expected


@settings(max_examples=EXAMPLES)
@given(st.text(alphabet=st.characters(blacklist_characters='{}'), max_size=20))
def test_localname_strips_namespace(name):
    assert _localname('{urn:test}' + name) == name
