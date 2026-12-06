import flet as ft
from database import Database 
import config
import re
from dialog_manager import DialogManager

class CreateOrderPage:
    def __init__(self, page):
        self.db = Database()
        self.db.connect()
        self.page = page
        self.title = "Новый заказ"
        self.padding = 20
        self.spacing = 10


    def build_ui(self):
        self.page.floating_action_button = None
        self.validation_text = ft.Text("", color=ft.colors.RED, size=12)
        self.validation_view = ft.Row(
            controls=[
                ft.Icon(ft.icons.ERROR, color=ft.colors.RED),
                self.validation_text
            ],
            visible=False
        )
        self.article_input = ft.TextField(
            label="Артикул",
            width=400,
            on_change=self.validate_article,
            helper_text="Формат: А112Т4, 2, F635R4, 2",
            color=ft.colors.BLACK,
            border_color=ft.colors.BLACK,
            focused_border_color=ft.colors.BLACK,
            label_style=ft.TextStyle(color=ft.colors.BLACK), 

            cursor_color=ft.colors.BLACK
        )       
        self.status_drop_down = ft.Dropdown(
            label="Статус заказа",
            width=400,
            options=[
                ft.dropdown.Option("Новый"),
                ft.dropdown.Option("Завершен"),
                ft.dropdown.Option("Отменен"),
            ],
        )
        self.address_input = ft.TextField(
            label="Адрес пункта выдачи", 
            width=400,
            on_change=self.validate_adress,
            helper_text="Формат: 123456, г. Город, ул. Улица, 12",
            color=ft.colors.BLACK,
            border_color=ft.colors.BLACK,
            focused_border_color=ft.colors.BLACK,
            label_style=ft.TextStyle(color=ft.colors.BLACK), 

            cursor_color=ft.colors.BLACK
            )
        self.date_order = ft.TextField(
            label="Дата заказа", 
            helper_text="Формат: ГГГГ-ММ-ДД",
            on_change=self.validate_date,
            width=400,
            color=ft.colors.BLACK,
            border_color=ft.colors.BLACK,
            focused_border_color=ft.colors.BLACK,
            label_style=ft.TextStyle(color=ft.colors.BLACK), 

            cursor_color=ft.colors.BLACK
            )
        self.date_deliver = ft.TextField(
            label="Дата выдачи",
            helper_text="Формат: ГГГГ-ММ-ДД",
            on_change=self.validate_date,
            width=400,
            keyboard_type=ft.KeyboardType.NUMBER,
            color=ft.colors.BLACK,
            border_color=ft.colors.BLACK,
            focused_border_color=ft.colors.BLACK,
            label_style=ft.TextStyle(color=ft.colors.BLACK), 

            cursor_color=ft.colors.BLACK
            )
        self.submit_button = ft.ElevatedButton(
            text="Создать заказ", 
            on_click=self.create_order, 
            bgcolor="#2E8B57", 
            color="#FFFFFF",             
            )

        header = ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.icons.ARROW_BACK,
                        tooltip="Назад",
                        on_click=lambda e: self.page.go('orders'),
                        icon_color=ft.colors.BLACK
                    ),
                    ft.Image(src=config.LOGO_IMAGE, width=40, height=40, fit=ft.ImageFit.CONTAIN,),
                    ft.Container(expand=True)
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            ),
            padding=10
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    header,
                    ft.Text("Создание нового заказа", size=24, weight=ft.FontWeight.BOLD),
                    self.article_input,
                    self.status_drop_down,
                    self.address_input,
                    self.date_order,
                    self.date_deliver,
                    self.validation_view,
                    self.submit_button
                ],
                spacing=15,

            ),
            padding=20
        )

    def validate_inputs(self):
        return (
            self.validate_article(None) and
            self.validate_adress(None) and
            self.validate_date(None)
        )
            
    def validate_date(self, e):
        try:
            date_order = self.date_order.value
            date_deliver = self.date_deliver.value        
            pattern = r'^\d{4}-\d{2}-\d{2}$'     

            if not date_order or not bool(re.match(pattern, date_order)):
                self.validation_text.value = "Неверный формат даты заказа. Используйте ГГГГ-ММ-ДД."                
                self.validation_view.visible = True
                self.page.update()
                return False
            
            if not date_deliver or not bool(re.match(pattern, date_deliver)):
                self.validation_text.value = "Неверный формат даты выдачи. Используйте ГГГГ-ММ-ДД."                
                self.validation_view.visible = True
                self.page.update()
                return False
            
            if date_deliver < date_order:
                self.validation_text.value = "Дата доставки не может быть раньше даты заказа."                
                self.validation_view.visible = True
                self.page.update()
                return False
            
            self.validation_view.visible = False
            self.page.update()
            return True
        except Exception as ex:
            self.validation_text.value = f"Ошибка при проверке даты: {str(ex)}"
            self.validation_view.visible = True
            self.page.update()
            return False

    def validate_adress(self, e):
        try:
            if not self.address_input.value or self.address_input.value.strip() == '':
                self.validation_text.value = "Укажите адрес пункта выдачи."                
                self.validation_view.visible = True
                self.page.update()
                return False
            
            pattern = r'^\d{6}, г\. [А-ЯЁ][а-яё]+, ул\. [0-9А-ЯЁ][0-9А-ЯЁа-яё\s]+, \d+$'     

            if not bool(re.match(pattern, self.address_input.value)):
                self.validation_text.value = "Неверный формат адреса. Пример: 123456, г. Город, ул. Улица, 12"                
                self.validation_view.visible = True
                self.page.update()
                return False
            
            self.validation_view.visible = False
            self.page.update()
            return True
        except Exception as ex:
            self.validation_text.value = f"Ошибка при проверке адреса: {str(ex)}"
            self.validation_view.visible = True
            self.page.update()
            return False

    def validate_article(self, e):
        pass

    def create_order(self, e):
        try:
            if not self.status_drop_down.value:
                DialogManager.show_error_dialog(
                    self.page,
                    "Ошибка валидации",
                    "Выберите статус заказа."
                )
                return
            
            if not self.address_input.value or self.address_input.value.strip() == '':
                DialogManager.show_error_dialog(
                    self.page,
                    "Ошибка валидации",
                    "Укажите адрес пункта выдачи."
                )
                return
            
            if not self.date_deliver.value or self.date_deliver.value.strip() == '':
                DialogManager.show_error_dialog(
                    self.page,
                    "Ошибка валидации",
                    "Укажите дату доставки."
                )
                return
            
            if not self.date_order.value or self.date_order.value.strip() == '':
                DialogManager.show_error_dialog(
                    self.page,
                    "Ошибка валидации",
                    "Укажите дату заказа."
                )
                return
            result = self.db.add_order(
                self.article_input.value, 
                self.status_drop_down.value, 
                self.address_input.value, 
                self.date_order.value, 
                self.date_deliver.value
            )
            print(result)
            
            DialogManager.show_success_dialog(
                self.page,
                "Успешно",
                "Заказ успешно создан!",
                on_close=lambda: self.page.go("/orders")
            )
            
        except Exception as ex:
            DialogManager.show_error_dialog(
                self.page,
                "Ошибка при создании заказа",
                f"При сохранении заказа произошла ошибка:\n\n{str(ex)}"
            )