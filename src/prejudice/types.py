import typing as t
from prejudice import errors


Error = t.Union[
    errors.ConstraintError,
    errors.ConstraintsErrors
]


class Constraint(t.Protocol):
    """Anything that can be called to accept or refuse its arguments.

    It returns nothing to accept them. To refuse them, it raises a
    `ConstraintError` or a `ConstraintsErrors`.
    """

    def __call__(self, *args: t.Any, **kwargs: t.Any) -> None:
        ...  # pragma: no cover


Constraints = t.Iterable[Constraint]

# Former names.
Predicate = t.Callable[..., t.Any]
Predicates = t.Iterable[Predicate]
PredicateErrorHandler = t.Callable[[Error], t.Any]
