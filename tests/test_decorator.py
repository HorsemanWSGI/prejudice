import pytest
from prejudice.errors import ConstraintError, ConstraintsErrors
from prejudice.decorator import with_predicates


class Document:

    def __init__(self, id):
        self.id = id


def assert_not_empty(item):
    if item is None:
        raise ConstraintError('No null object allowed.')


def validate_document(doc):
    errors = []
    if not doc:
        errors.append(ConstraintError('Document is empty.'))
    if not getattr(doc, 'id', None):
        errors.append(ConstraintError('Document does not have an id.'))
    if errors:
        raise ConstraintsErrors(*errors)


def test_simple_decorator():

    @with_predicates([validate_document])
    def handle_doc(doc):
        return True


    with pytest.raises(ConstraintsErrors) as err:
        handle_doc(None)

    assert err.value.json() == (
        '[{"message": "Document is empty."}, '
        '{"message": "Document does not have an id."}]'
    )

    assert handle_doc(Document('abc')) is True


    @with_predicates([assert_not_empty, validate_document])
    def handle_doc(doc):
        return True

    with pytest.raises(ConstraintError) as err:
        handle_doc(None)

    assert err.value.message == "No null object allowed."


def test_function_not_called_on_error():
    calls = []

    @with_predicates([assert_not_empty])
    def handle_doc(doc):
        calls.append(doc)

    with pytest.raises(ConstraintError):
        handle_doc(None)
    assert calls == []


def test_first_error_stops():
    calls = []

    @with_predicates([assert_not_empty, calls.append])
    def handle_doc(doc):
        return True

    with pytest.raises(ConstraintError):
        handle_doc(None)
    assert calls == []


@pytest.mark.parametrize('predicate, expected', [
    (assert_not_empty, ConstraintError('No null object allowed.')),
    (validate_document, ConstraintsErrors(
        ConstraintError('Document is empty.'),
        ConstraintError('Document does not have an id.'))),
])
def test_handler(predicate, expected):
    calls = []

    @with_predicates([predicate], handler=lambda exc: ('handled', exc))
    def handle_doc(doc):
        calls.append(doc)
        return 'called'

    assert handle_doc(None) == ('handled', expected)
    assert calls == []

    document = Document('abc')
    assert handle_doc(document) == 'called'
    assert calls == [document]


def test_handler_ignores_unexpected_errors():

    def broken(doc):
        raise RuntimeError('This is a bug, not a constraint.')

    @with_predicates([broken], handler=lambda exc: 'handled')
    def handle_doc(doc):
        return True

    with pytest.raises(RuntimeError):
        handle_doc(None)


def test_keyword_arguments():

    def same(first, *, second):
        if first != second:
            raise ConstraintError('Values differ.')

    @with_predicates([same])
    def pair(first, *, second):
        return first, second

    assert pair(1, second=1) == (1, 1)
    with pytest.raises(ConstraintError):
        pair(1, second=2)


def test_metadata_is_preserved():

    @with_predicates([])
    def handle_doc(doc):
        """Handles a document."""

    assert handle_doc.__name__ == 'handle_doc'
    assert handle_doc.__doc__ == 'Handles a document.'


def test_predicates_from_a_generator():

    @with_predicates(p for p in [assert_not_empty])
    def handle_doc(doc):
        return True

    for _ in range(2):
        with pytest.raises(ConstraintError):
            handle_doc(None)
