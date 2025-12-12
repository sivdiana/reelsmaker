import pandas as pd
import logging
def fill_nans(df: pd.DataFrame) -> pd.DataFrame:
    """
    Заполняет пропущенные значения координат линейной интерполяцией.

    Args:
        df (pd.DataFrame): Датафрейм с координатами.

    Returns:
        pd.DataFrame: Обновлённый датафрейм.
    """
    coords=['x', 'y', 'z']

    total_points = len(df) * 3

    nan_before = ((df[coords].isna().sum().sum())/total_points) * 100

    logging.info("Процент пропущенных значений до заполнения: %.2f%%", nan_before)
    
    df[coords] = df[coords].interpolate(method='linear', limit_direction='both')
    if df[coords].isna().any().any():
        logging.warning("После интерполяции остались пропущенные значения")
    return df
