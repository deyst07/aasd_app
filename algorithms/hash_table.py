class MyHashMap:

    MAX_LOAD_FACTOR = 0.75

    def __init__(self, capacity=8):
        self.capacity = max(8, capacity)
        self.size = 0
        self.buckets = [[] for _ in range(self.capacity)]

    def _index(self, key):
        value = 0
        for char in str(key):
            value = (value * 31 + ord(char)) % self.capacity
        
        return value

    def _insert_without_resize(self, key, value):
        bucket = self.buckets[self._index(key)]
        for index, (old_key, _) in enumerate(bucket):
            if old_key == key:
                bucket[index] = (key, value)
                return
        bucket.append((key, value))
        self.size += 1

    def _resize(self):
        old_buckets = self.buckets
        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]
        old_items = [item for bucket in old_buckets for item in bucket]
        self.size = 0
        for key, value in old_items:
            self._insert_without_resize(key, value)

    def put(self, key, value):
        if self.get(key) is not None:
            self._insert_without_resize(key, value)
            return
        if (self.size + 1) / self.capacity > self.MAX_LOAD_FACTOR:
            self._resize()
        self._insert_without_resize(key, value)

    def get(self, key):
        for old_key, value in self.buckets[self._index(key)]:
            if old_key == key:
                return value
        
        return None

    def contains(self, key):
        return self.get(key) is not None

    def remove(self, key):
        bucket = self.buckets[self._index(key)]
        for index, (old_key, _) in enumerate(bucket):
            if old_key == key:
                bucket.pop(index)
                self.size -= 1
                return True
        
        return False

    def stats(self):
        
        return {
            "size": self.size,
            "capacity": self.capacity,
            "load_factor": round(self.size / self.capacity, 4),
        }
