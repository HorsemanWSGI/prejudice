from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.types import Predicates


def resolve_constraints(validators: Predicates, *args, **kwargs):
    errors = []
    for validator in validators:
        try:
            validator(*args, **kwargs)
        except ConstraintError as exc:
            errors.append(exc)
        except ConstraintsErrors as exc:
            errors.extend(exc.errors)
    if errors:
        return ConstraintsErrors(*errors)
