import flet as ft
from components.calendar_view import CalendarView
from components.goals_manager import GoalsManager
from components.events_manager import EventsManager
from components.statistics import StatisticsView
from database.database import DatabaseManager
from themes.theme_manager import ThemeManager
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SmartGoalCalendarApp:
    def __init__(self):
        self.theme_manager = ThemeManager()
        self.db_manager = DatabaseManager()
        self.current_page = None
        
    def main(self, page: ft.Page):
        self.current_page = page
        self.setup_page(page)
        self.create_main_ui(page)
        
    def setup_page(self, page: ft.Page):
        """Настройка страницы"""
        page.title = "🎯 Smart Goal Calendar Pro - VSCode Edition"
        page.theme_mode = self.theme_manager.current_theme
        page.padding = 0
        page.window.width = 1400
        page.window.height = 900
        page.window.min_width = 1200
        page.window.min_height = 800
        page.fonts = {
            "Inter": "fonts/Inter.ttf",
            "JetBrains Mono": "fonts/JetBrainsMono.ttf"
        }
        
        # Применяем кастомную тему
        page.theme = self.theme_manager.get_theme()
        
    def create_main_ui(self, page: ft.Page):
        """Создание основного интерфейса"""
        # AppBar с дополнительными функциями
        app_bar = ft.AppBar(
            title=ft.Row([
                ft.Icon(ft.icons.TASK_ALT, color=self.theme_manager.colors["primary"]),
                ft.Text(" Smart Goal Calendar", style=ft.TextThemeStyle.HEADLINE_MEDIUM),
            ]),
            bgcolor=self.theme_manager.colors["surface"],
            actions=[
                ft.IconButton(
                    ft.icons.BUG_REPORT,
                    tooltip="Отладка (VSCode)",
                    on_click=self.open_debug_panel
                ),
                ft.IconButton(
                    ft.icons.LIGHT_MODE,
                    tooltip="Переключить тему",
                    on_click=lambda _: self.toggle_theme(page)
                ),
                ft.PopupMenuButton(
                    icon=ft.icons.MORE_VERT,
                    items=[
                        ft.PopupMenuItem(
                            text="Экспорт данных",
                            icon=ft.icons.EXPORT_EXPORT,
                            on_click=self.export_data
                        ),
                        ft.PopupMenuItem(
                            text="Импорт данных", 
                            icon=ft.icons.IMPORT_EXPORT,
                            on_click=self.import_data
                        ),
                        ft.PopupMenuItem(),  # Разделитель
                        ft.PopupMenuItem(
                            text="Настройки VSCode",
                            icon=ft.icons.CODE,
                            on_click=self.show_vscode_settings
                        ),
                    ]
                )
            ]
        )
        
        # Боковая панель навигации
        self.nav_rail = ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=80,
            min_extended_width=200,
            group_alignment=-0.9,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.icons.CALENDAR_TODAY_OUTLINED,
                    selected_icon=ft.icons.CALENDAR_TODAY,
                    label="Календарь"
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.STAR_OUTLINED,
                    selected_icon=ft.icons.STAR,
                    label="Мои цели"
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.EVENT_OUTLINED,
                    selected_icon=ft.icons.EVENT,
                    label="События"
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.ANALYTICS_OUTLINED,
                    selected_icon=ft.icons.ANALYTICS,
                    label="Статистика"
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.PALETTE_OUTLINED,
                    selected_icon=ft.icons.PALETTE,
                    label="Тема"
                ),
            ],
            on_change=self.on_navigation_change
        )
        
        # Область контента
        self.content_area = ft.Container(
            expand=True,
            padding=20,
            content=CalendarView(self.db_manager, self.theme_manager).build()
        )
        
        # Основной layout
        main_layout = ft.Row(
            [
                self.nav_rail,
                ft.VerticalDivider(width=1),
                self.content_area,
            ],
            expand=True,
        )
        
        # Добавляем все на страницу
        page.add(app_bar, main_layout)
        
        # Загружаем начальные данные
        self.load_initial_data()
        
    def on_navigation_change(self, e):
        """Обработчик смены вкладки"""
        index = e.control.selected_index
        content_map = {
            0: CalendarView(self.db_manager, self.theme_manager),
            1: GoalsManager(self.db_manager, self.theme_manager),
            2: EventsManager(self.db_manager, self.theme_manager),
            3: StatisticsView(self.db_manager, self.theme_manager),
            4: self.create_theme_customizer()
        }
        
        new_content = content_map.get(index)
        if new_content:
            self.content_area.content = new_content.build() if hasattr(new_content, 'build') else new_content
            self.current_page.update()
    
    def create_theme_customizer(self):
        """Создание кастомайзера темы"""
        return ft.Column([
            ft.Text("🎨 Кастомизация темы", size=24, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Настройте цвета приложения под свой вкус:", size=16),
            
            # Палитра цветов
            ft.Text("Цветовая палитра:", size=18, weight=ft.FontWeight.W_500),
            ft.ResponsiveRow([
                self.create_color_picker("primary", "Основной цвет"),
                self.create_color_picker("success", "Цель выполнена"), 
                self.create_color_picker("warning", "Цель просрочена"),
                self.create_color_picker("danger", "День пропущен"),
            ]),
            
            ft.Divider(),
            ft.Text("Предпросмотр темы:", size=18, weight=ft.FontWeight.W_500),
            self.create_theme_preview(),
        ])
    
    def create_color_picker(self, color_key, label):
        """Создание пикера цвета"""
        return ft.Column([
            ft.Text(label),
            ft.Container(
                width=60,
                height=60,
                border_radius=10,
                bgcolor=self.theme_manager.colors[color_key],
                on_click=lambda e, key=color_key: self.change_color(key)
            )
        ])
    
    def create_theme_preview(self):
        """Создание превью темы"""
        return ft.Container(
            content=ft.Column([
                ft.Text("Заголовок", size=20, weight=ft.FontWeight.BOLD),
                ft.Text("Обычный текст"),
                ft.FilledButton("Кнопка"),
                ft.Container(
                    content=ft.Text("Карточка дня"),
                    bgcolor=self.theme_manager.colors["surface"],
                    padding=10,
                    border_radius=10
                )
            ]),
            bgcolor=self.theme_manager.colors["background"],
            padding=20,
            border_radius=15
        )
    
    def change_color(self, color_key):
        """Изменение цвета темы"""
        # Реализация выбора цвета
        pass
    
    def toggle_theme(self, page: ft.Page):
        """Переключение темы"""
        self.theme_manager.toggle_theme()
        page.theme_mode = self.theme_manager.current_theme
        page.update()
    
    def open_debug_panel(self, e):
        """Панель отладки для VSCode"""
        debug_info = {
            "Текущая тема": self.theme_manager.current_theme.value,
            "База данных": "Подключена" if self.db_manager else "Ошибка",
            "Количество целей": len(self.db_manager.get_all_goals()),
            "Версия Flet": "0.10.0"
        }
        
        content = ft.Column([
            ft.Text("🐛 Панель отладки VSCode", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            *[ft.Text(f"{key}: {value}") for key, value in debug_info.items()],
            ft.FilledButton("Экспорт логов", on_click=self.export_logs)
        ])
        
        self.show_dialog("Отладка", content)
    
    def export_logs(self, e):
        """Экспорт логов для отладки"""
        logger.info("Экспорт логов выполнен")
        # Реализация экспорта логов
    
    def show_vscode_settings(self, e):
        """Показать настройки VSCode"""
        content = ft.Column([
            ft.Text("⚙️ Рекомендуемые настройки VSCode", size=18, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text("Для лучшей разработки установите:"),
            ft.ListTile(
                leading=ft.Icon(ft.icons.EXTENSION),
                title=ft.Text("Python Extension"),
                subtitle=ft.Text("Обязательно для работы с Python")
            ),
            ft.ListTile(
                leading=ft.Icon(ft.icons.COLOR_LENS),
                title=ft.Text("Python Docstring Generator"),
                subtitle=ft.Text("Для автоматической документации")
            ),
            ft.ListTile(
                leading=ft.Icon(ft.icons.BUG_REPORT),
                title=ft.Text("Python Test Explorer"),
                subtitle=ft.Text("Для запуска тестов")
            ),
        ])
        
        self.show_dialog("Настройки VSCode", content)
    
    def show_dialog(self, title, content):
        """Показать диалоговое окно"""
        dialog = ft.AlertDialog(
            title=ft.Text(title),
            content=content,
            actions=[ft.TextButton("Закрыть", on_click=lambda e: self.close_dialog(dialog))]
        )
        self.current_page.dialog = dialog
        dialog.open = True
        self.current_page.update()
    
    def close_dialog(self, dialog):
        """Закрыть диалог"""
        dialog.open = False
        self.current_page.update()
    
    def load_initial_data(self):
        """Загрузка начальных данных"""
        logger.info("Загрузка начальных данных...")
        # Загрузка данных из БД
    
    def export_data(self, e):
        """Экспорт данных"""
        logger.info("Экспорт данных...")
    
    def import_data(self, e):
        """Импорт данных"""
        logger.info("Импорт данных...")

def main():
    """Главная функция запуска"""
    print("🚀 Запуск Smart Goal Calendar из VSCode...")
    print("📁 Текущая рабочая директория настроена для VSCode")
    
    app = SmartGoalCalendarApp()
    ft.app(
        target=app.main,
        assets_dir="assets"
    )

if __name__ == "__main__":
    main()