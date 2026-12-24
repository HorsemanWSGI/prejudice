from functools import wraps
from typing import Any, Callable, Optional, ParamSpec, TypeVar, Union, overload
from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.types import (
    Constraint, Error, Predicates, PredicateErrorHandler,
)
from prejudice.utils import check_constraints, check_result


P = ParamSpec('P')
R = TypeVar('R')
H = TypeVar('H')


@overload
def constrained(
        *constraints: Constraint,
        handler: None = None
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    ...  # pragma: no cover


@overload
def constrained(
        *constraints: Constraint,
        handler: Callable[[Error], H]
) -> Callable[[Callable[P, R]], Callable[P, Union[R, H]]]:
    ...  # pragma: no cover


def constrained(*constraints: Any, handler: Any = None) -> Any:
    """Checks the constraints, in order, before each call.

    The first error stops the call. It is raised or, if there is a handler,
    given to it: the result of the handler is then returned.
    """
    check_constraints(constraints)

    def constrain(func):
        @wraps(func)
        def constrained_func(*args, **kwargs):
            for constraint in constraints:
                try:
                    result = constraint(*args, **kwargs)
                    if result is not None:
                        check_result(constraint, result)
                except (ConstraintError, ConstraintsErrors) as exc:
                    if handler is not None:
                        return handler(exc)
                    raise
            return func(*args, **kwargs)
        return constrained_func
    return constrain


def with_predicates(
        predicates: Predicates,
        handler: Optional[PredicateErrorHandler] = None
) -> Callable[[Callable[P, Any]], Callable[P, Any]]:
    """Former name of `constrained`, with the constraints in an iterable.
    """
    return constrained(*predicates, handler=handler)
