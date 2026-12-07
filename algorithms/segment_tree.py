class SegmentTree:

    def __init__(self, values):
        self.n = len(values)
        self.tree = [0] * (4 * self.n + 1)
        if self.n:
            self._build(values, 1, 0, self.n - 1)

    def _build(self, values, node, left, right):
        if left == right:
            self.tree[node] = values[left]
            
            return
        middle = (left + right) // 2
        self._build(values, node * 2, left, middle)
        self._build(values, node * 2 + 1, middle + 1, right)
        self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]

    def query(self, query_left, query_right):
        if not self.n:
            raise ValueError("Дерево пустое")
        if query_left < 0 or query_right >= self.n or query_left > query_right:
            raise IndexError("Некорректный диапазон")
        
        return self._query(1, 0, self.n - 1, query_left, query_right)

    def _query(self, node, left, right, ql, qr):
        if qr < left or right < ql:
            return 0
        if ql <= left and right <= qr:
            return self.tree[node]
        middle = (left + right) // 2
        
        return (
            self._query(node * 2, left, middle, ql, qr)
            + self._query(node * 2 + 1, middle + 1, right, ql, qr)
        )
