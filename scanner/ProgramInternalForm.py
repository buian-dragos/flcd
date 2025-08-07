class ProgramInternalForm:
    def __init__(self):
        self.token_position_type = []

    def add(self, token, pos, token_type):
        self.token_position_type.append((token, pos, token_type))

    def __str__(self):
        result = []
        for token, pos, token_type in self.token_position_type:
            result.append(f"{token} - {pos} -> {token_type}")
        return "\n".join(result)