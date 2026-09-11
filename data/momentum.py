from pandas import Series, DataFrame

class Momentum():
    """Handles momentum-based features"""

    def __init__(self, df: DataFrame) -> None:
        self.df = df