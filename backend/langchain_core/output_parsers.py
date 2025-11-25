class JsonOutputParser:
    def __init__(self, pydantic_object=None):
        self.pydantic_object = pydantic_object

    def get_format_instructions(self):
        return ""

    async def parse(self, text: str):
        # Not used in tests; provide placeholder
        return {}
