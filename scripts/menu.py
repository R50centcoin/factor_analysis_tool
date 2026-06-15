import os
import sys
import subprocess
import pandas as pd
import tkinter.messagebox as mb
from scripts.data_loader import load_data, get_data_info

class FactorAnalysisApp:
    def __init__(self):
        self.data_path = None
        self.data = None
        self.selected_vars = None   # список выбранных колонок
        self.rotation = "varimax"
        self.fm = "pa"
        self.nfactors = "auto"
        self.valid_rotations = ["varimax", "oblimin", "promax", "none"]
        self.valid_fm = ["pa", "pc", "ml"]
        
    def run(self):
        while True:
            self.show_menu()
            choice = input("> ").strip()
            if choice == "1":
                self.load_data_interactive()
            elif choice == "2":
                self.select_parameters()
            elif choice == "3":
                self.run_analysis()
            elif choice == "4":
                self.open_manual()
            elif choice == "5":
                self.select_variables()
            elif choice == "0":
                print("Выход из программы. До свидания!")
                break
            else:
                mb.showerror("Неверный ввод", "Пожалуйста, выберите пункт от 0 до 5.")
    
    def show_menu(self):
        print("\n" + "="*50)
        print("ИНТЕРАКТИВНЫЙ ИНСТРУМЕНТ ФАКТОРНОГО АНАЛИЗА")
        print("="*50)
        print("1. Загрузить данные (CSV/SAV)")
        print("2. Выбрать параметры анализа")
        print("3. Запустить факторный анализ")
        print("4. Открыть инструкцию пользователя (PDF)")
        print("5. Выбрать переменные для анализа")
        print("0. Выход")
        print("-"*50)
        if self.data_path:
            print(f"Текущие данные: {self.data_path}")
        else:
            print("Данные не загружены.")
        if self.selected_vars:
            print(f"Выбрано переменных: {len(self.selected_vars)}")
        else:
            print("Переменные не выбраны (будут использованы все числовые)")
        print(f"Параметры: вращение={self.rotation}, метод={self.fm}, факторов={self.nfactors}")
    
    def load_data_interactive(self):
        path = input("Введите путь к файлу (CSV/SAV/XLSX): ").strip()
        if not path:
            mb.showerror("Ошибка", "Путь не может быть пустым.")
            return
        df, error = load_data(path)
        if error:
            mb.showerror("Ошибка загрузки", error)
            return
        self.data_path = path
        self.data = df
        self.selected_vars = None   # после загрузки сбросить выбор
        mb.showinfo("Успех", f"Данные загружены!\n{get_data_info(df)}")
    
    def select_variables(self):
        if self.data is None:
            mb.showerror("Ошибка", "Сначала загрузите данные (пункт 1).")
            return
        
        # Получаем список числовых колонок
        numeric_cols = self.data.select_dtypes(include=['number']).columns.tolist()
        if len(numeric_cols) == 0:
            mb.showerror("Ошибка", "Нет числовых переменных для анализа.")
            return
        
        print("\nДоступные числовые переменные:")
        for i, col in enumerate(numeric_cols, 1):
            print(f"{i}. {col}")
        print("\nВведите номера переменных, которые хотите включить (например: 1,3,5-8)")
        print("Или нажмите Enter, чтобы использовать все.")
        choice = input("> ").strip()
        
        if choice == "":
            self.selected_vars = numeric_cols
            mb.showinfo("Выбор переменных", f"Используются все числовые переменные ({len(numeric_cols)} шт.)")
            return
        
        # Парсинг ввода: "1,3,5-8"
        selected_indices = set()
        for part in choice.split(','):
            part = part.strip()
            if '-' in part:
                start, end = part.split('-')
                start = int(start) - 1
                end = int(end)
                for idx in range(start, end):
                    if 0 <= idx < len(numeric_cols):
                        selected_indices.add(idx)
            else:
                idx = int(part) - 1
                if 0 <= idx < len(numeric_cols):
                    selected_indices.add(idx)
        
        if not selected_indices:
            mb.showerror("Ошибка", "Не выбрано ни одной корректной переменной.")
            return
        
        self.selected_vars = [numeric_cols[i] for i in sorted(selected_indices)]
        mb.showinfo("Выбор переменных", f"Выбрано {len(self.selected_vars)} переменных:\n{', '.join(self.selected_vars)}")
    
    def select_parameters(self):
        if self.data is None:
            mb.showerror("Ошибка", "Сначала загрузите данные (пункт 1).")
            return
        
        print("\nВыберите метод вращения:")
        for i, rot in enumerate(self.valid_rotations, 1):
            print(f"{i}. {rot}")
        while True:
            try:
                rot_choice = int(input("Ваш выбор (номер): ").strip())
                if 1 <= rot_choice <= len(self.valid_rotations):
                    self.rotation = self.valid_rotations[rot_choice-1]
                    break
                else:
                    print("Неверный номер.")
            except ValueError:
                print("Введите число.")
        
        print("\nВыберите метод извлечения факторов:")
        for i, m in enumerate(self.valid_fm, 1):
            print(f"{i}. {m} (pa - principal axis, pc - principal components, ml - maximum likelihood)")
        while True:
            try:
                fm_choice = int(input("Ваш выбор (номер): ").strip())
                if 1 <= fm_choice <= len(self.valid_fm):
                    self.fm = self.valid_fm[fm_choice-1]
                    break
                else:
                    print("Неверный номер.")
            except ValueError:
                print("Введите число.")
        
        print("\nУкажите количество факторов:")
        print("1. Автоматическое определение (по параллельному анализу)")
        print("2. Ввести вручную")
        while True:
            choice = input("Ваш выбор (1 или 2): ").strip()
            if choice == "1":
                self.nfactors = "auto"
                break
            elif choice == "2":
                while True:
                    try:
                        n = int(input("Введите целое число факторов (например, 2): ").strip())
                        if n > 0:
                            self.nfactors = n
                            break
                        else:
                            print("Число должно быть положительным.")
                    except ValueError:
                        print("Введите целое число.")
                break
            else:
                print("Введите 1 или 2.")
        mb.showinfo("Параметры", f"Параметры сохранены:\nВращение {self.rotation}\nМетод {self.fm}\nФакторов {self.nfactors}")
    
    def run_analysis(self):
        if self.data is None or self.data_path is None:
            mb.showerror("Ошибка", "Данные не загружены. Сначала выполните пункт 1.")
            return
        
        # Определяем, какие переменные использовать
        if self.selected_vars:
            analysis_data = self.data[self.selected_vars]
            if len(analysis_data.columns) < 2:
                mb.showerror("Ошибка", "Выбрано менее 2 переменных. Выберите больше.")
                return
        else:
            analysis_data = self.data.select_dtypes(include=['number'])
            if analysis_data.shape[1] < 2:
                mb.showerror("Ошибка", "Недостаточно числовых переменных (нужно минимум 2).")
                return
        
        # Сохраняем временный CSV
        os.makedirs("data", exist_ok=True)
        temp_csv = os.path.join("data", "temp_input.csv")
        analysis_data.to_csv(temp_csv, index=False)
        
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        r_script = os.path.join("r_scripts", "factor_analysis_r.R")
        if not os.path.exists(r_script):
            mb.showerror("Ошибка", f"R скрипт не найден: {r_script}")
            return
        
        # Путь к Rscript (настройте под свою версию)
        rscript_path = r"C:\Program Files\R\R-4.6.0\bin\x64\Rscript.exe"
        
        cmd = [rscript_path, r_script, temp_csv, output_dir, self.rotation, self.fm, str(self.nfactors)]
        
        print("Запуск факторного анализа на R... Подождите (может занять минуту).")
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if result.returncode != 0:
                mb.showerror("Ошибка R", f"Не удалось выполнить анализ:\n{result.stderr}")
            else:
                mb.showinfo("Успех", f"Анализ завершён!\nРезультаты в папке {output_dir}/\nСмотрите plots и tables.")
                if result.stdout:
                    print("Вывод R:", result.stdout)
                if result.stderr:
                    print("Предупреждения R:", result.stderr)
        except FileNotFoundError:
            mb.showerror("Ошибка", f"Rscript не найден по пути {rscript_path}.\nУкажите правильный путь к Rscript.exe в коде.")
        except Exception as e:
            mb.showerror("Непредвиденная ошибка", str(e))
    
    def open_manual(self):
        manual_path = os.path.join("notes", "user_manual.pdf")
        if not os.path.exists(manual_path):
            mb.showerror("Инструкция не найдена", f"Файл {manual_path} отсутствует.\nСоздайте PDF в папке notes/")
            return
        try:
            if sys.platform == "win32":
                os.startfile(manual_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", manual_path])
            else:
                subprocess.run(["xdg-open", manual_path])
        except Exception as e:
            mb.showerror("Ошибка", f"Не удалось открыть инструкцию: {e}")