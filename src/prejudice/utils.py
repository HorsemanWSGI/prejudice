from inspect import isawaitable, iscoroutine
from typing import Any, Optional
from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.types import Constraint, Constraints


def call_constraint(
        constraint: Constraint, /, *args: Any, **kwargs: Any
) -> None:
    """Calls a constraint and refuses the asynchronous ones: as nothing
    awaits them, they would always be successful.
    """
    result: Any = constraint(  # type: ignore[func-returns-value]
        *args, **kwargs)
    if isawaitable(result):
        if iscoroutine(result):
            result.close()
        raise TypeError(
            f'Asynchronous constraints are not supported: {constraint!r}.')


def resolve_constraints(
        validators: Constraints, *args, **kwargs
) -> Optional[ConstraintsErrors]:
    errors = []
    for validator in validators:
        try:
            call_constraint(validator, *args, **kwargs)
        except ConstraintError as exc:
            errors.append(exc)
        except ConstraintsErrors as exc:
            errors.extend(exc.errors)
    if errors:
        return ConstraintsErrors(*errors)
    return None
