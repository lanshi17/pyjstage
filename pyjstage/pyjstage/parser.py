from lxml import etree
from .result import Result, ListResult, SearchResult
from .errors import UnknownServiceCodeError
from .status import Status
from datetime import datetime
import re

_XML_LANG_ATTR = '{http://www.w3.org/XML/1998/namespace}lang'


class Parser:
    """Parser Class"""
    def __init__(self):
        """Initialize Parser class"""
        self.regex = re.compile(r'\n* +')

    def parse(self, xml_text: bytes) -> Result:
        """Parse XML returned from J-STAGE API

        Parse XML document (as bytes object) into Result object.
        This function raises a JstageError subclass when the API reports a
        failure status or an unknown service code.

        Args:
            xml_text: raw xml text's bytes encoded by UTF-8
        Returns:
            Result object which contains meta data and contents.
        Raises:
            JstageError: error depending on j-stage api
        """
        result = Result()

        root = etree.fromstring(xml_text)
        result.xmlns = root.nsmap
        result.xmlns['xml'] = 'http://www.w3.org/XML/1998/namespace'
        result.xml_lang = root.get(_XML_LANG_ATTR)
        result.xml_version = etree.ElementTree(root).docinfo.xml_version
        result.encoding = etree.ElementTree(root).docinfo.encoding
        result.servicecd = int(root.find('./servicecd', result.xmlns).text)
        result.title = root.find('./title', result.xmlns).text
        result.link = self.regex.sub('', root.find('./link', result.xmlns).attrib['href'])
        result.id = self.regex.sub('', root.find('./id', result.xmlns).text)
        result.updated = datetime.fromisoformat(root.find('./updated', result.xmlns).text)
        result.total_results = int(root.find('./opensearch:totalResults', result.xmlns).text)
        result.start_index = int(root.find('./opensearch:startIndex', result.xmlns).text)
        result.items_per_page = int(root.find('./opensearch:itemsPerPage', result.xmlns).text)
        result.entries = list(root.findall('./entry', result.xmlns))
        result.status = root.find('./result/status', result.xmlns).text
        result.message = root.find('./result/message', result.xmlns).text
        Status.divide(result.status, result.message)
        if result.servicecd == 2:
            return ListResult(result)
        if result.servicecd == 3:
            return SearchResult(result)
        raise UnknownServiceCodeError(f'Undefined service code: {result.servicecd}')
