import pytest
from prejudice.errors import (
    ConstraintError, HTTPConstraintError, ConstraintsErrors,
)


def test_httperror_malformed():
    with pytest.raises(TypeError) as exc:
        HTTPConstraintError()

    assert "missing 1 required positional argument: 'message'" in str(
        exc.value)

    with pytest.raises(TypeError) as exc:
        HTTPConstraintError(status=303)

    assert "missing 1 required positional argument: 'message'" in str(
        exc.value)

    with pytest.raises(ValueError) as exc:
        HTTPConstraintError(message='test', status='abc')

    assert str(exc.value) == "'abc' is not a valid HTTPStatus"

    with pytest.raises(TypeError):
        HTTPConstraintError(message=3)


def test_httperror():
    error = HTTPConstraintError(message='test')
    assert error.status == 400

    error = HTTPConstraintError(message='test', status=404)
    assert error == HTTPConstraintError(message='test', status=404)

    with pytest.raises(AttributeError) as exc:
        error.message = 'I am immutable'

    with pytest.raises(AttributeError) as exc:
        error.status = 200

    error = HTTPConstraintError('test', 400)
    assert error == HTTPConstraintError(message='test', status=400)


def test_httperrors():
    error1 = ConstraintError('test 1')
    error2 = HTTPConstraintError('test 2', 400)

    errors = ConstraintsErrors(error1, error2)
    assert len(errors) == 2
    assert errors == ConstraintsErrors(error1, error2)
    assert errors == [error1, error2]
    assert not errors == (error1, error2)

    assert errors.json() == (
        '''[{"message": "test 1"}, {"message": "test 2", "status": 400}]'''
    )


def test_httperror_inequality():
    error = HTTPConstraintError('test', 404)
    assert error != HTTPConstraintError('test', 400)
    assert error != HTTPConstraintError('other', 404)
    assert (error == 'test') is False

    # An HTTP error is never equal to a plain error, in either order.
    assert error != ConstraintError('test')
    assert ConstraintError('test') != error


def test_httperror_to_dict():
    error = HTTPConstraintError('test', 404)
    assert error.to_dict() == {'message': 'test', 'status': 404}


def test_httperror_str():
    assert str(HTTPConstraintError('test', 404)) == 'test'
    assert str(HTTPConstraintError(message='test', status=404)) == 'test'


def test_httperror_unknown_status():
    with pytest.raises(ValueError):
        HTTPConstraintError('test', 999)
