import flet as ft 
from database import User
import config
import os
def main(page: ft.Page):
    page.title = "dhsfkfkjdkskl"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 10
    current_user = page.client_storage.get("current_user") 

    
    if current_user:
        current_user = User(current_user)
        print(current_user)
            
    page.floating_action_button = None
    def navigate_route():
        page.controls.clear()
        page.floating_action_button = None  
        
        if page.route == 'login':
            
            from modules.auth import LoginPage
            login_page = LoginPage(page).build_ui()
            page.add(
                ft.Container(
                    content = login_page
                )
            )
            return
        
        current_user = User(page.client_storage.get("current_user"))
        if page.route == 'catalog':
            from  modules.catalog import CatalogPage
            catalog_page = CatalogPage(page, current_user).build_ui()
            page.add(
                ft.Container(
                    content=catalog_page
                )
            )
        elif page.route == 'orders/new':
            from  modules.create_order import CreateOrderPage
            create_order_page = CreateOrderPage(page).build_ui()
            page.add(
                ft.Container(
                    content=create_order_page
                )
            )
        elif page.route == 'orders':
            from  modules.orders import OrdersPage
            
            orders_page = OrdersPage(page, current_user).build_ui()
            page.add(
                ft.Container(
                    content=orders_page
                )
            )
        elif page.route == 'catalog/new':
            from modules.new_tovar import NewProductPage
            new_product_page = NewProductPage(page, current_user).build()
            page.add(
                ft.Container(
                    content = new_product_page
                )
            )
        elif page.route.startswith("edit_tovar/"):
            tovar_id = page.route.replace("edit_tovar/", '')
            from  modules.edit_tovar import EditProductPage
            edit_tovar_page = EditProductPage(page, current_user, tovar_id).build()
            page.add(
                ft.Container(
                    content=edit_tovar_page
                )
            )
        elif page.route.startswith("edit_order/"):
            order_id = page.route.replace("edit_order/", '')
            from  modules.edit_order import EditOrderPage
            edit_order_page = EditOrderPage(page, current_user, order_id).build()
            page.add(
                ft.Container(
                    content=edit_order_page
                )
            )
    page.on_route_change = lambda e:navigate_route()
    if not current_user: 
        page.go('login')
    else:
        page.go('catalog')
if __name__=='__main__':
    ft.app(target=main, assets_dir="assets", upload_dir=config.TOVAR_IMAGES_DIR)
    