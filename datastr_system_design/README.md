# Data Structures & Systems Design Assignment

## Problem 1: LRU Cache

### Explanation

For the LRU cache, I used two data structures together: a dictionary and a doubly linked list.

The dictionary helps me find a key quickly. If I only used a linked list, I would have to search through the list every time I wanted a key, which would take `O(n)` time. With a dictionary, I can directly check whether a key exists in `O(1)` time.

The doubly linked list helps me keep track of which item was used most recently and which item was used least recently. Whenever I call `get` or `put`, that key becomes recently used, so I move its node to the end of the list. The least recently used item stays near the front of the list. If the cache is full, I remove the front node.

I used dummy left and right nodes to make insert and delete operations simpler. The left side is closest to the least recently used item, and the right side is closest to the most recently used item.

```python
class Node:
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be greater than 0")

        self.capacity = capacity
        self.cache = {}

        self.left = Node()
        self.right = Node()
        self.left.next = self.right
        self.right.prev = self.left

    def _remove(self, node):
        previous_node = node.prev
        next_node = node.next
        previous_node.next = next_node
        next_node.prev = previous_node

    def _insert_at_most_recent(self, node):
        previous_most_recent = self.right.prev
        previous_most_recent.next = node
        node.prev = previous_most_recent
        node.next = self.right
        self.right.prev = node

    def get(self, key):
        if key not in self.cache:
            return -1

        node = self.cache[key]
        self._remove(node)
        self._insert_at_most_recent(node)
        return node.value

    def put(self, key, value):
        if key in self.cache:
            self._remove(self.cache[key])

        node = Node(key, value)
        self.cache[key] = node
        self._insert_at_most_recent(node)

        if len(self.cache) > self.capacity:
            least_recent = self.left.next
            self._remove(least_recent)
            del self.cache[least_recent.key]
```

## Problem 2: Event Scheduler

### Explanation

For `can_attend_all`, I first sort the events based on start time. After sorting, I only need to compare each event with the event right before it. If the current event starts before the previous event ends, then there is an overlap and the person cannot attend all events.

If one event ends at the same time another event starts, I do not count that as an overlap. For example, `(9, 10)` and `(10, 11)` can both be attended.

For `min_rooms_required`, I used a min heap. The heap stores the ending times of meetings that are currently using rooms. The smallest ending time is always at the top of the heap, so I can quickly check which room becomes free first.

When I process a new event, I remove all meetings from the heap that have already ended. Then I add the current meeting's end time. The biggest size the heap reaches is the number of rooms needed, because that means that many meetings were happening at the same time.

```python
from heapq import heappop, heappush


def can_attend_all(events):
    sorted_events = sorted(events)

    for i in range(1, len(sorted_events)):
        previous_end = sorted_events[i - 1][1]
        current_start = sorted_events[i][0]

        if current_start < previous_end:
            return False

    return True


def min_rooms_required(events):
    if not events:
        return 0

    sorted_events = sorted(events)
    active_rooms = []
    max_rooms = 0

    for start, end in sorted_events:
        while active_rooms and active_rooms[0] <= start:
            heappop(active_rooms)

        heappush(active_rooms, end)
        max_rooms = max(max_rooms, len(active_rooms))

    return max_rooms
```

## Final Discussion

### Time and Space Complexity

For the LRU cache:

- `get(key)` takes `O(1)` time because the dictionary gives direct access to the node, and moving the node in the linked list is also constant time.
- `put(key, value)` takes `O(1)` time because insertion, deletion, and dictionary updates are all constant time.
- The space complexity is `O(capacity)` because the cache only stores up to the fixed capacity.

For the event scheduler:

- `can_attend_all(events)` takes `O(n log n)` time because the events are sorted first. The checking loop after sorting is `O(n)`.
- `can_attend_all(events)` uses `O(n)` space because `sorted(events)` creates a new sorted list.
- `min_rooms_required(events)` takes `O(n log n)` time. Sorting takes `O(n log n)`, and heap operations also take logarithmic time.
- `min_rooms_required(events)` uses `O(n)` space in the worst case if all events overlap and all of them are in the heap at once.

### Trade-offs

A hash map and a doubly linked list are used together for an LRU cache because each one covers a weakness of the other.

The hash map is good for finding values fast, but it does not keep track of usage order. The doubly linked list keeps the order, but it is slow to search by key. When they are combined, the hash map finds the node quickly, and the linked list updates the usage order quickly.

The trade-off is that this approach uses extra memory because every item is stored in both the dictionary and the linked list structure. The code is also a little more complex than using only one data structure, but it is worth it because both `get` and `put` become `O(1)`.

### Future Proofing

If I needed to assign actual room numbers, I would keep track of which rooms are available and which rooms are currently occupied.

One way to do this is:

1. Sort the events by start time.
2. Keep a heap of occupied rooms as `(end_time, room_name)`.
3. Keep a list or heap of available room names.
4. When a meeting ends, move that room back into the available rooms list.
5. When a new meeting starts, assign it an available room. If none are available, create a new room.

Example output could look like this:

```python
[
    ((9, 10), "Room A"),
    ((10, 11), "Room A"),
    ((9, 12), "Room B")
]
```

### Concurrency

To make the LRU cache thread-safe, I would add a lock around the `get` and `put` methods.

Even though `get` sounds like it only reads data, it actually changes the cache because it moves the item to the most recently used position. So both `get` and `put` need to be protected.

In Python, I could use `threading.Lock` like this:

```python
from threading import Lock


class ThreadSafeLRUCache:
    def __init__(self, capacity):
        self.lock = Lock()
        self.cache = LRUCache(capacity)

    def get(self, key):
        with self.lock:
            return self.cache.get(key)

    def put(self, key, value):
        with self.lock:
            self.cache.put(key, value)
```

This makes sure that two threads do not change the dictionary or linked list at the same time. A single lock is simple and safe. If the system needed to handle a lot of traffic, then a more advanced version could use multiple locks or split the cache into smaller sections.
