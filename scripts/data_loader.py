import pandas as pd
import os

def load_data(file_path):
    if not os.path.exists(file_path):
        return None, f"Файл {file_path} не найден."
    try:
        if file_path.endswith('.sav'):
            import pyreadstat
            df, meta = pyreadstat.read_sav(file_path)
            # Выведем информацию о переменных для сведения
            print(f"Число наблюдений: {len(df)}")
            print(f"Число переменных: {len(df.columns)}")
            print("Типы переменных:\n", df.dtypes.value_counts())
        elif file_path.endswith('.xlsx'):
            df = pd.read_excel(file_path, engine='openpyxl')
        else:
            # CSV с автокодировкой
            try:
                df = pd.read_csv(file_path, encoding='utf-8')
            except UnicodeDecodeError:
                try:
                    df = pd.read_csv(file_path, encoding='latin1')
                except:
                    df = pd.read_csv(file_path, encoding='cp1251')
        
        if df.empty:
            return None, "Файл пуст."
        # Оставляем только числовые столбцы (для факторного анализа)
        numeric_df = df.select_dtypes(include=['number'])
        if numeric_df.shape[1] < 2:
            return None, f"Найдено только {numeric_df.shape[1]} числовых переменных. Нужно минимум 2."
        # Если были нечисловые, предупредим
        if numeric_df.shape[1] < df.shape[1]:
            print(f"Внимание: отброшено {df.shape[1] - numeric_df.shape[1]} нечисловых столбцов. Оставлено {numeric_df.shape[1]} числовых.")
        return numeric_df, None
    except Exception as e:
        return None, f"Ошибка чтения файла: {e}"

def get_data_info(df):
    if df is None:
        return ""
    info = f"Размер данных: {df.shape[0]} строк, {df.shape[1]} столбцов\n"
    info += f"Переменные (числовые):\n{df.columns.tolist()}\n"
    info += f"Первые 5 строк:\n{df.head().to_string()}"
    return info