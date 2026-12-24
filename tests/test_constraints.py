import pytest
from prejudice import (
    AllOf, AnyOf, ConstraintError, ConstraintsErrors, Or, constrained,
    with_predicates,
)


def positive(number: int) -> None:
    if number <= 0:
        raise ConstraintError('Not positive.')


def even(number: int) -> None:
    if number % 2:
        raise ConstraintError('Not even.')


def small(number: int) -> None:
    if number >= 10:
        raise ConstraintError('Not small.')


def broken(number: int) -> None:
    raise RuntimeError('This is a bug, not a constraint.')


def messages(constraint, *args, **kwargs):
    try:
        constraint(*args, **kwargs)
    except ConstraintsErrors as errors:
        return [error.message for error in errors]
    return None


def test_any_of():
    constraint = AnyOf(positive, even)
    assert messages(constraint, 1) is None
    assert messages(constraint, -2) is None
    assert messages(constraint, -1) == ['Not positive.', 'Not even.']


def test_any_of_stops_at_first_success():
    assert messages(AnyOf(positive, broken), 1) is None


def test_any_of_requires_constraints():
    with pytest.raises(TypeError):
        AnyOf()


def test_all_of():
    constraint = AllOf(positive, even)
    assert messages(constraint, 2) is None
    assert messages(constraint, 1) == ['Not even.']
    assert messages(constraint, -1) == ['Not positive.', 'Not even.']
    assert messages(AllOf(), 1) is None


def test_nesting():
    # (positive and even) or small
    constraint = AnyOf(AllOf(positive, even), small)
    assert messages(constraint, 12) is None
    assert messages(constraint, -1) is None
    assert messages(constraint, 11) == ['Not even.', 'Not small.']

    # The former name can be mixed with the new ones.
    assert messages(AllOf(Or((positive, even)), small), 11) == ['Not small.']


@pytest.mark.parametrize('combination', [AnyOf, AllOf])
def test_combination(combination):
    with pytest.raises(RuntimeError):
        combination(broken)(1)

    def check(*, self, constraints):
        if self != constraints:
            raise ConstraintError('Values differ.')

    constraint = combination(check)
    assert messages(constraint, self=1, constraints=1) is None
    assert messages(constraint, self=1, constraints=2) == ['Values differ.']


def test_repr():
    assert repr(AnyOf(1, AllOf(2, 3))) == 'AnyOf(1, AllOf(2, 3))'
    assert repr(AnyOf(1)) == "AnyOf(1)"


def test_constrained():

    @constrained(positive, even)
    def half(number):
        """Divides by two."""
        return number // 2

    assert half.__name__ == 'half'
    assert half.__doc__ == 'Divides by two.'
    assert half(4) == half(number=4) == 2
    with pytest.raises(ConstraintError, match='Not positive.'):
        half(-1)
    with pytest.raises(ConstraintError, match='Not even.'):
        half(3)


def test_constrained_handler():

    @constrained(positive, AnyOf(even, small), handler=lambda exc: exc)
    def same(number):
        return number

    assert same(3) == 3
    assert same(-1) == ConstraintError('Not positive.')
    assert same(11) == [
        ConstraintError('Not even.'), ConstraintError('Not small.')]


def test_former_name():

    @with_predicates([positive], str)
    def same(number):
        return number

    assert same(1) == 1
    assert same(-1) == 'Not positive.'
