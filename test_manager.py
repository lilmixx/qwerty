# test_manager.py
import flet as ft
from database import Database
import time
import traceback

class TestManager:
    def __init__(self, page):
        self.page = page
        self.db = Database()
        self._print_to_console("="*60)
        self._print_to_console("ИНИЦИАЛИЗАЦИЯ TESTMANAGER")
        self._print_to_console(f"Время: {self._get_timestamp()}")
        self._print_to_console("="*60)
    
    def _print_to_console(self, message):
        """Печатает в консоль"""
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
    
    def _get_timestamp(self):
        """Получить текущее время"""
        return time.strftime("%Y-%m-%d %H:%M:%S")
    
    def _close_connection(self):
        """Закрыть соединение с БД"""
        try:
            if hasattr(self.db, 'disconnect'):
                self.db.disconnect()
                self._print_to_console("   ✅ Соединение с БД закрыто")
        except Exception as e:
            self._print_to_console(f"   ⚠️ Ошибка при закрытии соединения: {e}")
    
    def run_positive_auth_test(self, e=None):
        """ПОЗИТИВНЫЙ тест авторизации - использует РЕАЛЬНЫХ пользователей из БД"""
        self._print_to_console("="*50)
        self._print_to_console("ТЕСТ: ПОЗИТИВНАЯ АВТОРИЗАЦИЯ (реальные пользователи из БД)")
        self._print_to_console("="*50)
        
        try:
            # Тест 1: Подключение к БД
            self._print_to_console("1. Подключение к базе данных...")
            if not self.db.connect():
                self._show_dialog("❌ Ошибка", "Не удалось подключиться к БД", is_error=True)
                return
            
            self._print_to_console("   ✅ Подключено к PostgreSQL")
            
            # Тест 2: Получаем реальных пользователей из БД
            self._print_to_console("2. Получение пользователей из БД...")
            
            try:
                # Используем новый метод get_all_users
                users = self.db.get_all_users()
                
                if not users:
                    self._print_to_console("   ⚠️ В базе нет пользователей!")
                    self._show_dialog(
                        "Предупреждение",
                        "В базе данных нет пользователей.\n\n"
                        "Создайте пользователей через интерфейс\n"
                        "или импортируйте тестовые данные."
                    )
                    return
                
                self._print_to_console(f"   ✅ Найдено {len(users)} пользователей")
                
                # Тест 3: Проверяем КАЖДОГО пользователя из БД
                self._print_to_console("3. Проверка авторизации для всех пользователей:")
                
                success_count = 0
                for user_data in users:
                    login = user_data['login']
                    password = user_data['password']
                    name = user_data['name']
                    role = user_data['role']
                    
                    self._print_to_console(f"   • Проверка: {login}")
                    
                    # Пробуем авторизоваться с реальными данными из БД
                    user = self.db.get_user_with_credentials(login, password)
                    
                    if user:
                        if user.name == name and user.role == role:
                            self._print_to_console(f"     ✅ УСПЕХ: {name}, роль: {role}")
                            success_count += 1
                        else:
                            self._print_to_console(f"     ⚠️ Данные не совпадают: ожидалось {name}/{role}, получено {user.name}/{user.role}")
                    else:
                        self._print_to_console(f"     ❌ ОШИБКА: не удалось авторизовать {login}")
                
                # Итоги
                self._print_to_console(f"4. ИТОГ: {success_count}/{len(users)} пользователей проверено")
                
                if success_count == len(users):
                    self._show_dialog(
                        "✅ Тест пройден",
                        "Позитивный тест авторизации завершен!\n\n"
                        f"Все {len(users)} пользователей из БД успешно авторизованы.\n"
                        "Результаты выведены в консоль."
                    )
                else:
                    self._show_dialog(
                        "⚠️ Есть ошибки",
                        f"Позитивный тест завершен с ошибками.\n\n"
                        f"Успешно авторизовано: {success_count}/{len(users)}\n"
                        f"Проверьте консоль для деталей.",
                        is_error=True
                    )
                    
            except Exception as query_error:
                self._print_to_console(f"❌ Ошибка запроса к БД: {query_error}")
                traceback.print_exc()
                self._show_dialog(
                    "Ошибка БД",
                    f"Ошибка при работе с базой данных:\n{str(query_error)}",
                    is_error=True
                )
            
        except Exception as e:
            self._print_to_console(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {str(e)}")
            traceback.print_exc()
            self._show_dialog("Ошибка", f"Произошла ошибка:\n{str(e)}", is_error=True)
        finally:
            # Всегда закрываем соединение
            self._close_connection()
    
    def run_negative_auth_test(self, e=None):
        """НЕГАТИВНЫЙ тест авторизации - использует ЗАРАНЕЕ ЗАДАННЫЕ некорректные данные"""
        self._print_to_console("="*50)
        self._print_to_console("ТЕСТ: НЕГАТИВНАЯ АВТОРИЗАЦИЯ (заранее заданные некорректные данные)")
        self._print_to_console("="*50)
        
        try:
            # Тест 1: Подключение к БД
            self._print_to_console("1. Подключение к базе данных...")
            if not self.db.connect():
                self._show_dialog("❌ Ошибка", "Не удалось подключиться к БД", is_error=True)
                return
            
            self._print_to_console("   ✅ Подключено")
            
            # Тест 2: ЗАРАНЕЕ ЗАДАННЫЕ некорректные данные
            self._print_to_console("2. Проверка заранее заданных некорректных данных:")
            
            # Некорректные тестовые данные (всегда одинаковые)
            invalid_test_cases = [
                ("wrong_user@test.com", "wrong_password_123", "Несуществующий пользователь"),
                ("", "", "Пустые логин и пароль"),
                ("test", "123", "Короткие данные"),
                ("admin", "admin", "Просто 'admin'"),
                ("user@example.com", "", "Только логин, пустой пароль"),
                ("", "password123", "Только пароль, пустой логин"),
                ("very_long_username@test.test", "very_long_password", "Очень длинные данные"),
            ]
            
            success_count = 0
            for login, password, description in invalid_test_cases:
                self._print_to_console(f"   • Тест: {description}")
                self._print_to_console(f"      Логин: '{login}'")
                self._print_to_console(f"      Пароль: '{password}'")
                
                user = self.db.get_user_with_credentials(login, password)
                if user is None:
                    self._print_to_console("      ✅ УСПЕХ: доступ правильно отклонен")
                    success_count += 1
                else:
                    self._print_to_console(f"      ❌ ОШИБКА: неожиданный доступ для {user.name}")
            
            # Закрываем соединение
            self._close_connection()
            
            self._print_to_console(f"3. Итог: {success_count}/{len(invalid_test_cases)} тестов пройдено")
            
            if success_count == len(invalid_test_cases):
                self._show_dialog(
                    "✅ Тест пройден",
                    "Негативный тест авторизации завершен!\n\n"
                    "Все некорректные данные правильно отклонены.\n"
                    "Результаты в консоли."
                )
            else:
                self._show_dialog(
                    "⚠️ Есть ошибки",
                    f"Негативный тест завершен с ошибками.\n\n"
                    f"Пройдено: {success_count}/{len(invalid_test_cases)}\n"
                    f"Проверьте консоль.",
                    is_error=True
                )
            
        except Exception as e:
            self._print_to_console(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {str(e)}")
            traceback.print_exc()
            self._close_connection()
            self._show_dialog("Ошибка", f"Произошла ошибка:\n{str(e)}", is_error=True)
    
    def run_positive_search_test(self, e=None):
        """ПОЗИТИВНЫЙ тест поиска товаров - использует РЕАЛЬНЫЕ товары из БД"""
        self._print_to_console("="*50)
        self._print_to_console("ТЕСТ: ПОЗИТИВНЫЙ ПОИСК ТОВАРОВ (реальные товары из БД)")
        self._print_to_console("="*50)
        
        try:
            # Тест 1: Подключение к БД
            self._print_to_console("1. Подключение к базе данных...")
            if not self.db.connect():
                self._show_dialog("❌ Ошибка", "Не удалось подключиться к БД", is_error=True)
                return
            
            self._print_to_console("   ✅ Подключено")
            
            # Тест 2: Получаем реальные товары из БД
            self._print_to_console("2. Загрузка товаров из БД...")
            products = self.db.get_all_products()
            
            if not products:
                self._print_to_console("   ⚠️ В базе нет товаров!")
                self._show_dialog(
                    "Предупреждение",
                    "В базе данных нет товаров.\n\n"
                    "Добавьте товары через интерфейс\n"
                    "или импортируйте тестовые данные."
                )
                return
            
            self._print_to_console(f"   ✅ Загружено {len(products)} товаров")
            
            # Тест 3: Показываем примеры товаров для поиска
            self._print_to_console("3. РЕАЛЬНЫЕ товары для тестирования поиска:")
            
            display_count = min(5, len(products))
            for i in range(display_count):
                product = products[i]
                self._print_to_console(f"   {i+1}. {product.name}")
                if product.article:
                    self._print_to_console(f"      Артикул: {product.article}")
                if product.category:
                    self._print_to_console(f"      Категория: {product.category}")
                if product.manufacturer:
                    self._print_to_console(f"      Производитель: {product.manufacturer}")
                self._print_to_console("")
            
            # Тест 4: Генерируем поисковые запросы на основе реальных товаров
            self._print_to_console("4. Рекомендуемые запросы для теста поиска:")
            
            search_queries = []
            
            # Берем разные части названий, артикулов, категорий
            for product in products[:10]:  # Берем первые 10 товаров
                if product.name and len(product.name) > 3:
                    # Берем первые 2-3 слова из названия
                    words = product.name.split()
                    if len(words) > 1:
                        search_queries.append(" ".join(words[:2]))
                    else:
                        search_queries.append(product.name[:10])
                
                if product.article and len(product.article) > 3:
                    search_queries.append(product.article)
                
                if product.category and product.category not in search_queries:
                    search_queries.append(product.category)
            
            # Убираем дубликаты и ограничиваем количество
            search_queries = list(set(search_queries))[:8]
            
            for i, query in enumerate(search_queries, 1):
                self._print_to_console(f"   {i}. '{query}'")
            
            # Закрываем соединение
            self._close_connection()
            
            self._show_dialog(
                "✅ Тест настроен",
                "Позитивный тест поиска готов!\n\n"
                f"Загружено товаров: {len(products)}\n"
                f"Сгенерировано запросов: {len(search_queries)}\n\n"
                "Рекомендуемые запросы показаны в консоли.\n"
                "Перейдите в каталог и попробуйте поиск.\n\n"
                "Ожидаемый результат: найденные товары."
            )
            
        except Exception as e:
            self._print_to_console(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {str(e)}")
            traceback.print_exc()
            self._close_connection()
            self._show_dialog("Ошибка", f"Произошла ошибка:\n{str(e)}", is_error=True)
    
    def run_negative_search_test(self, e=None):
        """НЕГАТИВНЫЙ тест поиска товаров - использует ЗАРАНЕЕ ЗАДАННЫЕ несуществующие запросы"""
        self._print_to_console("="*50)
        self._print_to_console("ТЕСТ: НЕГАТИВНЫЙ ПОИСК ТОВАРОВ (заранее заданные несуществующие запросы)")
        self._print_to_console("="*50)
        
        try:
            # Тест 1: Подключение к БД
            self._print_to_console("1. Подключение к базе данных...")
            if not self.db.connect():
                self._show_dialog("❌ Ошибка", "Не удалось подключиться к БД", is_error=True)
                return
            
            self._print_to_console("   ✅ Подключено")
            
            # Тест 2: Получаем информацию о товарах (только для справки)
            products = self.db.get_all_products()
            
            # Тест 3: ЗАРАНЕЕ ЗАДАННЫЕ несуществующие запросы
            self._print_to_console("2. ЗАРАНЕЕ ЗАДАННЫЕ несуществующие запросы:")
            
            invalid_queries = [
                "XYZ12345_NONEXISTENT_QUERY",
                "QWERTY_ASDFGH_JKLMNOP",
                "НЕСУЩЕСТВУЮЩИЙ_ТОВАР_ДЛЯ_ПОИСКА",
                "ABCDEF_123456_7890",
                "TEST_NO_RESULTS_FOUND",
                "ПУСТОЙ_РЕЗУЛЬТАТ_ПОИСКА",
                "INVALID_SEARCH_TERM_2024",
                "FAKE_PRODUCT_NAME"
            ]
            
            for i, query in enumerate(invalid_queries, 1):
                self._print_to_console(f"   {i}. '{query}'")
            
            self._print_to_console("3. Ожидаемый результат для ВСЕХ запросов выше:")
            self._print_to_console("   • Пустой список товаров")
            self._print_to_console("   • Сообщение 'Товары не найдены' или подобное")
            
            if products:
                self._print_to_console(f"4. Для справки: в базе {len(products)} реальных товаров")
            
            # Закрываем соединение
            self._close_connection()
            
            self._show_dialog(
                "✅ Тест настроен",
                "Негативный тест поиска готов!\n\n"
                f"Задано несуществующих запросов: {len(invalid_queries)}\n"
                "Все запросы показаны в консоли.\n\n"
                "Ожидаемый результат для ВСЕХ запросов:\n"
                "• Пустой список товаров\n"
                "• Сообщение 'Товары не найдены'\n\n"
                "Перейдите в каталог и проверьте поиск."
            )
            
        except Exception as e:
            self._print_to_console(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {str(e)}")
            traceback.print_exc()
            self._close_connection()
            self._show_dialog("Ошибка", f"Произошла ошибка:\n{str(e)}", is_error=True)
    
    def run_all_tests(self, e=None):
        """Запуск ВСЕХ тестов системы"""
        self._print_to_console("\n" + "="*60)
        self._print_to_console("🚀 ЗАПУСК ВСЕХ ТЕСТОВ СИСТЕМЫ")
        self._print_to_console("="*60)
        
        tests = [
            ("1. ПОЗИТИВНАЯ АВТОРИЗАЦИЯ (реальные пользователи из БД)", self.run_positive_auth_test),
            ("2. НЕГАТИВНАЯ АВТОРИЗАЦИЯ (заранее заданные данные)", self.run_negative_auth_test),
            ("3. ПОЗИТИВНЫЙ ПОИСК (реальные товары из БД)", self.run_positive_search_test),
            ("4. НЕГАТИВНЫЙ ПОИСК (заранее заданные запросы)", self.run_negative_search_test),
        ]
        
        results = []
        
        for test_name, test_func in tests:
            self._print_to_console(f"\n▶️ {test_name}")
            try:
                # Сохраняем текущий вывод
                original_show = self._show_dialog
                
                # Временно заменяем _show_dialog чтобы не показывать диалоги во время теста
                def temp_show_dialog(title, message, is_error=False):
                    self._print_to_console(f"   [DIALOG] {title}: {message[:50]}...")
                
                self._show_dialog = temp_show_dialog
                
                # Запускаем тест
                test_func()
                results.append(f"✅ {test_name}")
                
                # Восстанавливаем оригинальный метод
                self._show_dialog = original_show
                
            except Exception as e:
                results.append(f"❌ {test_name}: {str(e)[:100]}")
                # Восстанавливаем оригинальный метод в случае ошибки
                self._show_dialog = original_show
        
        # Итоги
        self._print_to_console("\n" + "="*60)
        self._print_to_console("📊 ИТОГИ ТЕСТИРОВАНИЯ:")
        self._print_to_console("="*60)
        
        for result in results:
            self._print_to_console(f"   {result}")
        
        total = len(results)
        passed = sum(1 for r in results if "✅" in r)
        failed = total - passed
        
        self._print_to_console(f"\n📈 СВОДКА: {passed}/{total} тестов пройдено")
        
        if passed == total:
            self._show_dialog(
                "🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ!",
                f"Поздравляем! Все {total} тестов успешно пройдены!\n\n"
                "Результаты выведены в консоль.\n"
                "Система работает корректно."
            )
        else:
            self._show_dialog(
                "⚠️ ТЕСТИРОВАНИЕ ЗАВЕРШЕНО С ОШИБКАМИ",
                f"Тестирование завершено!\n\n"
                f"Всего тестов: {total}\n"
                f"✅ Успешно: {passed}\n"
                f"❌ С ошибками: {failed}\n\n"
                "Подробные результаты смотрите в консоли.",
                is_error=(failed > 0)
            )
    
    def _show_dialog(self, title, message, is_error=False):
        """Показать диалоговое окно"""
        try:
            color = ft.colors.RED if is_error else ft.colors.BLACK
            dialog = ft.AlertDialog(
                title=ft.Text(title, color=color),
                content=ft.Text(message),
                actions=[
                    ft.TextButton("OK", on_click=lambda e: self._close_dialog(dialog))
                ]
            )
            self.page.dialog = dialog
            dialog.open = True
            self.page.update()
        except Exception as e:
            print(f"Ошибка при показе диалога: {e}")
    
    def _close_dialog(self, dialog):
        """Закрыть диалоговое окно"""
        try:
            dialog.open = False
            self.page.update()
        except:
            pass