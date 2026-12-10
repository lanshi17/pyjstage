from typing import Dict, Optional, List
import re
from datetime import datetime
from .entry import ListEntry, SearchEntry
from lxml import etree

_NAMESPACE_RE = re.compile(r'\{.+\}')


def _localname(tag: str) -> str:
    return _NAMESPACE_RE.sub('', tag)


def _safe_text(el, default=''):
    """Extract text from an element, handling None and empty tags."""
    if el is None:
        return default
    text = el.text
    return text.replace('\n', '').strip() if text else default


def _safe_int(el, default=0):
    """Extract integer from an element, handling None/empty/non-numeric."""
    text = _safe_text(el)
    if not text:
        return default
    try:
        return int(text)
    except (ValueError, TypeError):
        return default


def _lang_dict(parent) -> Dict[str, str]:
    """Build {local tag name: text} dict from child elements, handling empty tags."""
    if parent is None:
        return {}
    return {
        _localname(child.tag): _safe_text(child)
        for child in parent
    }


class Result:
    """Base class for Result

    Attributes:
        encoding: Document encoding, it may always be utf-8.
        xml_version: XML version.
        xmlns: What namespaces does this document refer.
        xml_lang: What language is this document written in.
        status: Status code.
        message: Status message.
        title: returned title
        link: returned link
        id: document id, it is always same as link value.
        servicecd: API service code, 2 is list and 3 is search.
        updated: When was this document updated.
        total_results: How many results did API return.
        start_index: What index do results starts.
        items_per_page: How many items does a page contain.
        entries: Entries API returned.
    """
    def __init__(self):
        self.encoding: Optional[str] = None
        self.xml_version: Optional[str] = None
        self.xmlns: Dict[str, str] = {}
        self.xml_lang: Optional[str] = None
        self.status: Optional[str] = None
        self.message: Optional[str] = None
        self.title: Optional[str] = None
        self.link: Optional[str] = None
        self.id: Optional[str] = None
        self.servicecd: Optional[int] = None
        self.updated: Optional[datetime] = None
        self.total_results: Optional[int] = None
        self.start_index: Optional[int] = None
        self.items_per_page: Optional[int] = None
        self.entries: List[etree] = []

    def _copy_metadata(self, source: 'Result') -> None:
        self.encoding = source.encoding
        self.xml_version = source.xml_version
        self.xmlns = source.xmlns
        self.xml_lang = source.xml_lang
        self.status = source.status
        self.message = source.message
        self.title = source.title
        self.link = source.link
        self.id = source.id
        self.servicecd = source.servicecd
        self.updated = source.updated
        self.total_results = source.total_results
        self.start_index = source.start_index
        self.items_per_page = source.items_per_page

    def _fill_common_fields(self, entry, element) -> None:
        entry.issn = _safe_text(element.find('./prism:issn', self.xmlns))
        entry.eissn = _safe_text(element.find('./prism:eIssn', self.xmlns))
        entry.cdjournal = _safe_text(element.find('./cdjournal', self.xmlns))
        entry.material_title = _lang_dict(element.find('./material_title', self.xmlns))
        entry.volume = _safe_int(element.find('./prism:volume', self.xmlns))
        entry.number = _safe_int(element.find('./prism:number', self.xmlns))
        entry.systemcode = _safe_int(element.find('./systemcode', self.xmlns))
        entry.systemname = _safe_text(element.find('./systemname', self.xmlns))
        entry.title = _safe_text(element.find('./title', self.xmlns))
        link_el = element.find('./link', self.xmlns)
        entry.link = link_el.attrib.get('href', '').replace('\n', '').strip() if link_el is not None else ''
        entry.id = _safe_text(element.find('./id', self.xmlns))
        updated_text = _safe_text(element.find('./updated', self.xmlns))
        entry.updated = datetime.fromisoformat(updated_text) if updated_text else None

    def __str__(self):
        return str(self.__dict__.items())


class SearchResult(Result):
    """Result of the SEARCH service; entries are SearchEntry objects."""

    def __init__(self, result: Result):
        super().__init__()
        self._copy_metadata(result)
        self.entries = [self._build_entry(element) for element in result.entries]

    def _build_entry(self, element) -> SearchEntry:
        entry = SearchEntry()
        entry.article_title = _lang_dict(element.find('./article_title', self.xmlns))
        entry.article_link = _lang_dict(element.find('./article_link', self.xmlns))
        entry.author = self._extract_authors(element.find('./author', self.xmlns))
        self._fill_common_fields(entry, element)
        entry.starting_page = _safe_text(element.find('./prism:startingPage', self.xmlns))
        entry.ending_page = _safe_text(element.find('./prism:endingPage', self.xmlns))
        entry.pubyear = _safe_text(element.find('./pubyear', self.xmlns))
        entry.doi = _safe_text(element.find('./prism:doi', self.xmlns))
        return entry

    @staticmethod
    def _extract_authors(author_element) -> Dict[str, List[str]]:
        # One language block carries one <name> per author; the API manual's
        # own example shows multiple names, so keep all of them.
        if author_element is None:
            return {}
        return {
            _localname(lang_block.tag): [_safe_text(name_el) for name_el in lang_block]
            for lang_block in author_element
        }


class ListResult(Result):
    """Result of the LIST service; entries are ListEntry objects."""

    def __init__(self, result: Result):
        super().__init__()
        self._copy_metadata(result)
        self.entries = [self._build_entry(element) for element in result.entries]

    def _build_entry(self, element) -> ListEntry:
        entry = ListEntry()
        entry.vols_title = _lang_dict(element.find('./vols_title', self.xmlns))
        entry.vols_link = _lang_dict(element.find('./vols_link', self.xmlns))
        self._fill_common_fields(entry, element)
        entry.publisher_name = _lang_dict(element.find('./publisher/name', self.xmlns))
        entry.publisher_url = _lang_dict(element.find('./publisher/url', self.xmlns))
        entry.starting_page = _safe_int(element.find('./prism:startingPage', self.xmlns))
        entry.pubyear = _safe_text(element.find('./pubyear', self.xmlns))
        return entry
