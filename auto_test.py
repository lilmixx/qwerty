# auto_test.py - Автоматическое тестирование с заполнением полей
import time
import threading
import sys
import os

# Добавляем путь к корню
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Database

class AutoAuthTester:
    def __init__(self, login_page_instance):
        """Инициализация автотеста с экземпляром LoginPage"""
        self.login_page = login_page_instance
        self.page = login_page_instance.page
        self.db = Database()
        self.results = []
    
    def log(self, message):
        """Логирование"""
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
        self.results.append(message)
    
    def run_auto_positive_test(self):
        """Автотест: позитивная авторизация"""
        self.log("="*50)
        self.log("АВТОТЕСТ: ПОЗИТИВНАЯ АВТОРИЗАЦИЯ")
        self.log("="*50)
        
        try:
            # Шаг 1: Подключаемся к БД
            self.log("1. Подключение к базе данных...")
            if not self.db.connect():
                self.log("Не удалось подключиться к БД")
                return False
            
            self.log("Подключено к PostgreSQL")
            
            # Шаг 2: Получаем реального пользователя из БД
            self.log("2. Поиск реального пользователя в БД...")
            cursor = self.db.connection.cursor()
            cursor.execute('SELECT "Логин", "Пароль" FROM users LIMIT 1')
            user_data = cursor.fetchone()
            cursor.close()
            
            if not user_data:
                self.log("В базе нет пользователей для теста")
                self.db.disconnect()
                return False
            
            real_login = user_data[0]
            real_password = user_data[1]
            
            self.log(f"Найден пользователь: {real_login}")
            self.log(f"Пароль: {'*' * len(real_password)}")
            
            # Шаг 3: Заполняем поля автоматически
            self.log("3. Автоматическое заполнение полей...")
            
            # Используем threading чтобы избежать блокировки UI
            def fill_and_login():
                try:
                    # Ждем немного чтобы UI был готов
                    time.sleep(1)
                    
                    # Заполняем поля
                    self.login_page.login_field.value = real_login
                    self.login_page.password_field.value = real_password
                    
                    # Обновляем UI
                    self.page.update()
                    
                    self.log("   Поля заполнены автоматически")
                    self.log("   Логин: " + real_login)
                    self.log("   Пароль: " + "*" * len(real_password))
                    
                    # Ждем немного
                    time.sleep(0.5)
                    
                    # Нажимаем кнопку входа
                    self.log("4. Автоматический клик по кнопке 'Войти'...")
                    
                    # Создаем fake event
                    class FakeEvent:
                        pass
                    
                    fake_event = FakeEvent()
                    self.login_page.on_login_click(fake_event)
                    
                    self.log("   Кнопка 'Войти' нажата")
                    
                    # Проверяем переход через 2 секунды
                    time.sleep(2)
                    
                    current_route = self.page.route
                    if current_route == "catalog":
                        self.log("   УСПЕХ: Переход на страницу каталога выполнен!")
                        self.log(f"  Текущий маршрут: {current_route}")
                    else:
                        self.log(f"   ОШИБКА: Ожидался переход на 'catalog', но текущий маршрут: {current_route}")
                    
                except Exception as e:
                    self.log(f"   ОШИБКА при выполнении автотеста: {str(e)}")
            
            # Запускаем в отдельном потоке
            thread = threading.Thread(target=fill_and_login)
            thread.daemon = True
            thread.start()
            
            # Ждем завершения
            thread.join(timeout=10)
            
            self.db.disconnect()
            return True
            
        except Exception as e:
            self.log(f"КРИТИЧЕСКАЯ ОШИБКА: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_auto_negative_test(self):
        """Автотест: негативная авторизация"""
        self.log("="*50)
        self.log("АВТОТЕСТ: НЕГАТИВНАЯ АВТОРИЗАЦИЯ")
        self.log("="*50)
        
        try:
            # Шаг 1: Задаем некорректные данные
            self.log("1. Подготовка некорректных данных...")
            
            wrong_login = "wrong_test_user_12345@example.com"
            wrong_password = "very_wrong_password_123!"
            
            self.log(f"   Логин: {wrong_login}")
            self.log(f"   Пароль: {wrong_password}")
            
            # Шаг 2: Заполняем поля автоматически
            self.log("2. Автоматическое заполнение полей некорректными данными...")
            
            def fill_and_login():
                try:
                    # Ждем немного чтобы UI был готов
                    time.sleep(1)
                    
                    # Заполняем поля
                    self.login_page.login_field.value = wrong_login
                    self.login_page.password_field.value = wrong_password
                    
                    # Обновляем UI
                    self.page.update()
                    
                    self.log(" Поля заполнены некорректными данными")
                    
                    # Ждем немного
                    time.sleep(0.5)
                    
                    # Нажимаем кнопку входа
                    self.log("3. Автоматический клик по кнопке 'Войти'...")
                    
                    # Создаем fake event
                    class FakeEvent:
                        pass
                    
                    fake_event = FakeEvent()
                    self.login_page.on_login_click(fake_event)
                    
                    self.log("Кнопка 'Войти' нажата")
                    
                    # Проверяем что остались на странице авторизации (не перешли)
                    time.sleep(2)
                    
                    current_route = self.page.route
                    if current_route == "login" or current_route == "":
                        self.log("УСПЕХ: Переход не выполнен, остались на странице авторизации")
                        self.log(f"   Текущий маршрут: {current_route}")
                        
                        # Проверяем что появилось сообщение об ошибке
                        if hasattr(self.login_page, 'error_text') and self.login_page.error_text.visible:
                            self.log("Сообщение об ошибке отображается")
                        else:
                            self.log("Сообщение об ошибке не отображается")
                    else:
                        self.log(f"ОШИБКА: Неожиданный переход на маршрут: {current_route}")
                    
                except Exception as e:
                    self.log(f"ОШИБКА при выполнении автотеста: {str(e)}")
            
            # Запускаем в отдельном потоке
            thread = threading.Thread(target=fill_and_login)
            thread.daemon = True
            thread.start()
            
            # Ждем завершения
            thread.join(timeout=10)
            
            return True
            
        except Exception as e:
            self.log(f"КРИТИЧЕСКАЯ ОШИБКА: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_all_auto_tests(self):
        """Запуск всех автотестов"""
        self.log("\n" + "="*60)
        self.log("ЗАПУСК ВСЕХ АВТОТЕСТОВ")
        self.log("="*60)
        
        tests = [
            ("Автопозитивный тест", self.run_auto_positive_test),
            ("Автонегативный тест", self.run_auto_negative_test),
        ]
        
        for test_name, test_func in tests:
            self.log(f"\n {test_name}")
            try:
                test_func()
                self.log(f"{test_name} завершен")
            except Exception as e:
                self.log(f"{test_name}: Ошибка - {str(e)}")
        
        # Вывод итогов
        self.log("\n" + "="*60)
        self.log("РЕЗУЛЬТАТЫ АВТОТЕСТИРОВАНИЯ")
        self.log("="*60)
        
        for result in self.results:
            print(result)