import json
from http import HTTPStatus
from typing import List, Iterable, TypeVar


HTTPCode = TypeVar('HTTPCode', HTTPStatus, int)


class ConstraintError(Exception):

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


class ConstraintsErrors(Exception):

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
