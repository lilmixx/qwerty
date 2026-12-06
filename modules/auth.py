import flet as ft
from database import Database as db
import sys
import os
import time
import threading

# Добавляем путь к корню проекта для импортов
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class LoginPage:
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.title = "Авторизация - Обувной магазин"
        self.page.vertical_alignment = ft.MainAxisAlignment.CENTER
        self.page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self.page.bgcolor = "#FFFFFF"
        self.db = db()
        
        # Пытаемся подключиться к БД
        try:
            self.db.connect()
            print("База данных подключена")
        except Exception as e:
            print(f"Не удалось подключиться к БД: {e}")
    
    def build_ui(self):
        """Строим интерфейс авторизации"""
        
        PRIMARY_COLOR = "#00FA9A"
        FORM_BG_COLOR = "#FFFFFF"
        
        # Поле логина
        self.login_field = ft.TextField(
            label="Логин",
            hint_text="Введите ваш логин",
            width=300,
            height=45,
            text_size=14,
            border_color=ft.colors.GREY_400,
            focused_border_color=PRIMARY_COLOR,
            content_padding=ft.padding.all(12),
        )
        
        # Поле пароля
        self.password_field = ft.TextField(
            label="Пароль",
            hint_text="Введите ваш пароль",
            password=True,
            can_reveal_password=True,
            width=300,
            height=45,
            text_size=14,
            border_color=ft.colors.GREY_400,
            focused_border_color=PRIMARY_COLOR,
            content_padding=ft.padding.all(12),
        )
        
        # Кнопка "Войти"
        login_button = ft.ElevatedButton(
            text="Войти",
            width=300,
            height=45,
            style=ft.ButtonStyle(
                color=ft.colors.BLACK,
                bgcolor=PRIMARY_COLOR,
            ),
            on_click=self.on_login_click
        )
        
        # Кнопка "Войти как гость"
        guest_button = ft.TextButton(
            text="Войти как гость",
            width=300,
            height=45,
            style=ft.ButtonStyle(
                color=ft.colors.BLACK,
                bgcolor=PRIMARY_COLOR,
            ),
            on_click=self.on_guest_click
        )
        
        # Кнопка тестирования
        test_button = ft.ElevatedButton(
            "ТЕСТИРОВАНИЕ",
            width=300,
            height=35,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor="#9C27B0",
            ),
            on_click=self.on_test_click
        )
        
        # Текст ошибки
        self.error_text = ft.Text(
            "",
            color=ft.colors.RED,
            size=12,
            visible=False
        )
        
        # Собираем форму
        login_form = ft.Column(
            controls=[
                ft.Text("Авторизация", size=24, weight=ft.FontWeight.BOLD, color=ft.colors.BLACK87),
                ft.Container(height=20),
                self.login_field,
                ft.Container(height=10),
                self.password_field,
                ft.Container(height=20),
                login_button,
                ft.Container(height=10),
                guest_button,
                ft.Container(height=10),
                test_button,
                ft.Container(height=10),
                self.error_text
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0
        )
        
        # Контейнер формы
        form_container = ft.Container(
            content=login_form,
            padding=ft.padding.symmetric(horizontal=40, vertical=30),
            bgcolor=FORM_BG_COLOR,
            border_radius=12,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=20,
                color=ft.colors.GREY_400,
                offset=ft.Offset(0, 4),
            ),
            width=380,
        )
        
        # Основной контейнер
        main_container = ft.Container(
            content=form_container,
            expand=True,
            alignment=ft.alignment.center,
            padding=20
        )
        
        return main_container
    
    def on_test_click(self, e):
        """Обработка нажатия кнопки тестирования"""
        print("\n" + "="*60)
        print("КНОПКА ТЕСТИРОВАНИЯ НАЖАТА!")
        print("="*60)
        
        # Пытаемся импортировать TestManager из корня проекта
        test_manager = None
        try:
            # Прямой импорт из корня
            import sys
            import os
            
            # Добавляем корень проекта в путь
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if project_root not in sys.path:
                sys.path.insert(0, project_root)
                print(f"Добавлен путь в sys.path: {project_root}")
            
            # Пробуем импортировать
            print("Импортирую TestManager...")
            from test_manager import TestManager
            test_manager = TestManager(self.page)
            print("TestManager успешно создан")
            
        except ImportError as e:
            print(f"Ошибка импорта TestManager: {e}")
            print("Содержимое корня проекта:")
            
            # Показываем что есть в корне
            import os
            root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            files = os.listdir(root_dir)
            for file in files:
                print(f"   • {file}")
            
            self._show_dialog(
                "Ошибка загрузки тестов",
                f"Не удалось загрузить модуль тестирования.\n\n"
                f"Убедитесь, что файл test_manager.py находится\n"
                f"в корне проекта (рядом с maim-progect.py).\n\n"
                f"Ошибка: {str(e)}",
                is_error=True
            )
            return
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            import traceback
            traceback.print_exc()
            self._show_dialog("Ошибка", f"Произошла ошибка:\n{str(e)}", is_error=True)
            return
        
        # Если дошли сюда, тест-менеджер загружен
        self._show_test_selection_dialog(test_manager)
    
    def _show_test_selection_dialog(self, test_manager):
        """Показать диалог выбора тестов"""
        print("Открываю меню выбора тестов")
        
        dialog = ft.AlertDialog(
            title=ft.Text("АВТОТЕСТИРОВАНИЕ", size=18, weight=ft.FontWeight.BOLD),
            content=ft.Column([
                ft.Text("Выберите автотест для запуска:", size=14),
                ft.Container(height=10),
                ft.Text("АВТОТЕСТЫ АВТОРИЗАЦИИ:", size=12, color=ft.colors.GREY_600),
                ft.Container(height=5),
                ft.Text("АВТОТЕСТЫ ПОИСКА ТОВАРОВ:", size=12, color=ft.colors.GREY_600),
                ft.Container(height=5),
            ], tight=True),
            actions=[
                # Автотесты авторизации
                ft.ElevatedButton(
                    "АВТОТЕСТ: Позитивная авторизация",
                    on_click=lambda e: self._run_auto_test(dialog, "positive", "Позитивная авторизация"),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor="#4CAF50"
                    ),
                    height=35,
                    width=250
                ),
                ft.ElevatedButton(
                    "АВТОТЕСТ: Негативная авторизация",
                    on_click=lambda e: self._run_auto_test(dialog, "negative", "Негативная авторизация"),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor="#F44336"
                    ),
                    height=35,
                    width=250
                ),
                
                # Автотесты поиска
                ft.ElevatedButton(
                    "АВТОТЕСТ: Позитивный поиск товаров",
                    on_click=lambda e: self._run_auto_search_test(dialog, "positive", "Позитивный поиск"),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor="#2196F3"
                    ),
                    height=35,
                    width=250
                ),
                ft.ElevatedButton(
                    "АВТОТЕСТ: Негативный поиск товаров",
                    on_click=lambda e: self._run_auto_search_test(dialog, "negative", "Негативный поиск"),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor="#FF9800"
                    ),
                    height=35,
                    width=250
                ),
                
                # Все автотесты
                ft.ElevatedButton(
                    "ЗАПУСТИТЬ ВСЕ АВТОТЕСТЫ",
                    on_click=lambda e: self._run_all_auto_tests(dialog, "Все автотесты системы"),
                    style=ft.ButtonStyle(
                        color=ft.colors.WHITE,
                        bgcolor="#9C27B0"
                    ),
                    height=40,
                    width=250
                ),
                
                ft.Container(height=10),
                
                # Кнопка отмены
                ft.TextButton(
                    "Отмена",
                    on_click=lambda e: self._close_dialog(dialog)
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.CENTER
        )
        
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()
    
    def _run_auto_test(self, dialog, test_type, test_name):
        """Запуск автотеста авторизации"""
        print(f"\nЗАПУСК АВТОТЕСТА: {test_name}")
        print(f"   Время: {self._get_timestamp()}")
        print("-" * 40)
        
        # Закрываем диалог выбора
        dialog.open = False
        self.page.update()
        
        # Показываем сообщение о запуске
        self._show_dialog(
            "Запуск автотеста",
            f"Автотест '{test_name}' запущен!\n\n"
            f"Тест автоматически заполнит поля ввода\n"
            f"и проверит переход на страницу каталога.\n\n"
            f"Наблюдайте за процессом в консоли."
        )
        
        # Запускаем автотест
        try:
            self.run_auto_auth_test(test_type)
            print(f"\nАвтотест '{test_name}' завершен")
            print(f"   Время: {self._get_timestamp()}")
        except Exception as e:
            print(f"\nОШИБКА при выполнении автотеста '{test_name}':")
            print(f"   {str(e)}")
            print(f"   Время: {self._get_timestamp()}")
    
    def run_auto_auth_test(self, test_type="positive"):
        """Запуск автоматического теста авторизации"""
        print("\n" + "="*60)
        print(f"ЗАПУСК АВТОТЕСТА: {'ПОЗИТИВНАЯ' if test_type == 'positive' else 'НЕГАТИВНАЯ'} АВТОРИЗАЦИЯ")
        print("="*60)
        
        def execute_auto_test():
            try:
                if test_type == "positive":
                    # ПОЗИТИВНЫЙ тест: используем реальные данные из БД
                    print("1. Поиск реального пользователя в БД...")
                    
                    try:
                        db_instance = db()
                        if db_instance.connect():
                            cursor = db_instance.connection.cursor()
                            cursor.execute('SELECT "Логин", "Пароль" FROM users LIMIT 1')
                            user_data = cursor.fetchone()
                            cursor.close()
                            db_instance.disconnect()
                            
                            if user_data:
                                login = user_data[0]
                                password = user_data[1]
                                print(f"   Найден реальный пользователь: {login}")
                                print(f"   Пароль: {'*' * len(password)}")
                            else:
                                print("   Нет реальных пользователей, использую тестовые")
                                login = "admin@example.com"
                                password = "admin123"
                        else:
                            print("   Не удалось подключиться к БД, использую тестовые данные")
                            login = "admin@example.com"
                            password = "admin123"
                    except Exception as db_error:
                        print(f"   Ошибка при получении данных: {db_error}")
                        login = "admin@example.com"
                        password = "admin123"
                    
                    test_description = "Позитивная авторизация (реальные данные)"
                    
                else:
                    # НЕГАТИВНЫЙ тест: используем некорректные данные
                    print("1. Генерация некорректных данных...")
                    
                    timestamp = int(time.time())
                    login = f"wrong_user_{timestamp}@test.com"
                    password = f"wrong_password_{timestamp}"
                    
                    print(f"   Сгенерированы некорректные данные:")
                    print(f"   Логин: {login}")
                    print(f"   Пароль: {password}")
                    
                    test_description = "Негативная авторизация (некорректные данные)"
                
                # Шаг 2: Заполняем поля автоматически
                print(f"\n2. Автоматическое заполнение полей...")
                
                # Используем задержку чтобы UI успел обновиться
                time.sleep(1)
                
                # Заполняем поля напрямую в основном потоке
                self._fill_fields_and_login(login, password, test_description)
                
            except Exception as e:
                print(f"Ошибка в автотесте: {e}")
                import traceback
                traceback.print_exc()
        
        # Запускаем автотест в отдельном потоке
        thread = threading.Thread(target=execute_auto_test)
        thread.daemon = True
        thread.start()
    
    def _fill_fields_and_login(self, login, password, test_description):
        """Заполнение полей и выполнение входа"""
        try:
            print(f"   Заполняю поля для теста: {test_description}")
            
            # Заполняем поля
            self.login_field.value = login
            self.password_field.value = password
            
            # Сбрасываем ошибку если была
            self.error_text.visible = False
            
            # Обновляем UI
            self.page.update()
            
            print(f"   Поля заполнены:")
            print(f"      Логин: {login}")
            print(f"      Пароль: {'*' * len(password)}")
            
            # Небольшая задержка для визуализации
            time.sleep(1)
            
            # Выполняем вход
            print(f"\n3. Автоматический вход...")
            
            # Вызываем обработчик напрямую
            self._simulate_login_click()
            
            print("   Кнопка 'Войти' нажата автоматически")
            
            # Проверяем результат через 2 секунды
            time.sleep(2)
            
            print(f"\n4. Проверка результата...")
            print(f"   Текущий маршрут: {self.page.route}")
            print(f"   Сообщение об ошибке: {self.error_text.value if self.error_text.visible else 'Нет'}")
            
            if test_description.startswith("Позитивная"):
                # Для позитивного теста ожидаем переход на каталог
                if self.page.route == "catalog":
                    print("   УСПЕХ! Переход на каталог выполнен!")
                else:
                    print(f"   ОШИБКА: Ожидался переход на 'catalog', но текущий маршрут: {self.page.route}")
            else:
                # Для негативного теста ожидаем остаться на login или получить ошибку
                if self.page.route == "login" or self.page.route == "":
                    print("   УСПЕХ: Переход не выполнен (ожидаемо для некорректных данных)")
                else:
                    print(f"   Неожиданный маршрут: {self.page.route}")
                
                if self.error_text.visible:
                    print(f"   Сообщение об ошибке отображается: {self.error_text.value}")
                else:
                    print("   Сообщение об ошибке не отображается")
            
            print(f"\nАвтотест '{test_description}' завершен!")
            
        except Exception as e:
            print(f"Ошибка при выполнении автотеста: {e}")
            import traceback
            traceback.print_exc()
    
    def _simulate_login_click(self):
        """Имитация нажатия кнопки входа"""
        login = self.login_field.value.strip()
        password = self.password_field.value.strip()
        
        print(f"\nПопытка входа:")
        print(f"   Логин: {login}")
        print(f"   Пароль: {'*' * len(password) if password else '(пусто)'}")
        
        if not login:
            self.show_error("Введите логин")
            print("   Ошибка: логин не введен")
            return
        
        if not password:
            self.show_error("Введите пароль")
            print("   Ошибка: пароль не введен")
            return
        
        user = self.auth_user(login, password)
        
        if user:
            print(f"   Успешный вход!")
            print(f"      Пользователь: {user.name}")
            print(f"      Роль: {user.role}")
            
            self.page.client_storage.set("current_user", user.to_dict())
            self.show_success(f"Добро пожаловать, {user.name}!")
            
            # Небольшая задержка перед переходом
            time.sleep(0.5)
            
            self.page.go("catalog")
        else:
            print(f"   Ошибка: неверный логин или пароль")
            self.show_error("Неверный логин или пароль")
    
    def _run_auto_search_test(self, dialog, test_type, test_name):
        """Запуск автотеста поиска"""
        print(f"\nЗАПУСК АВТОТЕСТА ПОИСКА: {test_name}")
        print(f"   Время: {self._get_timestamp()}")
        print("-" * 40)
        
        # Закрываем диалог выбора
        dialog.open = False
        self.page.update()
        
        # Показываем сообщение о запуске
        self._show_dialog(
            "Запуск автотеста поиска",
            f"Автотест '{test_name}' запущен!\n\n"
            f"Для выполнения этого теста необходимо:\n"
            f"1. Успешно авторизоваться\n"
            f"2. Перейти в каталог товаров\n"
            f"3. Использовать поисковые запросы из консоли\n\n"
            f"Результаты теста выведены в консоль."
        )
        
        # Запускаем автотест поиска
        try:
            # Импортируем TestManager для запуска теста поиска
            import sys
            import os
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if project_root not in sys.path:
                sys.path.insert(0, project_root)
            
            from test_manager import TestManager
            test_manager = TestManager(self.page)
            
            if test_type == "positive":
                test_manager.run_positive_search_test()
            else:
                test_manager.run_negative_search_test()
                
            print(f"\nАвтотест поиска '{test_name}' завершен")
            print(f"   Время: {self._get_timestamp()}")
        except Exception as e:
            print(f"\nОШИБКА при выполнении автотеста поиска '{test_name}':")
            print(f"   {str(e)}")
            print(f"   Время: {self._get_timestamp()}")
    
    def _run_all_auto_tests(self, dialog, test_name):
        """Запуск всех автотестов"""
        print(f"\nЗАПУСК ВСЕХ АВТОТЕСТОВ")
        print(f"   Время: {self._get_timestamp()}")
        print("-" * 40)
        
        # Закрываем диалог выбора
        dialog.open = False
        self.page.update()
        
        # Показываем сообщение о запуске
        self._show_dialog(
            "Запуск всех автотестов",
            f"Все автотесты системы запущены!\n\n"
            f"Тесты будут выполняться последовательно:\n"
            f"1. Позитивная авторизация\n"
            f"2. Негативная авторизация\n"
            f"3. Позитивный поиск\n"
            f"4. Негативный поиск\n\n"
            f"Наблюдайте за процессом в консоли."
        )
        
        # Запускаем все автотесты последовательно
        try:
            # Создаем функцию для последовательного запуска
            def run_all_tests_sequence():
                try:
                    # 1. Позитивная авторизация
                    print("\n" + "="*60)
                    print("1. АВТОТЕСТ: ПОЗИТИВНАЯ АВТОРИЗАЦИЯ")
                    print("="*60)
                    self.run_auto_auth_test("positive")
                    time.sleep(3)
                    
                    # 2. Негативная авторизация (если остались на login)
                    if self.page.route == "login" or self.page.route == "":
                        print("\n" + "="*60)
                        print("2. АВТОТЕСТ: НЕГАТИВНАЯ АВТОРИЗАЦИЯ")
                        print("="*60)
                        self.run_auto_auth_test("negative")
                    else:
                        print("\nПропускаем негативный тест авторизации, так как уже вошли в систему")
                    
                    time.sleep(2)
                    
                    # 3. Позитивный поиск (требует авторизации)
                    print("\n" + "="*60)
                    print("3. АВТОТЕСТ: ПОЗИТИВНЫЙ ПОИСК")
                    print("="*60)
                    self._run_auto_search_test_simple("positive")
                    
                    time.sleep(2)
                    
                    # 4. Негативный поиск
                    print("\n" + "="*60)
                    print("4. АВТОТЕСТ: НЕГАТИВНЫЙ ПОИСК")
                    print("="*60)
                    self._run_auto_search_test_simple("negative")
                    
                    print("\nВСЕ АВТОТЕСТЫ ВЫПОЛНЕНЫ!")
                    
                except Exception as e:
                    print(f"\nОшибка при выполнении последовательности тестов: {e}")
            
            # Запускаем в отдельном потоке
            thread = threading.Thread(target=run_all_tests_sequence)
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            print(f"\nОШИБКА при запуске всех автотестов: {str(e)}")
    
    def _run_auto_search_test_simple(self, test_type):
        """Упрощенный автотест поиска (только вывод информации)"""
        try:
            import sys
            import os
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if project_root not in sys.path:
                sys.path.insert(0, project_root)
            
            from test_manager import TestManager
            test_manager = TestManager(self.page)
            
            if test_type == "positive":
                test_manager.run_positive_search_test()
            else:
                test_manager.run_negative_search_test()
                
        except Exception as e:
            print(f"Ошибка автотеста поиска: {e}")
    
    def _get_timestamp(self):
        """Получить текущее время"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
    
    def on_login_click(self, e):
        """Обработка входа (используется обычным пользователем)"""
        self._simulate_login_click()
    
    def on_guest_click(self, e):
        """Вход как гость"""
        print(f"\nВход как гость")
        print(f"   Время: {self._get_timestamp()}")
        
        guest_user = {
            'Роль сотрудника': 'Гость',
            'ФИО': 'Гость',
            'Логин': 'guest',
        }
        
        self.page.client_storage.set("current_user", guest_user)
        self.show_success("Вы вошли как гость")
        
        # Небольшая задержка перед переходом
        time.sleep(0.5)
        
        self.page.go('catalog')
    
    def auth_user(self, login: str, password: str):
        """Аутентификация пользователя"""
        try:
            user = self.db.get_user_with_credentials(login, password)
            return user
        except Exception as e:
            print(f"   Ошибка при аутентификации: {e}")
            return None
    
    def show_error(self, message: str):
        """Показать ошибку"""
        self.error_text.value = message
        self.error_text.visible = True
        self.page.update()
        
        # Автоматически скрыть через 3 секунды
        def hide_error():
            time.sleep(3)
            self.error_text.visible = False
            self.page.update()
        
        thread = threading.Thread(target=hide_error)
        thread.daemon = True
        thread.start()
    
    def show_success(self, message: str):
        """Показать успешное сообщение"""
        dialog = ft.AlertDialog(
            title=ft.Text("Успешно", color="#2E8B57"),
            content=ft.Text(message),
            actions=[
                ft.TextButton(
                    "OK", 
                    on_click=lambda e: self._close_dialog(dialog),
                    style=ft.ButtonStyle(color="#00FA9A")
                )
            ],
        )
        
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()
    
    def _show_dialog(self, title, message, is_error=False):
        """Показать диалоговое окно"""
        color = ft.colors.RED if is_error else ft.colors.BLACK
        dialog = ft.AlertDialog(
            title=ft.Text(title, color=color),
            content=ft.Text(message),
            actions=[
                ft.TextButton(
                    "OK", 
                    on_click=lambda e: self._close_dialog(dialog)
                )
            ]
        )
        
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()
    
    def _close_dialog(self, dialog):
        """Закрыть диалоговое окно"""
        dialog.open = False
        self.page.update()