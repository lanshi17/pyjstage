from . import errors
from typing import Optional, Tuple, Type
from enum import Enum


class Status(Enum):
    """Enum for Status

    Status.OK: No Error
    Status.NO_RESULTS: No results found
    Status.TOO_MANY_RESULTS: Too many results found (warning; data is still returned)
    Status.TOO_MANY_REQUESTS: Too many requests were occurred
    Status.INVALID_QUERY: Query is invalid
    Status.EMPTY_REQUIRED_FIELD: Any of required fields were not filled
    Status.INVALID_YEAR_VALUE: Year value is invalid
    Status.INVALID_COUNTS: Count value is invalid
    Status.INVALID_ISSN: ISSN format is invalid.
    Status.SYSTEM_FATAL: Fatal error has been occurred.
    Status.INVALID_URL: URL is invalid
    Status.LIST_NO_QUERY: Any of required queries were not sent.
    Status.SEARCH_NO_QUERY: Any of required queries were not sent.
    Status.LIST_UNSPECIFIED: Cannot specify result.
    Status.SEARCH_UNSORTABLE: Cannot sort result.
    """
    OK = '0'
    NO_RESULTS = 'ERR_001'
    TOO_MANY_RESULTS = 'WARN_002'
    TOO_MANY_REQUESTS = 'ERR_003'
    INVALID_QUERY = 'ERR_004'
    EMPTY_REQUIRED_FIELD = 'ERR_005'
    INVALID_YEAR_VALUE = 'ERR_006'
    INVALID_COUNTS = 'ERR_007'
    INVALID_ISSN = 'ERR_008'
    SYSTEM_FATAL = 'SYS_ERR_009'
    INVALID_URL = 'ERR_010'
    LIST_NO_QUERY = 'ERR_011'
    SEARCH_NO_QUERY = 'ERR_012'
    LIST_UNSPECIFIED = 'ERR_013'
    SEARCH_UNSORTABLE = 'ERR_014'

    @staticmethod
    def divide(status: str, message: Optional[str]) -> None:
        """Raise the JstageError matching a J-STAGE status code.

        OK and WARN_002 return normally: the API response still carries data.

        Args:
            status: status code J-STAGE API returned
            message: message J-STAGE API returned
        Raises:
            JstageError: typed subclass for a documented failure code,
                UnknownStatusError for an undocumented one
        """
        if status in _PASS_THROUGH_STATUSES:
            return
        failure = _FAILURE_BY_STATUS.get(status)
        if failure is None:
            raise errors.UnknownStatusError(message)
        exception_class, message_template = failure
        raise exception_class(message_template.format(message=message))


# (exception class, message template); {message} mirrors the old f-strings.
_FAILURE_BY_STATUS: dict[str, Tuple[Type[errors.JstageError], str]] = {
    Status.NO_RESULTS.value: (errors.NoResultsError, '{message}'),
    Status.TOO_MANY_REQUESTS.value: (errors.TooManyRequestsError, '{message}'),
    Status.INVALID_QUERY.value: (errors.InvalidQueryError, '{message} invalid.'),
    Status.EMPTY_REQUIRED_FIELD.value: (errors.EmptyRequiredFieldError, '{message} required.'),
    Status.INVALID_YEAR_VALUE.value: (errors.InvalidYearValueError, '{message} invalid.'),
    Status.INVALID_COUNTS.value: (errors.InvalidCountsError, '{message} invalid'),
    Status.INVALID_ISSN.value: (errors.InvalidIssnError, '{message} invalid'),
    Status.SYSTEM_FATAL.value: (errors.SystemFatalError, '{message}'),
    Status.INVALID_URL.value: (errors.InvalidUrlError, '{message}'),
    Status.LIST_NO_QUERY.value: (errors.ListNoQueryError, '{message} required'),
    Status.SEARCH_NO_QUERY.value: (errors.SearchNoQueryError, '{message}: any parameter is required'),
    Status.LIST_UNSPECIFIED.value: (errors.ListUnspecifiedError, '{message}'),
    Status.SEARCH_UNSORTABLE.value: (errors.SearchUnsortableError, '{message}'),
}

_PASS_THROUGH_STATUSES = frozenset({
    Status.OK.value,
    Status.TOO_MANY_RESULTS.value,
})
