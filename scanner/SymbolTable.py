class SymbolTable:
    def __init__(self, size):
        self.size = size
        self.table = {}
        self.next_available_index = 0

    def hash(self):
        if self.next_available_index >= self.size:
            self.next_available_index = 0
        current_index = self.next_available_index
        self.next_available_index += 1
        return current_index

    def find_by_pos(self, pos):
        bucket, index = pos
        if bucket not in self.table or index >= len(self.table[bucket]):
            raise IndexError("Invalid position")
        return self.table[bucket][index]

    def find_position_of_term(self, term):
        for bucket in self.table:
            for index, stored_term in enumerate(self.table[bucket]):
                if stored_term == term:
                    return (bucket, index)
        return None

    def contains_term(self, term):
        return self.find_position_of_term(term) is not None

    def add(self, term):
        if self.contains_term(term):
            return False

        bucket = self.hash()
        if bucket not in self.table:
            self.table[bucket] = []

        self.table[bucket].append(term)
        return True

    def get_size(self):
        return self.size

    def __str__(self):
        return f"SymbolTable {{ elements={self.table}, size={self.size} }}"

# st = SymbolTable(10)
#
# st.add("+")
# st.add("if")
# st.add("5")
# st.add("(")
# st.add("loop")
# st.add("7")
# st.add("5")
#
#
# print(st)
#
# pos = st.find_position_of_term("if")
# print("Position of 'if':", pos)
#
# if pos:
#     print("Term at position:", st.find_by_pos(pos))
