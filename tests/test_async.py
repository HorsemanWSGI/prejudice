import warnings
import pytest
from prejudice import (
    AllOf, AnyOf, ConstraintError, Or, constrained, resolve_constraints,
    with_predicates,
)


async def refuse(item):
    raise ConstraintError('Refused.')


class Awaitable:

    def __await__(self):
        yield


def guarded(predicate):
    return with_predicates([predicate], handler=str)(lambda item: 'called')


@pytest.mark.parametrize('predicate', [refuse, lambda item: Awaitable()])
@pytest.mark.parametrize('call', [
    lambda predicate: guarded(predicate)(None),
    lambda predicate: constrained(predicate)(lambda item: 'called')(None),
    lambda predicate: Or((predicate,))(None),
    lambda predicate: AnyOf(predicate)(None),
    lambda predicate: AllOf(predicate)(None),
    lambda predicate: resolve_constraints([predicate], None),
])
def test_async_predicates_are_refused(call, predicate):
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        with pytest.raises(TypeError, match='Asynchronous constraints'):
            call(predicate)
