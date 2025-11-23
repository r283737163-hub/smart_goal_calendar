import flet as ft

def main(page: ft.Page):
    page.title = "Тест приложения"
    page.add(ft.Text("✅ Приложение запущено успешно!"))
    page.add(ft.Text("Flet работает корректно"))

ft.app(target=main)