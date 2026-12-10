from .result import Result
from .parser import Parser
from .order import ListOrder, SearchOrder
from .query import ListQuery, SearchQuery
from urllib.parse import quote
from typing import List, Optional, Union
import requests


class Pyjstage:
    """Pyjstage Class

    Attributes:
        domain: J-STAGE API domain
        timeout: per-request timeout in seconds
        parser: Parser object
    """
    def __init__(
        self,
        domain: str = 'http://api.jstage.jst.go.jp/searchapi/do?',
        timeout: float = 30.0,
    ):
        """Initialize Pyjstage class

        Args:
            domain: (Optional) J-STAGE API domain
            timeout: (Optional) per-request timeout in seconds
        """
        self.domain: str = domain
        self.timeout: float = timeout
        self.parser: Parser = Parser()

    # clean-code exception: rule 3 (4-arg ceiling) — the kwargs mirror the
    # J-STAGE REST query parameters and stay for 0.1.x source compatibility.
    # The typed path is list_with(ListQuery) / search_with(SearchQuery).
    # Revisit at 1.0: turn these shims into deprecated aliases or remove them.
    def list(
            self,
            pubyearfrom: Optional[int] = None,
            pubyearto: Optional[int] = None,
            material: Optional[Union[str, List[str]]] = None,
            issn: Optional[str] = None,
            cdjournal: Optional[str] = None,
            volorder: Optional[ListOrder] = None
    ) -> Result:
        """Access LIST API

        Access LIST API and parse result as ListResult Object.
        Union[xxx, List[xxx]] arguments can multiple value as list object.
        If you set that argument as list, Search as 'AND'

        Args:
            pubyearfrom: (Optional) Year you want to search when papers were published from.
            pubyearto: (Optional) Year you want to search when papers were published to.
            material: (Optional) Keyword journal should contain.
            issn: (Optional) ISSN you want to search.
            cdjournal: (Optional) Journal code you want to search.
            volorder: (Optional) How order are responses sorted.
        Returns:
            ListResult object which contains meta data and contents
        Raises:
            JstageError: error returned by the J-STAGE API
            requests.RequestException: transport or HTTP status failure
        """
        query = ListQuery(
            pubyearfrom=pubyearfrom,
            pubyearto=pubyearto,
            material=material,
            issn=issn,
            cdjournal=cdjournal,
            volorder=volorder,
        )
        return self.list_with(query)

    def list_with(self, query: ListQuery) -> Result:
        """Access LIST API with a typed ListQuery."""
        return self._request(query.to_kwargs())

    def search(
            self,
            pubyearfrom: Optional[int] = None,
            pubyearto: Optional[int] = None,
            material: Optional[Union[str, List[str]]] = None,
            article: Optional[Union[str, List[str]]] = None,
            author: Optional[Union[str, List[str]]] = None,
            affile: Optional[Union[str, List[str]]] = None,
            keyword: Optional[Union[str, List[str]]] = None,
            abst: Optional[Union[str, List[str]]] = None,
            text: Optional[Union[str, List[str]]] = None,
            issn: Optional[str] = None,
            cdjournal: Optional[str] = None,
            sortfig: Optional[SearchOrder] = None,
            vol: Optional[int] = None,
            no: Optional[int] = None,
            start: Optional[int] = None,
            count: Optional[int] = None
    ) -> Result:
        """Access SEARCH API

        Access SEARCH API and parse result as SearchResult Object.
        Union[xxx, List[xxx]] arguments can multiple value as list object.
        If you set that argument as list, Search as 'AND'

        Args:
            pubyearfrom: (Optional) Year you want to search when papers were published from.
            pubyearto: (Optional) Year you want to search when papers were published to.
            material: (Optional) Keyword journal should contain.
            article: Keyword document's title should contain.
            author: Keyword document's author name should contain.
            affile: Keyword document's author's affile name should contain.
            keyword: Keyword document's keyword should contain.
            abst: Keyword document's abstract should contain.
            text: Keyword document's body should contain
            issn: (Optional) ISSN you want to search.
            cdjournal: (Optional) Journal code you want to search.
            sortfig: How order are responses sorted.
            vol: What volume is document contained in journal
            no: What number is document contained in journal
            start: How many offsets you want to set, default 0.
            count: How many results you want to fetch, max & default is 1000.
        Returns:
            SearchResult object which contains meta data and contents
        Raises:
            JstageError: error returned by the J-STAGE API
            requests.RequestException: transport or HTTP status failure
        """
        query = SearchQuery(
            pubyearfrom=pubyearfrom,
            pubyearto=pubyearto,
            material=material,
            article=article,
            author=author,
            affile=affile,
            keyword=keyword,
            abst=abst,
            text=text,
            issn=issn,
            cdjournal=cdjournal,
            sortfig=sortfig,
            vol=vol,
            no=no,
            start=start,
            count=count,
        )
        return self.search_with(query)

    def search_with(self, query: SearchQuery) -> Result:
        """Access SEARCH API with a typed SearchQuery."""
        return self._request(query.to_kwargs())

    def _request(self, query_args: dict) -> Result:
        url = self.build_query(**query_args)
        response = requests.get(url, timeout=self.timeout)
        response.raise_for_status()
        return self.parser.parse(response.text.encode('utf-8'))

    def build_query(self, **kwargs):
        """Build url with queries

        Args:
            kwargs: key-value pairs for querying. If multiple values, use list.
        Returns:
            URL-string which can access J-STAGE API
        """
        pairs = [
            f'{quote(k, encoding="utf8")}={quote(self._encode_value(v), encoding="utf8")}'
            for k, v in kwargs.items() if v is not None
        ]
        return self.domain + '&'.join(pairs)

    @staticmethod
    def _encode_value(raw_value) -> str:
        return ' '.join(raw_value) if isinstance(raw_value, list) else str(raw_value)


if __name__ == '__main__':
    pj = Pyjstage()
    ret = pj.search(text=['統合失調症', '精神分裂病'], count=10)
    print(ret)
