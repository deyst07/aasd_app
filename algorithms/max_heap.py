class MaxHeap:
    def __init__(self, items=()):
        self.heap = list(items)
        self._heapify()

    def __len__(self):
        return len(self.heap)

    def _heapify(self):
        for index in range(len(self.heap) // 2 - 1, -1, -1):
            self._sift_down(index)

    def _sift_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            if self.heap[parent] >= self.heap[index]:
                break
            self.heap[parent], self.heap[index] = self.heap[index], self.heap[parent]
            index = parent

    def _sift_down(self, index):
        size = len(self.heap)
        while True:
            largest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < size and self.heap[left] > self.heap[largest]:
                largest = left
            if right < size and self.heap[right] > self.heap[largest]:
                largest = right

            if largest == index:
                break

            self.heap[index], self.heap[largest] = self.heap[largest], self.heap[index]
            index = largest

    def insert(self, item):
        self.heap.append(item)
        self._sift_up(len(self.heap) - 1)

    def extract_max(self):
        if not self.heap:
            raise IndexError("Извлечение из пустой кучи")

        maximum = self.heap[0]
        last_item = self.heap.pop()
        if self.heap:
            self.heap[0] = last_item
            self._sift_down(0)
        return maximum


def get_top_apps(rows, limit=10):
    items = []
    for row in rows:
        installs = row.maximum_installs
        if installs is None:
            continue
        items.append((
            int(installs),
            row.app_id or "",
            row.app_name or "Без названия",
            row.developer_id or "Не указан",
        ))

    heap = MaxHeap(items)
    result = []
    for _ in range(min(limit, len(heap))):
        installs, app_id, app_name, developer = heap.extract_max()
        result.append({
            "app_id": app_id,
            "app_name": app_name,
            "developer_id": developer,
            "maximum_installs": installs,
        })
    return result
