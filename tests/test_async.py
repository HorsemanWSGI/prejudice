import warnings
import pytest
from prejudice import (
    ConstraintError, Or, resolve_constraints, with_predicates,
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
    lambda predicate: Or((predicate,))(None),
    lambda predicate: resolve_constraints([predicate], None),
])
def test_async_predicates_are_refused(call, predicate):
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        with pytest.raises(TypeError, match='Asynchronous predicates'):
            call(predicate)
