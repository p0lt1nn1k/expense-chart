import json
import os
from datetime import datetime
from collections import defaultdict
from typing import List, Optional

try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("⚠️ Matplotlib не установлен. Графики не будут работать.")
    print("   Установите командой: pip install matplotlib")

# ============================================
# МОДЕЛЬ РАСХОДА
# ============================================

class Expense:
    """Класс для хранения одного расхода"""
    
    def __init__(self, amount: float, category: str, date: str, description: str = ""):
        self.amount = amount
        self.category = category
        self.date = date  # формат YYYY-MM-DD
        self.description = description
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        """Преобразовать в словарь для JSON"""
        return {
            'amount': self.amount,
            'category': self.category,
            'date': self.date,
            'description': self.description,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Создать расход из словаря"""
        expense = cls(
            amount=data['amount'],
            category=data['category'],
            date=data['date'],
            description=data.get('description', '')
        )
        expense.created_at = data.get('created_at', datetime.now().isoformat())
        return expense
    
    def __str__(self):
        return f"{self.date} | {self.category} | {self.amount:.2f} руб. | {self.description}"


# ============================================
# КАТЕГОРИИ РАСХОДОВ
# ============================================

class Category:
    """Класс для управления категориями"""
    
    DEFAULT_CATEGORIES = [
        "🍔 Еда", "🚇 Транспорт", "🏠 Жильё", "💡 Коммунальные",
        "📱 Связь", "🎮 Развлечения", "💊 Здоровье", "📚 Образование",
        "👕 Одежда", "🎁 Подарки", "✈️ Путешествия", "📝 Прочее"
    ]
    
    @staticmethod
    def get_all() -> List[str]:
        return Category.DEFAULT_CATEGORIES.copy()
    
    @staticmethod
    def add_category(category: str) -> bool:
        """Добавить новую категорию (сохраняется в отдельном файле)"""
        categories = Category.load_custom_categories()
        if category not in categories and category not in Category.DEFAULT_CATEGORIES:
            categories.append(category)
            Category.save_custom_categories(categories)
            return True
        return False
    
    @staticmethod
    def load_custom_categories() -> List[str]:
        """Загрузить пользовательские категории"""
        if os.path.exists("data/categories.json"):
            try:
                with open("data/categories.json", 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return []
    
    @staticmethod
    def save_custom_categories(categories: List[str]):
        """Сохранить пользовательские категории"""
        os.makedirs("data", exist_ok=True)
        with open("data/categories.json", 'w', encoding='utf-8') as f:
            json.dump(categories, f, indent=2, ensure_ascii=False)
    
    @staticmethod
    def get_all_with_custom() -> List[str]:
        """Получить все категории (стандартные + пользовательские)"""
        return Category.DEFAULT_CATEGORIES + Category.load_custom_categories()


# ============================================
# ХРАНИЛИЩЕ (РАБОТА С JSON)
# ============================================

class ExpenseStorage:
    """Сохранение и загрузка расходов в JSON файл"""
    
    def __init__(self, filename: str = "data/expenses.json"):
        self.filename = filename
        self._ensure_directory()
    
    def _ensure_directory(self):
        """Создать папку для данных, если её нет"""
        directory = os.path.dirname(self.filename)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
    
    def save(self, expenses: List[Expense]) -> bool:
        """Сохранить расходы в JSON файл"""
        try:
            data = [expense.to_dict() for expense in expenses]
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False
    
    def load(self) -> List[Expense]:
        """Загрузить расходы из JSON файла"""
        if not os.path.exists(self.filename):
            return []
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [Expense.from_dict(item) for item in data]
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")
            return []


# ============================================
# СЕРВИС ДЛЯ РАБОТЫ С РАСХОДАМИ
# ============================================

class ExpenseService:
    """Сервис для управления расходами"""
    
    def __init__(self):
        self.storage = ExpenseStorage()
        self.expenses = self.storage.load()
    
    def save(self):
        """Сохранить расходы"""
        self.storage.save(self.expenses)
    
    def add_expense(self, amount: float, category: str, date: str, description: str = "") -> bool:
        """Добавить расход (с валидацией)"""
        # Валидация суммы
        if amount <= 0:
            print("❌ Сумма должна быть положительной!")
            return False
        
        # Валидация даты
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            print("❌ Неверный формат даты! Используйте ГГГГ-ММ-ДД (например, 2024-12-31)")
            return False
        
        expense = Expense(amount, category, date, description)
        self.expenses.append(expense)
        self.save()
        return True
    
    def delete_expense(self, index: int) -> bool:
        """Удалить расход по индексу"""
        if 0 <= index < len(self.expenses):
            del self.expenses[index]
            self.save()
            return True
        return False
    
    def get_all_expenses(self) -> List[Expense]:
        """Получить все расходы"""
        return self.expenses
    
    def get_expenses_count(self) -> int:
        """Получить количество расходов"""
        return len(self.expenses)
    
    def filter_by_category(self, category: str) -> List[Expense]:
        """Фильтрация по категории"""
        return [e for e in self.expenses if e.category == category]
    
    def filter_by_date_range(self, start_date: str, end_date: str) -> List[Expense]:
        """Фильтрация по диапазону дат"""
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            
            filtered = []
            for expense in self.expenses:
                expense_date = datetime.strptime(expense.date, "%Y-%m-%d")
                if start <= expense_date <= end:
                    filtered.append(expense)
            return filtered
        except ValueError:
            print("❌ Неверный формат даты!")
            return []
    
    def get_total_by_period(self, start_date: str, end_date: str) -> float:
        """Подсчитать сумму расходов за период"""
        filtered = self.filter_by_date_range(start_date, end_date)
        return sum(e.amount for e in filtered)
    
    def get_total_by_category(self) -> dict:
        """Получить суммы по категориям (для графика)"""
        totals = defaultdict(float)
        for expense in self.expenses:
            totals[expense.category] += expense.amount
        return dict(totals)
    
    def get_monthly_total(self, year: int, month: int) -> float:
        """Получить сумму расходов за конкретный месяц"""
        total = 0
        for expense in self.expenses:
            try:
                expense_date = datetime.strptime(expense.date, "%Y-%m-%d")
                if expense_date.year == year and expense_date.month == month:
                    total += expense.amount
            except:
                pass
        return total
    
    def get_statistics(self) -> dict:
        """Получить статистику"""
        if not self.expenses:
            return {
                'total_expenses': 0,
                'total_amount': 0,
                'average_amount': 0,
                'max_amount': 0,
                'min_amount': 0,
                'top_category': None
            }
        
        amounts = [e.amount for e in self.expenses]
        category_totals = self.get_total_by_category()
        
        top_category = max(category_totals.items(), key=lambda x: x[1]) if category_totals else (None, 0)
        
        return {
            'total_expenses': len(self.expenses),
            'total_amount': sum(amounts),
            'average_amount': sum(amounts) / len(amounts),
            'max_amount': max(amounts),
            'min_amount': min(amounts),
            'top_category': top_category[0],
            'top_category_amount': top_category[1]
        }


# ============================================
# ПОСТРОИТЕЛЬ ГРАФИКОВ
# ============================================

class ChartBuilder:
    """Класс для построения графиков расходов"""
    
    @staticmethod
    def show_pie_chart(category_totals: dict, title: str = "Расходы по категориям"):
        """Показать круговую диаграмму расходов по категориям"""
        if not MATPLOTLIB_AVAILABLE:
            print("❌ Matplotlib не установлен. Графики недоступны.")
            print("   Установите: pip install matplotlib")
            return
        
        if not category_totals:
            print("❌ Нет данных для построения графика!")
            return
        
        # Убираем категории с нулевыми суммами
        filtered = {k: v for k, v in category_totals.items() if v > 0}
        
        if not filtered:
            print("❌ Нет положительных сумм для отображения!")
            return
        
        labels = list(filtered.keys())
        sizes = list(filtered.values())
        
        plt.figure(figsize=(10, 8))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        plt.title(title)
        plt.axis('equal')
        plt.show()
    
    @staticmethod
    def show_bar_chart(category_totals: dict, title: str = "Расходы по категориям (руб.)"):
        """Показать столбчатую диаграмму расходов по категориям"""
        if not MATPLOTLIB_AVAILABLE:
            print("❌ Matplotlib не установлен. Графики недоступны.")
            print("   Установите: pip install matplotlib")
            return
        
        if not category_totals:
            print("❌ Нет данных для построения графика!")
            return
        
        # Сортируем по сумме
        sorted_items = sorted(category_totals.items(), key=lambda x: x[1], reverse=True)
        categories = [item[0] for item in sorted_items]
        amounts = [item[1] for item in sorted_items]
        
        plt.figure(figsize=(12, 6))
        bars = plt.bar(categories, amounts, color='skyblue', edgecolor='navy')
        
        # Добавляем значения на столбцы
        for bar, amount in zip(bars, amounts):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                     f'{amount:.0f}', ha='center', va='bottom', fontsize=9)
        
        plt.xlabel('Категории')
        plt.ylabel('Сумма (руб.)')
        plt.title(title)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.show()


# ============================================
# ГЛАВНОЕ ПРИЛОЖЕНИЕ
# ============================================

class ExpenseChartApp:
    """Главное приложение - учёт расходов с графиками"""
    
    def __init__(self):
        self.service = ExpenseService()
    
    def clear_screen(self):
        """Очистить экран консоли"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_menu(self):
        """Показать главное меню"""
        print("\n" + "=" * 55)
        print("        📊 EXPENSE CHART - УЧЁТ РАСХОДОВ")
        print("=" * 55)
        print("1. ➕ Добавить расход")
        print("2. 📋 Список всех расходов")
        print("3. 🗑️ Удалить расход")
        print("4. 🔍 Фильтрация расходов")
        print("5. 📈 Подсчёт суммы за период")
        print("6. 📊 Статистика расходов")
        print("7. 🎨 Показать график (круговая диаграмма)")
        print("8. 📊 Показать график (столбчатая диаграмма)")
        print("9. 🏷️ Управление категориями")
        print("10. 💾 Сохранить и выйти")
        print("=" * 55)
    
    def add_expense(self):
        """Добавить новый расход"""
        print("\n--- ДОБАВЛЕНИЕ РАСХОДА ---")
        
        # Ввод суммы
        try:
            amount = float(input("Сумма (руб.): ").strip())
            if amount <= 0:
                print("❌ Сумма должна быть положительной!")
                return
        except ValueError:
            print("❌ Введите число!")
            return
        
        # Выбор категории
        categories = Category.get_all_with_custom()
        print("\nДоступные категории:")
        for i, cat in enumerate(categories, 1):
            print(f"   {i}. {cat}")
        print(f"   {len(categories) + 1}. ➕ Создать новую категорию")
        
        try:
            cat_choice = int(input("\nВыберите категорию (номер): ").strip())
            if 1 <= cat_choice <= len(categories):
                category = categories[cat_choice - 1]
            elif cat_choice == len(categories) + 1:
                new_cat = input("Название новой категории: ").strip()
                if new_cat:
                    Category.add_category(new_cat)
                    category = new_cat
                else:
                    print("❌ Название не может быть пустым!")
                    return
            else:
                print("❌ Неверный выбор!")
                return
        except ValueError:
            print("❌ Введите номер!")
            return
        
        # Ввод даты
        date = input("Дата (ГГГГ-ММ-ДД): ").strip()
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            print("❌ Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return
        
        # Ввод описания
        description = input("Описание (необязательно): ").strip()
        
        if self.service.add_expense(amount, category, date, description):
            print(f"✅ Расход {amount:.2f} руб. добавлен!")
        else:
            print("❌ Ошибка при добавлении расхода!")
    
    def show_all_expenses(self):
        """Показать все расходы"""
        expenses = self.service.get_all_expenses()
        
        if not expenses:
            print("\n📭 Нет добавленных расходов.")
            return
        
        print("\n" + "=" * 65)
        print("                     📋 ВСЕ РАСХОДЫ")
        print("=" * 65)
        print(f"{'№':<4} {'Дата':<12} {'Категория':<18} {'Сумма':<12} {'Описание'}")
        print("-" * 65)
        
        for i, expense in enumerate(expenses, 1):
            print(f"{i:<4} {expense.date:<12} {expense.category:<18} {expense.amount:<12.2f} {expense.description}")
        
        print("=" * 65)
        total = sum(e.amount for e in expenses)
        print(f"📊 ИТОГО: {total:.2f} руб.")
        print("=" * 65)
    
    def delete_expense(self):
        """Удалить расход"""
        expenses = self.service.get_all_expenses()
        
        if not expenses:
            print("\n❌ Нет расходов для удаления!")
            return
        
        self.show_all_expenses()
        
        try:
            index = int(input("\nВведите номер расхода для удаления: ").strip()) - 1
            if self.service.delete_expense(index):
                print("✅ Расход удалён!")
            else:
                print("❌ Неверный номер!")
        except ValueError:
            print("❌ Введите число!")
    
    def filter_expenses(self):
        """Фильтрация расходов"""
        print("\n--- ФИЛЬТРАЦИЯ РАСХОДОВ ---")
        print("1. По категории")
        print("2. По диапазону дат")
        
        choice = input("Выберите (1-2): ").strip()
        
        if choice == '1':
            categories = Category.get_all_with_custom()
            print("\nКатегории:")
            for i, cat in enumerate(categories, 1):
                print(f"   {i}. {cat}")
            
            try:
                cat_choice = int(input("Выберите категорию: ").strip())
                if 1 <= cat_choice <= len(categories):
                    category = categories[cat_choice - 1]
                    filtered = self.service.filter_by_category(category)
                    
                    print(f"\n📋 Расходы по категории '{category}':")
                    if filtered:
                        for e in filtered:
                            print(f"   {e.date} | {e.amount:.2f} руб. | {e.description}")
                        total = sum(e.amount for e in filtered)
                        print(f"\n📊 Итого: {total:.2f} руб.")
                    else:
                        print("   Нет расходов в этой категории.")
                else:
                    print("❌ Неверный выбор!")
            except ValueError:
                print("❌ Введите число!")
        
        elif choice == '2':
            start = input("Начальная дата (ГГГГ-ММ-ДД): ").strip()
            end = input("Конечная дата (ГГГГ-ММ-ДД): ").strip()
            
            filtered = self.service.filter_by_date_range(start, end)
            
            print(f"\n📋 Расходы за период {start} - {end}:")
            if filtered:
                for e in filtered:
                    print(f"   {e.date} | {e.category} | {e.amount:.2f} руб. | {e.description}")
                total = sum(e.amount for e in filtered)
                print(f"\n📊 Итого: {total:.2f} руб.")
            else:
                print("   Нет расходов за этот период.")
        else:
            print("❌ Неверный выбор!")
    
    def show_period_total(self):
        """Подсчёт суммы за период"""
        print("\n--- ПОДСЧЁТ СУММЫ ЗА ПЕРИОД ---")
        
        start = input("Начальная дата (ГГГГ-ММ-ДД): ").strip()
        end = input("Конечная дата (ГГГГ-ММ-ДД): ").strip()
        
        total = self.service.get_total_by_period(start, end)
        print(f"\n📊 Сумма расходов за период {start} - {end}: {total:.2f} руб.")
    
    def show_statistics(self):
        """Показать статистику"""
        stats = self.service.get_statistics()
        
        print("\n" + "=" * 50)
        print("              📊 СТАТИСТИКА РАСХОДОВ")
        print("=" * 50)
        print(f"   Количество расходов:    {stats['total_expenses']}")
        print(f"   Общая сумма:            {stats['total_amount']:.2f} руб.")
        print(f"   Средний чек:            {stats['average_amount']:.2f} руб.")
        print(f"   Максимальный расход:    {stats['max_amount']:.2f} руб.")
        print(f"   Минимальный расход:     {stats['min_amount']:.2f} руб.")
        if stats['top_category']:
            print(f"   Самая затратная категория: {stats['top_category']} ({stats['top_category_amount']:.2f} руб.)")
        print("=" * 50)
    
    def show_pie_chart(self):
        """Показать круговую диаграмму"""
        category_totals = self.service.get_total_by_category()
        ChartBuilder.show_pie_chart(category_totals)
    
    def show_bar_chart(self):
        """Показать столбчатую диаграмму"""
        category_totals = self.service.get_total_by_category()
        ChartBuilder.show_bar_chart(category_totals)
    
    def manage_categories(self):
        """Управление категориями"""
        while True:
            print("\n--- УПРАВЛЕНИЕ КАТЕГОРИЯМИ ---")
            print("1. Список всех категорий")
            print("2. Добавить новую категорию")
            print("3. Назад")
            
            choice = input("Выберите (1-3): ").strip()
            
            if choice == '1':
                categories = Category.get_all_with_custom()
                print("\n📋 Все категории:")
                for i, cat in enumerate(categories, 1):
                    print(f"   {i}. {cat}")
            elif choice == '2':
                new_cat = input("Название новой категории: ").strip()
                if new_cat:
                    if Category.add_category(new_cat):
                        print(f"✅ Категория '{new_cat}' добавлена!")
                    else:
                        print(f"❌ Категория '{new_cat}' уже существует!")
                else:
                    print("❌ Название не может быть пустым!")
            elif choice == '3':
                break
            else:
                print("❌ Неверный выбор!")
    
    def run(self):
        """Запуск приложения"""
        self.clear_screen()
        print("🚀 Добро пожаловать в Expense Chart - Учёт расходов!")
        
        if not MATPLOTLIB_AVAILABLE:
            print("\n⚠️ ВНИМАНИЕ: Matplotlib не установлен!")
            print("   Графики не будут работать.")
            print("   Установите командой: pip install matplotlib\n")
        
        while True:
            self.print_menu()
            choice = input("\nВыберите действие (1-10): ").strip()
            
            if choice == '1':
                self.add_expense()
            elif choice == '2':
                self.show_all_expenses()
            elif choice == '3':
                self.delete_expense()
            elif choice == '4':
                self.filter_expenses()
            elif choice == '5':
                self.show_period_total()
            elif choice == '6':
                self.show_statistics()
            elif choice == '7':
                self.show_pie_chart()
            elif choice == '8':
                self.show_bar_chart()
            elif choice == '9':
                self.manage_categories()
            elif choice == '10':
                self.service.save()
                print("\n💾 Данные сохранены!")
                print("👋 До свидания!")
                break
            else:
                print("❌ Неверный выбор! Попробуйте снова.")


# ============================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================

if __name__ == "__main__":
    app = ExpenseChartApp()
    app.run()