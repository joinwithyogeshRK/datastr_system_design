from heapq import heappop, heappush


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


if __name__ == "__main__":
    cache = LRUCache(2)
    cache.put(1, 100)
    cache.put(2, 200)
    print(cache.get(1))  # 100
    cache.put(3, 300)
    print(cache.get(2))  # -1 because key 2 was least recently used

    events = [(9, 10), (10, 11), (11, 12)]
    print(can_attend_all(events))  # True
    print(min_rooms_required(events))  # 1

    overlapping_events = [(9, 11), (10, 12), (11, 13)]
    print(can_attend_all(overlapping_events))  # False
    print(min_rooms_required(overlapping_events))  # 2
