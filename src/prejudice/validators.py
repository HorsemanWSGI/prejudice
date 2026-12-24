from typing import Any, List, Tuple
from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.types import Constraint, Constraints, Predicate
from prejudice.utils import call_constraint, resolve_constraints


def check_any(constraints: Constraints, /, *args: Any, **kwargs: Any) -> None:
    errors: List[ConstraintError] = []
    for constraint in constraints:
        try:
            call_constraint(constraint, *args, **kwargs)
        except ConstraintError as exc:
            errors.append(exc)
        except ConstraintsErrors as exc:
            errors.extend(exc.errors)
        else:
            # The constraint was successful, stop.
            return
    if errors:
        raise ConstraintsErrors(*errors)


class AnyOf:
    """Accepts if at least one of the constraints does.
    """

    def __init__(self, *constraints: Constraint) -> None:
        if not constraints:
            raise TypeError('AnyOf requires at least one constraint.')
        self.constraints = constraints

    def __call__(self, /, *args: Any, **kwargs: Any) -> None:
        check_any(self.constraints, *args, **kwargs)

    def __repr__(self) -> str:
        return f'AnyOf({", ".join(map(repr, self.constraints))})'


class AllOf:
    """Accepts if all the constraints do. Otherwise, all the errors are raised.
    """

    def __init__(self, *constraints: Constraint) -> None:
        self.constraints = constraints

    def __call__(self, /, *args: Any, **kwargs: Any) -> None:
        errors = resolve_constraints(self.constraints, *args, **kwargs)
        if errors is not None:
            raise errors

    def __repr__(self) -> str:
        return f'AllOf({", ".join(map(repr, self.constraints))})'


class Or(Tuple[Predicate, ...]):
    """Former name of `AnyOf`, with the constraints in an iterable.
    """

    def __call__(self, *args: Any, **namespace: Any) -> None:
        check_any(self, *args, **namespace)
