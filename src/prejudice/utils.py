from inspect import isawaitable, iscoroutine
from typing import Any, Optional
from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.types import Predicate, Predicates


def call_predicate(predicate: Predicate, /, *args, **kwargs) -> Any:
    """Calls a predicate and refuses the asynchronous ones: as nothing
    awaits them, they would always be successful.
    """
    result = predicate(*args, **kwargs)
    if isawaitable(result):
        if iscoroutine(result):
            result.close()
        raise TypeError(
            f'Asynchronous predicates are not supported: {predicate!r}.')
    return result


def resolve_constraints(
        validators: Predicates, *args, **kwargs
) -> Optional[ConstraintsErrors]:
    errors = []
    for validator in validators:
        try:
            call_predicate(validator, *args, **kwargs)
        except ConstraintError as exc:
            errors.append(exc)
        except ConstraintsErrors as exc:
            errors.extend(exc.errors)
    if errors:
        return ConstraintsErrors(*errors)
    return None
