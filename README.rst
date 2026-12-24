prejudice
*********

This package helps defining and creating small and reusable components
that can serve as guard or validation methods.


Example
=======

Below is an example of a validation on a content item.


.. code-block:: python

  from dataclasses import dataclass
  from prejudice.errors import ConstraintError, ConstraintsErrors
  from prejudice.validators import Or


  @dataclass
  class Document:
      id: str
      body: str = ''
      content_type: str = 'text/plain'


  def non_empty_document(item):
      """Implementation of a validator/predicate
      """
      if not item.body:
          raise ConstraintError('Body is empty.')


  class ContentType:

      def __init__(self, content_type):
          self.ct = content_type

      def __call__(self, item):
          if item.content_type != self.ct:
              raise ConstraintError(
                  f'Expected {self.ct}, got {item.content_type}.')


  validator = Or((
      ContentType('text/plain'),
      Or((ContentType('text/html'), non_empty_document))
  ))
  document = Document(id='test', content_type='application/json')

  try:
      validator(document)
  except ConstraintsErrors as errors:
      for error in errors:
          print(error.message)


A predicate refuses by raising a `ConstraintError` or a `ConstraintsErrors`.
Its return value is ignored: returning `False` is **not** a refusal.
Predicates must be synchronous: a coroutine function raises a `TypeError`.


Guarding a function
===================

`with_predicates` runs the predicates, in order, before each call. The first
error stops the call and is raised, or given to the optional `handler`, whose
result is then returned.

.. code-block:: python

  from prejudice import PredicateError, with_predicates


  @with_predicates([non_empty_document])
  def publish(item):
      return f'{item.id} is published.'


  try:
      publish(document)
  except PredicateError as error:  # base class of all the errors
      print(error)


  @with_predicates([non_empty_document], handler=str)
  def archive(item):
      return f'{item.id} is archived.'


  assert archive(document) == 'Body is empty.'


Collecting all the errors
=========================

`resolve_constraints` runs all the predicates and returns a
`ConstraintsErrors`, or `None` if there is no error.

.. code-block:: python

  from prejudice import resolve_constraints

  errors = resolve_constraints(
      [ContentType('text/plain'), non_empty_document], document)
  assert len(errors) == 2
