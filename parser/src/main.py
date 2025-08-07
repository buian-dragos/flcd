from grammar import Grammar
from parser import LL1Parser, ParserOutput

if __name__ == '__main__':
    # Load grammar
    grammar = Grammar("g1.txt")

    # Print grammar details
    print("=== Grammar Details ===")
    grammar.print_non_terminals()
    grammar.print_terminals()
    grammar.print_productions()

    # Print specific production
    # print("\n=== Productions for Non-terminal: Program ===")
    # grammar.print_productions_for_non_terminal("Program")

    # Check if CFG
    if grammar.is_cfg():
        print("\nThe grammar is CFG.")
    else:
        print("\nThe grammar is NOT CFG.")

    # Compute and print FIRST sets
    print("\n=== FIRST Sets ===")
    first_sets = grammar.compute_first()  # Call method from Grammar class
    for nt, fset in first_sets.items():
        print(f"{nt}: {fset}")

    # Compute and print FOLLOW sets
    print("\n=== FOLLOW Sets ===")
    follow_sets = grammar.compute_follow(first_sets)  # Call method from Grammar class
    for nt, fset in follow_sets.items():
        print(f"{nt}: {fset}")

    # Compute parsing table
    parser = LL1Parser(grammar)
    parser_output = ParserOutput(parser.parsing_table)
    parser_output.print_to_file("out1.txt")


    print("=== PARSING Tree ===")
    print(parser.parse(['a', 'b']))