CHANGES
=======

0.2 (2026-12-24)
----------------

  * Rewritten in pure Python: Cython and a C compiler are no longer needed.

  * `HTTPConstraintError.to_dict` and `ConstraintsErrors.json` now include
    the status of HTTP errors.

  * The string form of an error is now always its message.

  * `with_predicates` accepts any iterable: with a generator, only the first
    call was guarded. The predicates are now read once, at decoration time.

  * Asynchronous predicates are refused with a `TypeError`. They were never
    awaited, hence always successful. `constrained`, `with_predicates`,
    `AnyOf` and `AllOf` refuse the `async def` ones right away, without
    waiting for a call.

  * Errors created with keyword arguments can be copied and pickled.

  * Added `PredicateError`, the common base of `ConstraintError` and
    `ConstraintsErrors`.

  * Added the `Constraint` protocol, the `constrained` decorator and the
    `AnyOf` and `AllOf` combinations. `Predicate`, `with_predicates` and `Or`
    still work.

  * Refused arguments are released as soon as the errors are: they were kept
    in memory until the next garbage collection.

  * Errors use `__slots__`: they are lighter, and `vars(error)` no longer
    contains the message or the status.

  * The package is marked as typed. Python 3.11 or later is required.

  * The packaging is now declared in `pyproject.toml`; `setup.py` is gone.


0.1.1 (2023-11-09)
------------------

  * Cython update and included py3.11


0.1 (2022-03-16)
----------------

  * Initial release.
