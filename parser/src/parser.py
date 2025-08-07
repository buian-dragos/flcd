class LL1Parser:
    def __init__(self, grammar):
        self.grammar = grammar
        self.first_sets = grammar.compute_first()
        self.follow_sets = grammar.compute_follow(self.first_sets)
        self.parsing_table = self.build_parsing_table()

    def build_parsing_table(self):
        table = {}
        for non_terminal in self.grammar.non_terminals:
            table[non_terminal] = {}
            for terminal in self.grammar.terminals.union({'$'}):
                table[non_terminal][terminal] = None  # Initialize with None (empty)

        # Fill the table with appropriate productions
        for non_terminal in self.grammar.productions:
            for production in self.grammar.get_productions(non_terminal):
                first_of_prod = self.compute_first_of_production(production)
                for terminal in first_of_prod:
                    if terminal != 'ε':
                        if table[non_terminal][terminal] is not None:
                            print(f"Conflict at {non_terminal}, {terminal}")
                        table[non_terminal][terminal] = f"{non_terminal} -> {production}"
                if 'ε' in first_of_prod:
                    for terminal in self.follow_sets[non_terminal]:
                        if table[non_terminal][terminal] is not None:
                            print(f"Conflict at {non_terminal}, {terminal}")
                        table[non_terminal][terminal] = f"{non_terminal} -> ε"

        return table

    def compute_first_of_production(self, production):
        first = set()
        for symbol in production:
            first_of_symbol = self.first_sets.get(symbol, set())
            first.update(first_of_symbol - {"ε"})
            if "ε" not in first_of_symbol:
                break
            else:
                first.add("ε")
        return first

    def split_production(self, production):
        """
        Split production into individual symbols (handles cases like `aA` -> ['a', 'A']).
        """
        # Assuming a valid production format, splitting non-terminals and terminals
        symbols = []

        production_elements = production.split(" ")
        for production_element in production_elements:
            if production_element in self.grammar.terminals or production_element in self.grammar.non_terminals:
                symbols.append(production_element)
            else:
                for char in production:
                    if char.isupper():  # Non-terminal
                        symbols.append(char)
                    else:  # Terminal
                        symbols.append(char)
        return symbols

    def parse(self, sequence):
        """
        Parse the input sequence using the LL(1) parsing table.
        Args:
            sequence (list): A list of tokens to parse.
        Returns:
            tuple: (result, parse_tree) where result is True/False indicating success/failure,
                   and parse_tree is a structure representing the derivation tree or error details.
        """
        stack = ["$", self.grammar.start_symbol]  # Stack initialized with end marker and start symbol
        input_tokens = sequence + ["$"]  # Add end-of-input marker to the input sequence
        index = 0  # Pointer to the current token in the input sequence
        parse_tree = []  # List to represent the derivation steps or parse tree nodes

        while stack:
            top = stack.pop()  # Get the top of the stack
            current_token = input_tokens[index]  # Current token in the input sequence

            # If top of stack is a terminal
            if top in self.grammar.terminals or top == "$":
                if top == current_token:  # Match
                    parse_tree.append(f"Match: {top}")
                    index += 1  # Move to the next token in the input
                else:  # Mismatch
                    error_message = f"Error: Expected {top} but found {current_token}"
                    return False, [error_message]

            # If top of stack is a non-terminal
            elif top in self.grammar.non_terminals:
                # Look up the parsing table entry
                production = self.parsing_table.get(top, {}).get(current_token)

                if production:  # If there's a production to apply
                    parse_tree.append(production)  # Add the production to the parse tree
                    _, rhs = production.split("->")  # Split the production
                    rhs_symbols = rhs.strip().split()  # Split the RHS into symbols

                    # Push the RHS of the production onto the stack in reverse order
                    for symbol in reversed(rhs_symbols):
                        if symbol != "ε":  # Ignore epsilon (ε)
                            stack.append(symbol)
                else:  # No production found
                    error_message = f"Error: No rule for {top} on input {current_token}"
                    return False, [error_message]
            else:  # Invalid symbol
                error_message = f"Error: Invalid symbol {top} in stack"
                return False, [error_message]

        # If stack is empty and input is fully processed, parsing is successful
        if index == len(input_tokens) and not stack:
            return True, parse_tree

        # If input is not fully processed or stack is not empty, parsing failed
        error_message = "Error: Parsing incomplete. Input or stack left unprocessed."
        return False, [error_message]


class ParserOutput:
    def __init__(self, parsing_table):
        self.parsing_table = parsing_table  # The parsing table to be transformed

    def transform_to_representation(self):
        # Transform the parsing table into a tabular representation
        representation = "index    Info       Parent    Right sibling\n"
        index = 1  # Start indexing from 1
        rows = []  # Collect rows for tabular representation

        for non_terminal, rules in self.parsing_table.items():
            parent_index = index
            rows.append({"index": index, "info": non_terminal, "parent": 0, "right_sibling": 0})
            index += 1

            siblings = [rule for rule in rules.values() if rule is not None]
            for i, rule in enumerate(siblings):
                rows.append({
                    "index": index,
                    "info": rule,
                    "parent": parent_index,
                    "right_sibling": index + 1 if i + 1 < len(siblings) else 0
                })
                index += 1

        # Fix the Right sibling for non-terminals
        for i, row in enumerate(rows):
            if i > 0 and rows[i - 1]["parent"] == 0 and row["parent"] == 0:
                rows[i - 1]["right_sibling"] = row["index"]

        # Format the rows into a tabular representation
        for row in rows:
            representation += f"{row['index']:<8} {row['info']:<10} {row['parent']:<8} {row['right_sibling']:<8}\n"

        return representation

    def print_to_screen(self):
        # Print the parsing table or representation to the console
        print(self.transform_to_representation())

    def print_to_file(self, filename):
        # Write the representation of the parsing table to a file in the specified format
        try:
            with open(filename, 'w', encoding="utf-8") as f:
                f.write(self.transform_to_representation())
        except Exception as e:
            print(f"An error occurred: {e}")
