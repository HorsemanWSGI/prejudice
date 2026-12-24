import copy
import gc
import pickle
import weakref
import pytest
from prejudice import (
    AllOf, AnyOf, ConstraintError, ConstraintsErrors, HTTPConstraintError, Or,
    constrained, resolve_constraints,
)


class Item:
    pass


class CustomError(ConstraintError):

    def __init__(self, message, hint):
        super().__init__(message)
        self.hint = hint


def refuse(item):
    raise ConstraintError('Refused.')


def ignore(guard):
    def call(item):
        with pytest.raises(ConstraintsErrors):
            guard(item)
    return call


@pytest.mark.parametrize('call', [
    lambda item: resolve_constraints([refuse, refuse], item),
    ignore(AnyOf(refuse, refuse)),
    ignore(AllOf(refuse, refuse)),
    ignore(Or((refuse, refuse))),
    constrained(AllOf(refuse), handler=str)(lambda item: None),
    constrained(AnyOf(refuse), handler=str)(lambda item: None),
])
def test_refused_arguments_are_released_without_gc(call):
    enabled = gc.isenabled()
    gc.disable()
    try:
        item = Item()
        reference = weakref.ref(item)
        call(item)
        del item
        assert reference() is None
    finally:
        if enabled:
            gc.enable()


@pytest.mark.parametrize('error', [
    ConstraintError('test'),
    HTTPConstraintError('test', status=403),
    ConstraintsErrors(ConstraintError('test')),
])
def test_errors_have_no_instance_attributes(error):
    assert vars(error) == {}


@pytest.mark.parametrize('duplicate', [
    copy.copy, copy.deepcopy, lambda error: pickle.loads(pickle.dumps(error))
])
def test_custom_errors_keep_their_attributes(duplicate):
    error = duplicate(CustomError('test', hint='Try again.'))
    assert type(error) is CustomError
    assert error.message == 'test'
    assert error.hint == 'Try again.'
