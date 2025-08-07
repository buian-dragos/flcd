class FA:
    def __init__(self, file_paths, classifications):
        self.states = {}
        self.initial_states = {}
        self.final_states = {}
        self.alphabets = {}
        self.transitions = {}
        self.classifications = classifications
        self.load_from_files(file_paths)

    def load_from_files(self, file_paths):
        for i, file_path in enumerate(file_paths):
            classification = self.classifications[i]
            self.states[classification] = set()
            self.final_states[classification] = set()
            self.alphabets[classification] = set()
            self.transitions[classification] = {}

            with open(file_path, 'r') as f:
                lines = [line.strip() for line in f if line.strip() and not line.startswith('#')]

            self.states[classification] = set(lines[0].split())
            self.initial_states[classification] = lines[1].strip()
            self.final_states[classification] = set(lines[2].split())
            self.alphabets[classification] = set(lines[3].split())

            for line in lines[4:]:
                parts = line.split(";")
                for part in parts:
                    transition = part.strip().split()
                    if len(transition) == 3:
                        state_from, symbol, state_to = transition
                        if (state_from, symbol) not in self.transitions[classification]:
                            self.transitions[classification][(state_from, symbol)] = state_to

    def classify(self, sequence):
        for classification in self.classifications:
            current_state = self.initial_states[classification]
            valid = True

            for symbol in sequence:
                if (current_state, symbol) in self.transitions[classification]:
                    current_state = self.transitions[classification][(current_state, symbol)]
                else:
                    valid = False
                    break

            if valid and current_state in self.final_states[classification]:
                return classification

        return "Unknown"


fa = FA(["./IO/FA1.in", "./IO/FA2.in"], ["Integer", "Identifier"])

for i in range(10):
    inp = input("Enter a sequence: ")
    result = fa.classify(inp)
    print(f"{inp}: {result}")
