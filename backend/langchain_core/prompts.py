class ChatPromptTemplate:
    def __init__(self, messages=None):
        self.messages = messages or []

    @classmethod
    def from_messages(cls, messages):
        return cls(messages=messages)

    def __or__(self, other):
        # Return a Chain object that supports further composition
        return Chain([self, other])


class Chain:
    def __init__(self, parts):
        self.parts = parts

    def __or__(self, other):
        return Chain(self.parts + [other])

    async def ainvoke(self, payload: dict):
        # Deliberately fail to trigger service fallback behavior in tests
        raise Exception("Stub Chain: no external model available in test environment")
