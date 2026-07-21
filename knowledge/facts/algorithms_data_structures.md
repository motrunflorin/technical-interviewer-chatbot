# Algorithms and Data Structures

## Core structures

- Arrays offer fast indexed access but inserting in the middle is usually costly.
- Linked lists make local insertions easy but have slow random access.
- Stacks follow LIFO and are useful for parsing, undo operations, and DFS.
- Queues follow FIFO and are useful for scheduling, buffering, and BFS.
- Hash maps provide average O(1) lookup when hashing is well distributed.
- Trees model hierarchies; balanced search trees keep operations near O(log n).
- Graphs model networks, dependencies, routes, and relationships.

## Complexity

- Big O describes how time or memory grows with input size.
- O(1) is constant, O(log n) is logarithmic, O(n) is linear.
- O(n log n) is common for efficient comparison sorting.
- O(n²) often appears in nested comparisons over the same collection.
- Space complexity matters when an algorithm creates copies, recursion frames, or caches.
- Always discuss average case, worst case, and relevant constraints.

## Searching and sorting

- Linear search works on any sequence and costs O(n).
- Binary search requires sorted data and costs O(log n).
- Merge sort is stable, predictable, and O(n log n), but needs extra memory.
- Quick sort is often fast in practice, but poor pivots can lead to O(n²).
- Heap sort is O(n log n) and in-place, but usually less cache-friendly.

## Interview signals

- A junior candidate should identify common structures and simple complexity.
- A mid-level candidate should compare trade-offs and choose a suitable structure.
- A senior candidate should discuss memory layout, constraints, and scalability.

## Common mistakes

- Claiming every hash-map operation is guaranteed O(1).
- Using binary search on unsorted input.
- Ignoring memory usage or duplicate data.
- Optimizing before identifying the real bottleneck.
