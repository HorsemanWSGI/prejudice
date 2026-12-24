from types import CoroutineType
from typing import Any, Optional
from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.types import Constraint, Constraints


def check_result(constraint: Constraint, result: Any) -> None:
    """Refuses the asynchronous constraints: as nothing awaits them, they
    would always be successful. Only called for results other than `None`.
    """
    if isinstance(result, CoroutineType):
        result.close()
    elif not hasattr(type(result), '__await__'):
        return
    raise TypeError(
        f'Asynchronous constraints are not supported: {constraint!r}.')


def resolve_constraints(
        validators: Constraints, *args, **kwargs
) -> Optional[ConstraintsErrors]:
    errors = None
    try:
        for validator in validators:
            try:
                result: Any = validator(*args, **kwargs)
                if result is not None:
                    check_result(validator, result)
            except ConstraintError as exc:
                if errors is None:
                    errors = []
                errors.append(exc)
            except ConstraintsErrors as exc:
                if errors is None:
                    errors = []
                errors.extend(exc.errors)
        if errors:
            return ConstraintsErrors(*errors)
        return None
    finally:
        # The tracebacks of the errors reference this frame.
        del errors
