class Grammar:

    def __init__(self, filename):
        self.non_terminals = set()
        self.terminals = set()
        self.productions = {}
        self.start_symbol = None
        self._read_grammar(filename)

    def _read_grammar(self, filename):
        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()
            self._read_non_terminals(lines[0])
            self._read_terminals(lines[1])
            self.start_symbol = lines[2].strip().split(":")[1].strip()
            self.productions = {}
            for prod in lines[4:]:
                left, right = prod.strip().split("->")
                left = left.strip()
                right = [r.strip() for r in right.split("|")]
                self.productions[left] = right

    def _read_non_terminals(self, line):
        non_terminals_list = line.strip().split(":")[1].split(",")
        for i in range(len(non_terminals_list)):
            non_terminals_list[i] = non_terminals_list[i].strip()
        self.non_terminals = set(non_terminals_list)

    def _read_terminals(self, line):
        terminals_list = line.strip().split(":")[1].split(",")
        for i in range(len(terminals_list)):
            terminals_list[i] = terminals_list[i].strip()
        self.terminals = set(terminals_list)

    def print_non_terminals(self):
        print("Non-terminals:", self.non_terminals)

    def print_terminals(self):
        print("Terminals:", self.terminals)

    def print_productions(self):
        print("Productions:")
        for nt, rhs in self.productions.items():
            print(f"{nt} -> {' | '.join(rhs)}")

    def get_productions(self, non_terminal):
        return self.productions.get(non_terminal, [])

    def print_productions_for_non_terminal(self, non_terminal):
        productions = self.get_productions(non_terminal)

        if not productions:  # Check if there are no productions for the non-terminal
            print(f"No productions found for non-terminal '{non_terminal}'")
            return

        print("Productions for non-terminal " + str(non_terminal) + ": ", end="")
        for i in range(len(productions) - 1):
            print(str(productions[i]) + " | ", end="")
        print(productions[-1])  # This is safe now because we know the list isn't empty

    def is_cfg(self):
        for left in self.productions:
            if left not in self.non_terminals:
                return False
        return True

    def compute_first(self):
        first = {nt: set() for nt in self.non_terminals}

        # Initialize FIRST for terminals
        for terminal in self.terminals:
            first[terminal] = {terminal}

        # Initialize FIRST for non-terminals to be empty sets
        for non_terminal in self.non_terminals:
            first[non_terminal] = set()

        def first_of(symbol, visited=set()):
            # Avoid infinite recursion on cyclic dependencies
            if symbol in visited:
                return first[symbol]

            visited.add(symbol)

            # If the symbol is a terminal, return the symbol itself
            if symbol in self.terminals:
                return {symbol}

            # If the symbol is ε, return ε
            if symbol == "ε":
                return {"ε"}

            # If already computed, return the stored set
            if first[symbol]:
                return first[symbol]

            result = set()

            # Compute FIRST of the non-terminal
            for production in self.get_productions(symbol):
                symbols = self.split_production(production)  # Split into individual symbols
                for sym in symbols:
                    # Check if it's a valid terminal or non-terminal
                    if sym in self.terminals:
                        result.add(sym)
                        break  # If terminal, stop and break (cannot continue with ε)
                    elif sym in self.non_terminals:
                        first_sym = first_of(sym, visited)  # Recursively compute FIRST for non-terminals
                        result.update(first_sym - {"ε"})  # Add FIRST of non-terminal, excluding ε
                        if "ε" not in first_sym:  # If no ε, stop processing
                            break
                    elif sym == "ε":
                        result.add("ε")  # Handle ε explicitly
                        break
                    else:
                        raise ValueError(f"Invalid symbol: {sym} from {symbol}, {symbols}")  # Raise error if invalid symbol
                else:  # If all symbols can derive ε (i.e., the entire production can be ε)
                    result.add("ε")

            first[symbol] = result
            return result

        # Compute FIRST sets for all non-terminals
        for nt in self.non_terminals:
            first_of(nt)

        return first

    def split_production(self, production):
        """
        Split production into individual symbols (handles cases like `aA` -> ['a', 'A']).
        """
        # Assuming a valid production format, splitting non-terminals and terminals
        symbols = []

        production_elements = production.split(" ")
        for production_element in production_elements:
            if production_element in self.terminals or production_element in self.non_terminals:
                symbols.append(production_element)
            else:
                for char in production:
                    if char.isupper():  # Non-terminal
                        symbols.append(char)
                    else:  # Terminal
                        symbols.append(char)
        return symbols

    def compute_follow(self, first):
        follow = {nt: set() for nt in self.non_terminals}
        follow[self.start_symbol].add("$")  # Start symbol follows the end-of-input marker

        def follow_of(non_terminal):
            for lhs, productions in self.productions.items():
                for production in productions:
                    symbols = self.split_production(production)  # Split production into individual symbols
                    for i, symbol in enumerate(symbols):
                        if symbol == non_terminal:
                            # Case 1: If it's not the last symbol in the production
                            if i + 1 < len(symbols):
                                next_symbol = symbols[i + 1].strip()
                                if next_symbol in self.terminals:
                                    follow[non_terminal].add(next_symbol)
                                else:
                                    follow[non_terminal].update(first[next_symbol] - {"ε"})
                                    # If next_symbol can derive ε, propagate FOLLOW(lhs)
                                    if "ε" in first.get(next_symbol, set()):
                                        follow[non_terminal].update(follow[lhs])
                            else:  # Case 2: If it's the last symbol, propagate FOLLOW(lhs)
                                follow[non_terminal].update(follow[lhs])

        # Iterate until no changes occur (fixpoint)
        changed = True
        while changed:
            changed = False
            for nt in self.non_terminals:
                before = len(follow[nt])
                follow_of(nt)
                after = len(follow[nt])
                if after > before:
                    changed = True

        return follow