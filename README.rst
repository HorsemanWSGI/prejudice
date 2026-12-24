prejudice
*********

This package helps defining and creating small and reusable components
that can serve as guard or validation methods: the constraints.


Example
=======

Below is an example of a validation on a content item.


.. code-block:: python

  from dataclasses import dataclass
  from prejudice import AnyOf, ConstraintError, ConstraintsErrors


  @dataclass
  class Document:
      id: str
      body: str = ''
      content_type: str = 'text/plain'


  def non_empty_document(item: Document) -> None:
      if not item.body:
          raise ConstraintError('Body is empty.')


  class ContentType:

      def __init__(self, content_type: str) -> None:
          self.ct = content_type

      def __call__(self, item: Document) -> None:
          if item.content_type != self.ct:
              raise ConstraintError(
                  f'Expected {self.ct}, got {item.content_type}.')


  constraint = AnyOf(
      ContentType('text/plain'),
      ContentType('text/html'),
      non_empty_document,
  )
  document = Document(id='test', content_type='application/json')

  try:
      constraint(document)
  except ConstraintsErrors as errors:
      for error in errors:
          print(error.message)


Writing a constraint
====================

A constraint is any callable, as described by the `Constraint` protocol. There
is nothing to inherit from. It returns nothing to accept its arguments, and
raises a `ConstraintError` or a `ConstraintsErrors` to refuse them.

Its return value is ignored: returning `False` is **not** a refusal.
Constraints must be synchronous: a coroutine function raises a `TypeError`.
With annotations, a type checker reports both mistakes.


Combining constraints
=====================

`AnyOf` accepts if at least one of its constraints does. `AllOf` accepts if
they all do, and otherwise raises all the errors. They are constraints too,
and can be nested.

.. code-block:: python

  from prejudice import AllOf

  publishable = AnyOf(
      AllOf(ContentType('text/plain'), non_empty_document),
      ContentType('text/html'),
  )
  publishable(Document(id='page', content_type='text/html'))


Constraining a function
=======================

`constrained` checks the constraints, in order, before each call. The first
error stops the call and is raised, or given to the optional `handler`, whose
result is then returned.

.. code-block:: python

  from prejudice import PredicateError, constrained


  @constrained(non_empty_document)
  def publish(item):
      return f'{item.id} is published.'


  try:
      publish(document)
  except PredicateError as error:  # base class of all the errors
      print(error)


  @constrained(non_empty_document, handler=str)
  def archive(item):
      return f'{item.id} is archived.'


  assert archive(document) == 'Body is empty.'


Collecting all the errors
=========================

`resolve_constraints` runs all the constraints and returns a
`ConstraintsErrors`, or `None` if there is no error.

.. code-block:: python

  from prejudice import resolve_constraints

  errors = resolve_constraints(
      [ContentType('text/plain'), non_empty_document], document)
  assert len(errors) == 2


Former names
============

`with_predicates` and `Or` still work. They take their constraints in an
iterable: `with_predicates([a, b])` is `constrained(a, b)`, and `Or((a, b))`
is `AnyOf(a, b)`. An empty `Or` accepts everything, an empty `AnyOf` is an
error.
