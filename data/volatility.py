from pandas import Series, DataFrame

class Volatility():
    """Handles volatility based features"""

    def __init__(self, df: DataFrame) -> None:
        self.df = df