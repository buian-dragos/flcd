import re
from SymbolTable import SymbolTable
from ProgramInternalForm import ProgramInternalForm


class Scanner:
    def __init__(self, symbol_table, token_file):
        self.symbol_table = symbol_table
        self.keywords = set()
        self.operators = set()
        self.punctuation = set()
        self.pif = ProgramInternalForm()
        self.load_tokens(token_file)

    def load_tokens(self, token_file_path):
        with open(token_file_path, "r") as file:
            for line in file:
                line = line.strip()
                if line.startswith("- Reserved Words:"):
                    self.keywords.update(line.split(" ")[3:])
                elif line.startswith("- Operators:"):
                    self.operators.update(line.split(" ")[2:])
                elif line.startswith("- Separators:"):
                    self.punctuation.update(line.split(" ")[2:])
                    if 'space' in self.punctuation:
                        self.punctuation.remove('space')
                        self.punctuation.add(' ')

    def is_identifier(self, token):
        return re.match(r'^[a-zA-Z_]\w*$', token) and token not in self.keywords

    def is_number(self, token):
        if re.match(r'^\d+$', token):
            if len(token) > 1 and token.startswith('0'):
                return False
            return True
        return False

    def scan(self, file_content):
        errors = []
        lines = file_content.splitlines()
        for line_num, line in enumerate(lines, start=1):
            line = self.remove_comments(line).strip()
            if not line:
                continue

            tokens = re.findall(r'\w+|:=|<=|>=|<|>|[()+\-*/%={};,\[\]]|\s+', line)
            col_num = 1
            for token in tokens:
                token = token.strip()
                if not token:
                    continue

                if token in self.keywords:
                    self.pif.add(token, (-1, -1), 2)
                elif token in self.operators:
                    self.pif.add(token, (-1, -1), 3)
                elif token in self.punctuation:
                    self.pif.add(token, (-1, -1), 4)
                elif self.is_number(token):
                    if not self.symbol_table.contains_term(token):
                        self.symbol_table.add(token)
                    pos = self.symbol_table.find_position_of_term(token)
                    self.pif.add("CONST", pos, 0)
                elif self.is_identifier(token):
                    if not self.symbol_table.contains_term(token):
                        self.symbol_table.add(token)
                    pos = self.symbol_table.find_position_of_term(token)
                    self.pif.add("IDENTIFIER", pos, 1)
                else:
                    errors.append(f"Lexical error at line {line_num}, column {col_num}, token '{token}'")

                col_num += len(token) + 1

        return errors

    def remove_comments(self, line):
        return re.sub(r'//.*', '', line)

    def write_output(self, base_filename):
        with open(f"IO/PIF_{base_filename}.out", "w") as pif_out:
            pif_out.write(str(self.pif))

        with open(f"IO/ST_{base_filename}.out", "w") as st_out:
            st_out.write(str(self.symbol_table))


if __name__ == "__main__":
    token_file = "IO/token.in"

    for filename in ["p1.txt", "p1err.txt", "p2.txt", "p3.txt"]:
        st = SymbolTable(50)
        scanner = Scanner(st, token_file)

        with open(f"IO/{filename}", "r") as f:
            content = f.read()

        errors = scanner.scan(content)

        if errors:
            for error in errors:
                print(f"{filename}: {error}")
        else:
            print(f"{filename} is lexically correct.")

        base_filename = filename.split('.')[0]
        scanner.write_output(base_filename)
