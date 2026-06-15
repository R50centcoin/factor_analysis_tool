import os
import sys
import subprocess
import pandas as pd
from scripts.data_loader import load_data, get_data_info

class FactorAnalysisApp:
    def __init__(self):
        self.data_path = None
        self.data = None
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
            elif choice == "0":
                print("Выход из программы. До свидания!")
                break
            else:
                print("Неверный ввод. Пожалуйста, выберите пункт от 0 до 4.")
    
    def show_menu(self):
        print("\n" + "="*50)
        print("ИНТЕРАКТИВНЫЙ ИНСТРУМЕНТ ФАКТОРНОГО АНАЛИЗА")
        print("="*50)
        print("1. Загрузить данные (CSV)")
        print("2. Выбрать параметры анализа")
        print("3. Запустить факторный анализ")
        print("4. Открыть инструкцию пользователя (PDF)")
        print("0. Выход")
        print("-"*50)
        if self.data_path:
            print(f"Текущие данные: {self.data_path}")
        else:
            print("Данные не загружены.")
        print(f"Параметры: вращение={self.rotation}, метод={self.fm}, факторов={self.nfactors}")
    
    def load_data_interactive(self):
        path = input("Введите путь к CSV файлу (например, data/survey.csv): ").strip()
        if not path:
            print("Путь не может быть пустым.")
            return
        df, error = load_data(path)
        if error:
            print(f"Ошибка: {error}")
            return
        self.data_path = path
        self.data = df
        print("Данные успешно загружены!")
        print(get_data_info(df))
    
    def select_parameters(self):
        if self.data is None:
            print("Сначала загрузите данные (пункт 1).")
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
        print("Параметры успешно обновлены.")
    
    def run_analysis(self):
        if self.data is None or self.data_path is None:
            print("Ошибка: данные не загружены. Сначала выполните пункт 1.")
            return
        
        os.makedirs("data", exist_ok=True)
        temp_csv = os.path.join("data", "temp_input.csv")
        self.data.to_csv(temp_csv, index=False)
        
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        r_script = os.path.join("r_scripts", "factor_analysis_r.R")
        if not os.path.exists(r_script):
            print(f"Ошибка: R скрипт не найден по пути {r_script}")
            return
        
        cmd = [
            "Rscript", r_script,
            temp_csv,
            output_dir,
            self.rotation,
            self.fm,
            str(self.nfactors)
        ]
        
        print("Запуск факторного анализа на R... Подождите.")
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if result.returncode != 0:
                print("Ошибка при выполнении R скрипта:")
                print(result.stderr)
            else:
                print("Анализ успешно завершен!")
                print(result.stdout)
                if result.stderr:
                    print("Предупреждения R:")
                    print(result.stderr)
                print(f"Результаты сохранены в папку {output_dir}/ (plots/ и tables/)")
        except FileNotFoundError:
            print("Ошибка: Rscript не найден. Убедитесь, что R установлен и добавлен в PATH.")
        except Exception as e:
            print(f"Непредвиденная ошибка: {e}")
    
    def open_manual(self):
        manual_path = os.path.join("notes", "user_manual.pdf")
        if not os.path.exists(manual_path):
            print(f"Инструкция не найдена: {manual_path}")
            return
        try:
            if sys.platform == "win32":
                os.startfile(manual_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", manual_path])
            else:
                subprocess.run(["xdg-open", manual_path])
        except Exception as e:
            print(f"Не удалось открыть инструкцию: {e}")