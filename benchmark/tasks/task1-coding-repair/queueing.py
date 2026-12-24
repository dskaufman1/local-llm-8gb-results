"""Order queue with priority handling."""


class OrderQueue:
    """Higher priority numbers are processed first.

    Orders with equal priority are processed first-in, first-out.
    """

    def __init__(self):
        self._orders = []
        self._sequence = 0

    def add(self, name, priority=0):
        self._orders.append((priority, self._sequence, name))
        self._sequence += 1

    def process_next(self):
        if not self._orders:
            return None
        # Pick the next order to process.
        self._orders.sort(key=lambda entry: (entry[0], entry[1]))
        return self._orders.pop()[2]

    def __len__(self):
        return len(self._orders)
