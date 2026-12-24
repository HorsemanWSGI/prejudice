from typing import Any, List, Tuple
from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.types import Constraint, Constraints, Predicate
from prejudice.utils import (
    check_constraints, check_result, resolve_constraints,
)


def check_any(constraints: Constraints, args: Any, kwargs: Any) -> None:
    errors: List[ConstraintError] = []
    try:
        for constraint in constraints:
            try:
                result: Any = constraint(  # type: ignore[func-returns-value]
                    *args, **kwargs)
                if result is not None:
                    check_result(constraint, result)
            except ConstraintError as exc:
                errors.append(exc)
            except ConstraintsErrors as exc:
                errors.extend(exc.errors)
            else:
                # The constraint was successful, stop.
                return
        if errors:
            raise ConstraintsErrors(*errors)
    finally:
        # The tracebacks of the errors reference this frame.
        del errors


class AnyOf:
    """Accepts if at least one of the constraints does.
    """

    def __init__(self, *constraints: Constraint) -> None:
        if not constraints:
            raise TypeError('AnyOf requires at least one constraint.')
        check_constraints(constraints)
        self.constraints = constraints

    def __call__(self, /, *args: Any, **kwargs: Any) -> None:
        check_any(self.constraints, args, kwargs)

    def __repr__(self) -> str:
        return f'AnyOf({", ".join(map(repr, self.constraints))})'


class AllOf:
    """Accepts if all the constraints do. Otherwise, all the errors are raised.
    """

    def __init__(self, *constraints: Constraint) -> None:
        check_constraints(constraints)
        self.constraints = constraints

    def __call__(self, /, *args: Any, **kwargs: Any) -> None:
        errors = resolve_constraints(self.constraints, *args, **kwargs)
        if errors is not None:
            try:
                raise errors
            finally:
                del errors

    def __repr__(self) -> str:
        return f'AllOf({", ".join(map(repr, self.constraints))})'


class Or(Tuple[Predicate, ...]):
    """Former name of `AnyOf`, with the constraints in an iterable.
    """

    def __call__(self, *args: Any, **namespace: Any) -> None:
        check_any(self, args, namespace)
