import pandas as pd
import os

def load_data(file_path):
    if not os.path.exists(file_path):
        return None, f"Файл {file_path} не найден."
    try:
        df = pd.read_csv(file_path)
        if df.empty:
            return None, "Файл пуст."
        if df.shape[1] < 2:
            return None, "Недостаточно переменных (нужно минимум 2)."
        return df, None
    except Exception as e:
        return None, f"Ошибка чтения файла: {e}"

def get_data_info(df):
    if df is None:
        return ""
    info = f"Размер данных: {df.shape[0]} строк, {df.shape[1]} столбцов\n"
    info += f"Типы данных:\n{df.dtypes.to_string()}\n"
    info += f"Первые 5 строк:\n{df.head().to_string()}"
    return info