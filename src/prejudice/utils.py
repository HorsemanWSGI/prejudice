from functools import partial
from types import CodeType, CoroutineType, GeneratorType
from typing import Any, Optional
from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.types import Constraint, Constraints


# Flags of the code objects, as in `inspect`, which is slow to import.
CO_COROUTINE = 0x80
CO_ITERABLE_COROUTINE = 0x100
CO_ASYNC_GENERATOR = 0x200
CO_ASYNC = CO_COROUTINE | CO_ITERABLE_COROUTINE | CO_ASYNC_GENERATOR


def async_error(constraint: Any) -> TypeError:
    return TypeError(
        f'Asynchronous constraints are not supported: {constraint!r}.')


def check_constraints(constraints: Constraints) -> None:
    """Refuses the constraints known to be asynchronous before any call:
    the `async def` functions and the objects with an async `__call__`.
    """
    for constraint in constraints:
        target: Any = constraint
        while isinstance(target, partial):
            target = target.func
        for call in (target, getattr(type(target), '__call__', None)):
            call = getattr(call, '__func__', call)
            code = getattr(call, '__code__', None)
            if isinstance(code, CodeType) and code.co_flags & CO_ASYNC:
                raise async_error(constraint)


def check_result(constraint: Constraint, result: Any) -> None:
    """Refuses the asynchronous constraints: as nothing awaits them, they
    would always be successful. Only called for results other than `None`.
    """
    if isinstance(result, CoroutineType):
        result.close()
    elif isinstance(result, GeneratorType):
        if not result.gi_code.co_flags & CO_ITERABLE_COROUTINE:
            return
    elif not hasattr(type(result), '__await__'):
        return
    raise async_error(constraint)


def resolve_constraints(
        validators: Constraints, *args, **kwargs
) -> Optional[ConstraintsErrors]:
    errors = None
    try:
        for validator in validators:
            try:
                result: Any = validator(  # type: ignore[func-returns-value]
                    *args, **kwargs)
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
