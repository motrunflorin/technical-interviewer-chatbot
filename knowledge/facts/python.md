# Python Core Concepts

## Language basics

- Python is dynamically typed.
- Lists are mutable ordered collections.
- Tuples are immutable ordered collections.
- Sets store unique values.
- Dictionaries map keys to values.
- Comprehensions create collections concisely.
- Exceptions represent recoverable failures.

## Functions and scopes

- Functions are objects and can be passed as values.
- Positional and keyword arguments improve API clarity.
- Default mutable arguments should be avoided.
- Closures capture variables from outer scopes.
- Decorators wrap callable behavior.
- Generators yield values lazily.

## Object-oriented programming

- Classes group state and behavior.
- Instance methods receive `self`.
- Class methods receive the class.
- Static methods do not receive implicit instance or class state.
- Composition is often preferable to deep inheritance.
- Dataclasses reduce boilerplate for data-focused objects.

## Resource management

- Context managers guarantee setup and cleanup.
- `with` is used for files, locks, and connections.
- Virtual environments isolate dependencies.
- Type hints improve readability and tooling but are not runtime enforcement by default.

## Concurrency

- Threads help with I/O-bound work.
- Processes help with CPU-bound work.
- `asyncio` handles many cooperative I/O tasks.
- Blocking calls inside async functions block the event loop.
- Shared mutable state requires synchronization.

## Interview signals

- A junior candidate should know collections, functions, exceptions, and classes.
- A mid-level candidate should explain decorators, generators, async, and testing.
- A senior candidate should discuss performance, concurrency, packaging, and design.
