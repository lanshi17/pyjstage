class JstageError(Exception):
    """Base class for errors caused by the J-STAGE API."""
    pass


class NoResultsError(JstageError):
    """ERR_001"""
    pass


class TooManyRequestsError(JstageError):
    """ERR_003"""
    pass


class InvalidQueryError(JstageError):
    """ERR_004"""
    pass


class EmptyRequiredFieldError(JstageError):
    """ERR_005"""
    pass


class InvalidYearValueError(JstageError):
    """ERR_006"""
    pass


class InvalidCountsError(JstageError):
    """ERR_007"""
    pass


class InvalidIssnError(JstageError):
    """ERR_008"""
    pass


class SystemFatalError(JstageError):
    """SYS_ERR_009"""
    pass


class InvalidUrlError(JstageError):
    """ERR_010"""
    pass


class ListNoQueryError(JstageError):
    """ERR_011"""
    pass


class SearchNoQueryError(JstageError):
    """ERR_012"""
    pass


class ListUnspecifiedError(JstageError):
    """ERR_013"""
    pass


class SearchUnsortableError(JstageError):
    """ERR_014"""
    pass


class UnknownStatusError(JstageError):
    """Status code absent from the J-STAGE API specification."""
    pass


class UnknownServiceCodeError(JstageError):
    """Service code other than LIST (2) or SEARCH (3)."""
    pass
