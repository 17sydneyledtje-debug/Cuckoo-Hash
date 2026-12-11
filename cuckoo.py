from random import randint
from hashlib import md5
from math import log2

class Entry():
    def __init__(self, key, value):
        self._key = key
        self._value = value

    def get_key(self):
        return self._key

    def get_value(self):
        return self._value

class CuckooHashTable():
    def __init__(self, init_size = 100):
        self._table_1 = [None] * init_size
        self._table_2 = [None] * init_size

        self._salt_1 = str(randint(0,100000))
        self._salt_2 = str(randint(0,100000))

        self._size = 0

    def compute_hash(key, salt):
        return int.from_bytes( md5(key.encode('utf-8') + \
                                   salt.encode('utf-8')).digest() )

    def get(self, key):
        index_1 = CuckooHashTable.compute_hash(key, self._salt_1) % len(self._table_1)
        

        index_2 = CuckooHashTable.compute_hash(key, self._salt_2) % len(self._table_2)

        if self._table_1[index_1].get_key() == key:
            return self._table_1[index_1].get_value()
        if self._table_2[index_2].get_key() == key:
            return self._table_2[index_2].get_value()

        raise KeyError(key + ' is not found in table')

    def insert(self, key, value):
        entry = Entry(key, value)
        self._size = self._size + 1

        for _ in range(int(log2(len(self._table_1)))):
            hash = CuckooHashTable.compute_hash(entry.get_key(), self._salt_1)

            evicted = self._table_1[hash % len(self._table_1)]
            self._table_1[hash % len(self._table_1)] = entry

            if not evicted:
                return

            entry = evicted
            hash = CuckooHashTable.compute_hash(entry.get_key(), self._salt_2)
            
            evicted = self._table_2[hash % len(self._table_2)]
            self._table_2[hash % len(self._table_2)] = entry

            if not evicted:
                return

            entry = evicted

        old_table_1 = self._table_1
        old_table_2 = self._table_2

        self._table_1 = [None] * (2 * len(self._table_1))
        self._table_2 = [None] * (2 * len(self._table_2))
        self._salt_1 = str(randint(0,100000))
        self._salt_2 = str(randint(0,100000))

        self.insert(entry.get_key(), entry.get_value())

        for table_entry in (old_table_1 + old_table_2):
            if table_entry:
                self.insert(table_entry.get_key(), table_entry.get_value())



if __name__ =='__main__':
    hash_table = CuckooHashTable()
    for key in range(300):
        hash_table.insert(str(key), 'value' + str(key))

    for key in range(300):
        if hash_table.get(str(key)) != 'value' + str(key):
            print('Uh Oh')

    print("All entries present and accounted for")

    hash_table.get('300')


    '''
    hash_table.insert('a', 20)
    hash_table.insert('b', 30 )
    print(hash_table.get('a'))
    print(hash_table.get('b'))
    '''