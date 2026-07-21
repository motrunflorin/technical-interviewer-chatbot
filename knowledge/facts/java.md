# Java Core Concepts

## Language basics

- Java code runs on the JVM.
- Primitive values store simple data directly.
- Objects are accessed through references.
- Strings are immutable.
- Garbage collection reclaims unreachable objects.
- Checked exceptions must be declared or handled.

## Object-oriented design

- Encapsulation protects internal state.
- Inheritance shares behavior but can increase coupling.
- Composition is usually more flexible than inheritance.
- Interfaces define contracts.
- Abstract classes can share state and implementation.
- Favor immutable objects when practical.

## Collections

- `ArrayList` provides fast indexed access.
- `LinkedList` rarely outperforms `ArrayList` for general use.
- `HashMap` offers average constant-time lookup.
- `TreeMap` keeps keys ordered.
- `HashSet` stores unique values.
- Choose collections based on access pattern and ordering needs.

## Concurrency

- Threads share process memory.
- Synchronization protects shared mutable state.
- Executors manage thread pools.
- `CompletableFuture` composes asynchronous tasks.
- Concurrent collections reduce manual locking.
- Deadlocks and race conditions require careful design.

## Interview signals

- A junior candidate should explain classes, interfaces, collections, and exceptions.
- A mid-level candidate should discuss immutability, generics, streams, and concurrency.
- A senior candidate should reason about JVM behavior, performance, and architecture.
