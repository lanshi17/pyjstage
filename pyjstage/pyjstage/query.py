from dataclasses import dataclass
from typing import List, Optional, Union

from .order import ListOrder, SearchOrder
from .service import Service


@dataclass
class ListQuery:
    """Typed parameters for the LIST API; every field is optional."""
    pubyearfrom: Optional[int] = None
    pubyearto: Optional[int] = None
    material: Optional[Union[str, List[str]]] = None
    issn: Optional[str] = None
    cdjournal: Optional[str] = None
    volorder: Optional[ListOrder] = None

    def to_kwargs(self) -> dict:
        return {
            'service': Service.LIST.value,
            'pubyearfrom': self.pubyearfrom,
            'pubyearto': self.pubyearto,
            'material': self.material,
            'issn': self.issn,
            'cdjournal': self.cdjournal,
            'volorder': self.volorder.value if self.volorder else None,
        }


@dataclass
class SearchQuery:
    """Typed parameters for the SEARCH API; every field is optional."""
    pubyearfrom: Optional[int] = None
    pubyearto: Optional[int] = None
    material: Optional[Union[str, List[str]]] = None
    article: Optional[Union[str, List[str]]] = None
    author: Optional[Union[str, List[str]]] = None
    affile: Optional[Union[str, List[str]]] = None
    keyword: Optional[Union[str, List[str]]] = None
    abst: Optional[Union[str, List[str]]] = None
    text: Optional[Union[str, List[str]]] = None
    issn: Optional[str] = None
    cdjournal: Optional[str] = None
    sortfig: Optional[SearchOrder] = None
    vol: Optional[int] = None
    no: Optional[int] = None
    start: Optional[int] = None
    count: Optional[int] = None

    def to_kwargs(self) -> dict:
        return {
            'service': Service.SEARCH.value,
            'pubyearfrom': self.pubyearfrom,
            'pubyearto': self.pubyearto,
            'material': self.material,
            'article': self.article,
            'author': self.author,
            'affile': self.affile,
            'keyword': self.keyword,
            'abst': self.abst,
            'text': self.text,
            'issn': self.issn,
            'cdjournal': self.cdjournal,
            'sortfig': self.sortfig.value if self.sortfig else None,
            'vol': self.vol,
            'no': self.no,
            'start': self.start,
            'count': self.count,
        }
