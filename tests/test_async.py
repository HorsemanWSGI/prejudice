import types
import warnings
from functools import partial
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


class AsyncCall:

    async def __call__(self, item):
        raise ConstraintError('Refused.')

    async def method(self, item):
        raise ConstraintError('Refused.')


async def generate(item):
    yield


@types.coroutine
def legacy(item):
    yield


@pytest.mark.parametrize('constraint', [
    refuse, generate, legacy, AsyncCall(), AsyncCall().method,
    partial(refuse, None), partial(AsyncCall(), None),
])
@pytest.mark.parametrize('receive', [
    lambda constraint: constrained(constraint),
    lambda constraint: with_predicates([constraint]),
    lambda constraint: AnyOf(constraint),
    lambda constraint: AllOf(constraint),
])
def test_async_constraints_are_refused_when_received(receive, constraint):
    with pytest.raises(TypeError, match='Asynchronous constraints'):
        receive(constraint)


@pytest.mark.parametrize('constraint', [
    lambda item: refuse(item), lambda item: legacy(item),
])
def test_hidden_async_constraints_are_refused_when_called(constraint):
    guard = constrained(constraint)(lambda item: 'called')
    with pytest.raises(TypeError, match='Asynchronous constraints'):
        guard(None)


class SyncCall:

    def __call__(self, item):
        pass

    def method(self, item):
        return True


@pytest.mark.parametrize('constraint', [
    SyncCall(), SyncCall().method, partial(SyncCall()), bool, print,
    lambda item: (i for i in ()), AnyOf(bool), AllOf(bool),
])
def test_synchronous_constraints_are_accepted(constraint):
    assert constrained(constraint)(lambda item: 'called')(None) == 'called'
