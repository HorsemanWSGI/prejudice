import copyreg
import json
from http import HTTPStatus
from typing import List, Iterable, Union


HTTPCode = Union[HTTPStatus, int]


class PredicateError(Exception):
    """Common base of the errors raised by predicates.
    """

    __slots__ = ()

    def _state(self):
        return dict(self.__dict__)

    def __reduce__(self):
        # The default implementation calls `__init__` with the positional
        # arguments only: errors created with keywords couldn't be copied.
        return copyreg.__newobj__, (type(self), *self.args), self._state()


class ConstraintError(PredicateError):

    __slots__ = ('_message',)

    def _state(self):
        return {**super()._state(), '_message': self._message}

    def __init__(self, message: str):
        if not isinstance(message, str):
            raise TypeError(
                f"'message' must be a str, got {type(message).__name__}.")
        self._message = message

    @property
    def message(self) -> str:
        return self._message

    def __str__(self):
        return self.message

    def __eq__(self, error):
        if isinstance(error, self.__class__):
            return error.message == self.message
        return False

    def to_dict(self):
        return {
            "message": self.message
        }


class HTTPConstraintError(ConstraintError):

    __slots__ = ('_status',)

    def _state(self):
        return {**super()._state(), '_status': self._status}

    def __init__(self, message: str, status: HTTPCode = 400):
        super().__init__(message)
        self._status = int(HTTPStatus(status))

    @property
    def status(self) -> int:
        return self._status

    def to_dict(self):
        return {
            **super().to_dict(),
            "status": self.status
        }

    def __eq__(self, error):
        if isinstance(error, self.__class__):
            return (
                error.message == self.message and
                self.status == error.status
            )
        return False


class ConstraintsErrors(PredicateError):

    __slots__ = ('errors',)

    def _state(self):
        return {**super()._state(), 'errors': self.errors}

    def __init__(self, *errors: ConstraintError):
        self.errors: List[ConstraintError] = list(errors)

    def __iter__(self):
        return iter(self.errors)

    def __len__(self):
        return len(self.errors)

    def __eq__(self, other):
        if isinstance(other, self.__class__):
            return self.errors == other.errors
        elif isinstance(other, Iterable):
            return self.errors == other
        return False

    def json(self) -> str:
        return json.dumps([e.to_dict() for e in self.errors])
