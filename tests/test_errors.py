import copy
import pickle
import pytest
from prejudice.errors import (
    ConstraintError, ConstraintsErrors, HTTPConstraintError, PredicateError,
)


def test_error():
    error = ConstraintError('test')
    assert error.message == 'test'
    assert error == ConstraintError('test')
    assert (error == 'test') is False

    with pytest.raises(AttributeError) as exc:
        error.message = 'I am immutable'

    with pytest.raises(TypeError):
        ConstraintError(3)


def test_errors():
    error1 = ConstraintError('test 1')
    error2 = ConstraintError('test 2')

    errors = ConstraintsErrors(error1, error2)
    assert len(errors) == 2
    assert errors == ConstraintsErrors(error1, error2)
    assert errors == [error1, error2]
    assert not errors == (error1, error2)

    assert errors.json() == (
        '''[{"message": "test 1"}, {"message": "test 2"}]'''
    )


def test_errors_inequality():
    error1 = ConstraintError('test 1')
    error2 = ConstraintError('test 2')
    errors = ConstraintsErrors(error1, error2)

    assert error1 != error2
    assert errors != ConstraintsErrors(error2, error1)
    assert errors != [error1]
    assert (errors == 42) is False


def test_empty_errors():
    errors = ConstraintsErrors()
    assert len(errors) == 0
    assert list(errors) == []
    assert errors.json() == '[]'


def test_error_pickling():
    error = pickle.loads(pickle.dumps(ConstraintError('test')))
    assert error == ConstraintError('test')


def test_error_str():
    assert str(ConstraintError('test')) == 'test'
    assert str(ConstraintError(message='test')) == 'test'


class FieldError(ConstraintError):

    def __init__(self, field, *, reason):
        super().__init__(f'{field}: {reason}')
        self.field = field


@pytest.mark.parametrize('error', [
    ConstraintError('test'),
    ConstraintError(message='test'),
    HTTPConstraintError('test', 404),
    HTTPConstraintError('test', status=404),
    HTTPConstraintError(message='test', status=404),
    FieldError('name', reason='missing'),
    ConstraintsErrors(ConstraintError(message='test')),
])
@pytest.mark.parametrize('duplicate', [
    copy.copy,
    copy.deepcopy,
    *(lambda error, protocol=protocol: pickle.loads(
        pickle.dumps(error, protocol))
      for protocol in range(pickle.HIGHEST_PROTOCOL + 1)),
])
def test_error_duplication(error, duplicate):
    result = duplicate(error)
    assert type(result) is type(error)
    assert result == error
    assert result.args == error.args
    assert vars(result) == vars(error)


@pytest.mark.parametrize('error', [
    ConstraintError('test'),
    HTTPConstraintError('test'),
    ConstraintsErrors(),
])
def test_common_base(error):
    with pytest.raises(PredicateError):
        raise error
