import flet as ft
from database import Database as db
import os, config

class CatalogPage:
    def __init__(self, page: ft.Page, user):
        self.page = page
        self.page.title = "Каталог товаров"
        self.page.padding = 30
        self.page.bgcolor = "#FFFFFF"
        self.page.scroll = "auto"
        self.user = user
        self.db = db()
        self.db.connect()
        self.all_products = []
        self.all_suppliers = []
        self.load_data()
        
        self.allow_admin_features = self.user.role == 'Администратор'
        self.allow_manager_features = self.allow_admin_features or self.user.role == 'Менеджер'
    
    def load_data(self):
        self.all_products = self.db.get_all_products()
        self.all_suppliers = self.extract_suppliers()

    def extract_suppliers(self):
        suppliers = set()
        for product in self.all_products:
            if product.supplier:
                suppliers.add(product.supplier)
        return sorted(list(suppliers))

    def product_card_admin(self, item):
        highlight = item.discount > 15
        
        return ft.Container(
            padding=20,
            border_radius=10,
            bgcolor="#287c47" if highlight else "#ffffff",
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    self.create_image_widget(item),
                    ft.Column(
                        spacing=4,
                        expand=True,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(
                                        f"{item.category} | {item.name}",
                                        size=16,
                                        weight="bold",
                                        color="white" if highlight else ft.colors.BLACK
                                    ),
                                    
                                ]
                            ),
                            ft.Text(
                                f"Описание товара: {item.description}",
                                color="white" if highlight else ft.colors.BLACK
                            ),
                            ft.Text(
                                f"Производитель: {item.manufacturer}",
                                color="white" if highlight else ft.colors.BLACK
                            ),
                            ft.Text(
                                f"Поставщик: {item.supplier}",
                                color="white" if highlight else ft.colors.BLACK
                            ),
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        f"Цена: {item.final_price:.2f}₽ ",
                                        color="white" if highlight else ft.colors.BLACK,
                                        spans=[
                                            ft.TextSpan(
                                                text=f"{item.price:.2f}₽",
                                                style=ft.TextStyle(
                                                    decoration=ft.TextDecoration.LINE_THROUGH,
                                                    color=ft.colors.RED,
                                                )
                                            )
                                        ]
                                    )
                                ],
                                spacing=10
                            ),
                            ft.Text(
                                f"Количество на складе: {str(item.stock)} шт",
                                color="#1E90FF" if item.stock == 0 else ("white" if highlight else ft.colors.BLACK)
                            )
                        ],
                    ),
                    ft.Text(
                        f"{int(item.discount)}%",
                        size=26,
                        weight="bold",
                        color="white" if highlight else ft.colors.BLACK
                    )
                ]
            ),
            on_click=lambda e: self.edit_product(item)
        )

    def filter_products(self, e=None):
        search_text = self.search_input.value.lower().strip() if self.search_input.value else ""
        selected_supplier = self.supplier_filter.value if self.supplier_filter.value != "Все поставщики" else ""
        
        filtered_products = []
        
        for product in self.all_products:
            matches_search = False
            matches_supplier = True
            
            if search_text:
                search_terms = search_text.split()
                product_fields = [
                    str(product.name).lower(),
                    str(product.article).lower(),
                    str(product.description).lower(),
                    str(product.category).lower(),
                    str(product.manufacturer).lower(),
                    str(product.supplier).lower()
                ]
                
                all_words_match = all(
                    any(term in field or field in term for field in product_fields)
                    for term in search_terms
                )
                
                if search_text in " ".join(product_fields) or all_words_match:
                    matches_search = True
                else:
                    matches_search = False
            else:
                matches_search = True
            
            if selected_supplier:
                matches_supplier = product.supplier == selected_supplier
            
            if matches_search and matches_supplier:
                filtered_products.append(product)
        
        self.products_column.controls = [self.product_card_admin(p) for p in filtered_products]
        self.page.update()

    def build_ui(self):
        """Интерфейс каталога"""
        # Очищаем страницу полностью
        self.page.clean()
        
        # Сбрасываем FAB (плавающую кнопку)
        self.page.floating_action_button = None
        
        header = ft.Row(
            alignment=ft.MainAxisAlignment.START,
            controls=[
                ft.Image(src=config.LOGO_IMAGE, width=40, height=40, fit=ft.ImageFit.CONTAIN,),
                ft.TextButton(
                    text="Список заказов",
                    on_click=lambda e: self.page.go('orders'),
                    style=ft.ButtonStyle(
                        color="#00FA9A"
                    )
                ) if self.allow_manager_features else ft.Container(),
                
                # Кнопка тестирования поиска
                ft.ElevatedButton(
                    "ТЕСТИРОВАНИЕ ПОИСКА",
                    on_click=lambda e: self.run_search_test(),
                    bgcolor="#9C27B0",
                    color="white",
                    height=35
                ) if self.allow_manager_features else ft.Container(),
                
                ft.Row(
                    expand=1,
                    alignment=ft.MainAxisAlignment.END,
                    controls=[
                        ft.Text(
                            f"{self.user.name} ({self.user.role})",
                            size=16,
                            weight="bold"
                        ),
                        ft.TextButton(
                            "Выход",
                            on_click=self.logout,
                            style=ft.ButtonStyle(
                                color="#00FA9A"
                            )
                        )
                    ]
                )
            ]
        )
        
        # Добавляем FAB только если пользователь администратор и мы на странице каталога
        if self.allow_admin_features and self.page.route == 'catalog':
            self.page.floating_action_button = ft.FloatingActionButton(
                text="Добавить товар",
                icon=ft.icons.ADD,
                tooltip="Новый товар",
                on_click=lambda e: self.new_tovar_click(e),
                bgcolor="#00FA9A",
            )
        
        title = ft.Text("Список товаров", size=30, weight="bold")

        filter_row = ft.Row(
            spacing=20,
            controls=[
                ft.TextField(
                    label="Поиск товара",
                    hint_text="Название, артикул, описание...",
                    on_change=self.filter_products,
                    expand=2,
                    border_color="#00FA9A",
                    focused_border_color="#00FA9A",
                    label_style=ft.TextStyle(color="#00FA9A")
                ),
                ft.Dropdown(
                    label="Фильтр по поставщику",
                    options=[ft.dropdown.Option("Все поставщики")] + 
                            [ft.dropdown.Option(s) for s in self.all_suppliers],
                    on_change=self.filter_products,
                    expand=1,
                    border_color="#00FA9A",
                    focused_border_color="#00FA9A",
                    label_style=ft.TextStyle(color="#00FA9A")
                ),
                ft.ElevatedButton(
                    "Сбросить фильтры",
                    on_click=self.reset_filters,
                    bgcolor="#00FA9A",
                    color="black"
                )
            ]
        ) if self.allow_manager_features else ft.Container()

        self.search_input = filter_row.controls[0] if self.allow_manager_features else ft.Container()
        self.supplier_filter = filter_row.controls[1] if self.allow_manager_features else ft.Container()

        self.products_column = ft.Column(
            spacing=25,
            controls=[self.product_card_admin(p) for p in self.all_products]
        )

        # Добавляем все элементы на страницу
        self.page.add(
            header,
            title,
            filter_row,
            self.products_column
        )
        
        # Обновляем страницу чтобы FAB отобразился
        self.page.update()
    
    def run_search_test(self):
        """Запуск тестов поиска"""
        print("\n" + "="*60)
        print("ЗАПУСК ТЕСТИРОВАНИЯ ПОИСКА В КАТАЛОГЕ")
        print("="*60)
        
        try:
            # Импортируем TestManager
            import sys
            import os
            
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if project_root not in sys.path:
                sys.path.insert(0, project_root)
            
            from test_manager import TestManager
            test_manager = TestManager(self.page)
            
            # Создаем диалог выбора теста
            dialog = ft.AlertDialog(
                title=ft.Text("ТЕСТИРОВАНИЕ ПОИСКА ТОВАРОВ", size=18, weight=ft.FontWeight.BOLD),
                content=ft.Column([
                    ft.Text("Выберите тип теста для наглядной демонстрации:", size=14),
                    ft.Container(height=10),
                    ft.Text("Позитивный тест: покажет реальные запросы для поиска", size=12, color=ft.colors.GREY_600),
                    ft.Text("Негативный тест: покажет некорректные запросы", size=12, color=ft.colors.GREY_600),
                    ft.Container(height=10),
                ]),
                actions=[
                    ft.ElevatedButton(
                        "ПОЗИТИВНЫЙ ПОИСК",
                        on_click=lambda e: self._run_search_test_action(dialog, test_manager.run_positive_search_test, "Позитивный поиск"),
                        style=ft.ButtonStyle(
                            color=ft.colors.WHITE,
                            bgcolor="#4CAF50"
                        ),
                        height=35,
                        width=250
                    ),
                    ft.ElevatedButton(
                        "НЕГАТИВНЫЙ ПОИСК",
                        on_click=lambda e: self._run_search_test_action(dialog, test_manager.run_negative_search_test, "Негативный поиск"),
                        style=ft.ButtonStyle(
                            color=ft.colors.WHITE,
                            bgcolor="#F44336"
                        ),
                        height=35,
                        width=250
                    ),
                    ft.ElevatedButton(
                        "НАГЛЯДНАЯ ДЕМОНСТРАЦИЯ",
                        on_click=lambda e: self._run_visual_demo(dialog),
                        style=ft.ButtonStyle(
                            color=ft.colors.WHITE,
                            bgcolor="#2196F3"
                        ),
                        height=35,
                        width=250
                    ),
                    ft.Container(height=10),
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
            
        except ImportError as e:
            print(f"Ошибка импорта TestManager: {e}")
            self._show_dialog(
                "Ошибка загрузки тестов",
                f"Не удалось загрузить модуль тестирования.\n\n"
                f"Убедитесь, что файл test_manager.py находится в корне проекта.",
                is_error=True
            )
        except Exception as e:
            print(f"Ошибка при запуске теста поиска: {e}")
            import traceback
            traceback.print_exc()
            self._show_dialog(
                "Ошибка",
                f"Произошла ошибка:\n{str(e)}",
                is_error=True
            )
    
    def _run_search_test_action(self, dialog, test_function, test_name):
        """Запуск выбранного теста поиска"""
        print(f"\nЗАПУСК ТЕСТА: {test_name}")
        print(f"   Время: {self._get_timestamp()}")
        
        # Закрываем диалог выбора
        dialog.open = False
        self.page.update()
        
        # Показываем сообщение о запуске
        self._show_dialog(
            "Запуск теста поиска",
            f"Тест '{test_name}' запущен!\n\n"
            f"Результаты тестирования будут выведены в консоль.\n"
            f"Для наглядной демонстрации используйте поисковые\n"
            f"запросы, указанные в консоли."
        )
        
        # Запускаем тест
        try:
            test_function()
            print(f"\nТест '{test_name}' завершен")
            print(f"   Время: {self._get_timestamp()}")
        except Exception as e:
            print(f"\nОШИБКА при выполнении теста '{test_name}':")
            print(f"   {str(e)}")
    
    def _run_visual_demo(self, dialog):
        """Наглядная демонстрация работы поиска"""
        print(f"\nНАГЛЯДНАЯ ДЕМОНСТРАЦИЯ ПОИСКА")
        print(f"   Время: {self._get_timestamp()}")
        
        # Закрываем диалог выбора
        dialog.open = False
        self.page.update()
        
        # Проверяем есть ли товары для демонстрации
        if not self.all_products:
            self._show_dialog(
                "Нет товаров",
                "В каталоге нет товаров для демонстрации поиска.\n\n"
                "Добавьте товары через интерфейс администратора.",
                is_error=True
            )
            return
        
        # Показываем диалог с инструкциями
        demo_dialog = ft.AlertDialog(
            title=ft.Text("НАГЛЯДНАЯ ДЕМОНСТРАЦИЯ ПОИСКА", size=18, weight=ft.FontWeight.BOLD),
            content=ft.Column([
                ft.Text("Инструкция для демонстрации:", size=14),
                ft.Container(height=10),
                ft.Text("1. Скопируйте один из запросов ниже", size=12),
                ft.Text("2. Вставьте в поле поиска товара", size=12),
                ft.Text("3. Нажмите Enter или дождитесь автоматического поиска", size=12),
                ft.Container(height=15),
                ft.Text("Примеры запросов для позитивного поиска:", size=12, color=ft.colors.GREY_600),
                ft.Container(height=5),
            ]),
            actions=[
                # Кнопки с примерами поисковых запросов
                ft.ElevatedButton(
                    f"Поиск: '{self.all_products[0].name[:20]}...'",
                    on_click=lambda e: self._fill_search_field(self.all_products[0].name[:20]),
                    style=ft.ButtonStyle(
                        color=ft.colors.BLACK,
                        bgcolor="#E3F2FD"
                    ),
                    height=35,
                    width=250
                ),
                ft.ElevatedButton(
                    f"Поиск: '{self.all_products[0].category}'",
                    on_click=lambda e: self._fill_search_field(self.all_products[0].category),
                    style=ft.ButtonStyle(
                        color=ft.colors.BLACK,
                        bgcolor="#E3F2FD"
                    ),
                    height=35,
                    width=250
                ) if self.all_products[0].category else ft.Container(),
                ft.ElevatedButton(
                    f"Негативный: 'XYZ12345_NONEXISTENT'",
                    on_click=lambda e: self._fill_search_field("XYZ12345_NONEXISTENT"),
                    style=ft.ButtonStyle(
                        color=ft.colors.BLACK,
                        bgcolor="#FFEBEE"
                    ),
                    height=35,
                    width=250
                ),
                ft.Container(height=10),
                ft.TextButton(
                    "Закрыть",
                    on_click=lambda e: self._close_dialog(demo_dialog)
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.CENTER
        )
        
        # Заполняем примеры запросов
        examples_content = []
        examples_content.append(ft.Text("Примеры запросов для позитивного поиска:", size=12, color=ft.colors.GREY_600))
        examples_content.append(ft.Container(height=5))
        
        # Добавляем примеры из реальных товаров (первые 3)
        for i, product in enumerate(self.all_products[:3]):
            if product.name:
                examples_content.append(ft.Text(f"   • {product.name[:30]}...", size=11))
            if product.article:
                examples_content.append(ft.Text(f"   • Артикул: {product.article}", size=11))
        
        examples_content.append(ft.Container(height=10))
        examples_content.append(ft.Text("Примеры для негативного поиска:", size=12, color=ft.colors.GREY_600))
        examples_content.append(ft.Text("   • XYZ12345_NONEXISTENT", size=11))
        examples_content.append(ft.Text("   • НЕСУЩЕСТВУЮЩИЙ_ТОВАР", size=11))
        
        demo_dialog.content.controls.extend(examples_content)
        
        self.page.dialog = demo_dialog
        demo_dialog.open = True
        self.page.update()
        
        # Выводим информацию в консоль
        print("\nИНФОРМАЦИЯ ДЛЯ ДЕМОНСТРАЦИИ:")
        print(f"   Всего товаров: {len(self.all_products)}")
        print("\n   Примеры реальных товаров для поиска:")
        for i, product in enumerate(self.all_products[:3]):
            print(f"   {i+1}. {product.name}")
            if product.article:
                print(f"      Артикул: {product.article}")
            if product.category:
                print(f"      Категория: {product.category}")
        print("\n   Примеры некорректных запросов:")
        print("   • XYZ12345_NONEXISTENT")
        print("   • НЕСУЩЕСТВУЮЩИЙ_ТОВАР")
        print("   • QWERTY_ASDFGH_JKLMNOP")
    
    def _fill_search_field(self, search_text):
        """Заполнить поле поиска указанным текстом"""
        if hasattr(self, 'search_input'):
            self.search_input.value = search_text
            self.page.update()
            
            # Автоматически запускаем поиск через 1 секунду
            import threading
            def trigger_search():
                import time
                time.sleep(1)
                print(f"\nАВТОМАТИЧЕСКИЙ ПОИСК: '{search_text}'")
                self.filter_products()
            
            thread = threading.Thread(target=trigger_search)
            thread.daemon = True
            thread.start()
            
            # Закрываем диалог
            if self.page.dialog:
                self.page.dialog.open = False
                self.page.update()
            
            self._show_dialog(
                "Поиск выполнен",
                f"Поле поиска заполнено текстом:\n'{search_text}'\n\n"
                f"Поиск будет выполнен автоматически."
            )
    
    def _get_timestamp(self):
        """Получить текущее время"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
    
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

    def new_tovar_click(self, e):
        self.page.go('catalog/new')
        
    def create_image_widget(self, product):
        if product.photo:
            image_src = os.path.join(config.TOVAR_IMAGES_DIR, product.photo)
        else:
            image_src = config.PLACEHOLDER_IMAGE
        return ft.Container(
            content=ft.Image(
                src=image_src,
                fit=ft.ImageFit.CONTAIN,
                height=150,
                width=250,
            ),
            alignment=ft.alignment.center,
        )

    def reset_filters(self, e):
        self.search_input.value = ""
        self.supplier_filter.value = "Все поставщики"
        self.products_column.controls = [self.product_card_admin(p) for p in self.all_products]
        self.page.update()
        
    def edit_product(self, product):
        if self.allow_admin_features:
            self.page.go(f'edit_tovar/{product.tovar_id}')
        else: 
            pass
        
    def logout(self, e):
        """Выход из системы"""
        # Сбрасываем FAB при выходе
        self.page.floating_action_button = None
        self.page.update()
        
        # Удаляем пользователя из хранилища
        self.page.client_storage.remove("current_user")
        print('Пользователь удален из хранилища')
        
        # Переходим на страницу авторизации
        self.page.go('login')