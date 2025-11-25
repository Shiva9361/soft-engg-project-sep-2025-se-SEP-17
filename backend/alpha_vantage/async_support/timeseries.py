# Minimal stub to satisfy imports in tests
class TimeSeries:
    def __init__(self, *args, **kwargs):
        pass

    async def get_intraday(self, *args, **kwargs):
        # return a minimal structure similar to alpha_vantage responses
        return {"Meta Data": {}}, {}
