# C++ Core Concepts

## Language and memory

- Stack memory has automatic lifetime and is usually fast to allocate.
- Heap memory is dynamic and requires explicit ownership management.
- Prefer RAII so resources are released automatically.
- Smart pointers express ownership:
  - `unique_ptr` for exclusive ownership;
  - `shared_ptr` for shared ownership;
  - `weak_ptr` to avoid reference cycles.
- References cannot be null in normal use and usually express required access.
- Pointers can be null and support pointer arithmetic.

## Object model

- Constructors establish valid state.
- Destructors release owned resources.
- Copy operations duplicate state.
- Move operations transfer resources.
- The Rule of Zero is preferred when standard containers manage resources.
- Virtual destructors are required when deleting derived objects through base pointers.

## Standard library

- `vector` is the default dynamic sequence.
- `unordered_map` provides average constant-time lookup.
- `map` keeps keys ordered.
- Algorithms such as `sort`, `find_if`, and `transform` reduce manual loops.
- Iterators connect containers with algorithms.

## Concurrency

- `std::thread` runs work concurrently.
- Mutexes protect shared state.
- Deadlocks can be reduced with consistent lock ordering and scoped locks.
- Atomics are useful for simple shared values, not arbitrary compound state.

## Interview signals

- A junior candidate should understand references, pointers, vectors, and classes.
- A mid-level candidate should discuss RAII, move semantics, and ownership.
- A senior candidate should reason about lifetimes, undefined behavior, and concurrency.
