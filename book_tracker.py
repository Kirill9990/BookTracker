import json
import os
from tkinter import *
from tkinter import ttk, messagebox

DATA_FILE = "books.json"

class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker - Трекер прочитанных книг")
        self.root.geometry("800x550")
        self.root.resizable(False, False)

        # Данные
        self.books = []
        self.load_data()

        # Создание интерфейса
        self.create_widgets()
        self.update_book_list()

    # ------------------- Ввод данных -------------------
    def create_widgets(self):
        # Рамка для ввода
        input_frame = LabelFrame(self.root, text="Информация о книге", font=("Arial", 12, "bold"), padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=10)

        labels = ["Название:", "Автор:", "Жанр:", "Страницы:"]
        self.entries = {}

        for i, label in enumerate(labels):
            Label(input_frame, text=label, font=("Arial", 10)).grid(row=i, column=0, sticky="w", pady=5)
            entry = Entry(input_frame, width=40, font=("Arial", 10))
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.entries[label[:-1]] = entry  # убираем двоеточие

        # Кнопка добавления
        self.btn_add = Button(input_frame, text="➕ Добавить книгу", command=self.add_book,
                              bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.btn_add.grid(row=4, column=0, columnspan=2, pady=10)

        # ------------------- Фильтрация -------------------
        filter_frame = LabelFrame(self.root, text="Фильтрация", font=("Arial", 12, "bold"), padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        Label(filter_frame, text="Жанр:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        self.genre_filter = Entry(filter_frame, width=20, font=("Arial", 10))
        self.genre_filter.grid(row=0, column=1, padx=5, pady=5)

        Label(filter_frame, text="Страниц >", font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=5)
        self.pages_filter = Entry(filter_frame, width=10, font=("Arial", 10))
        self.pages_filter.grid(row=0, column=3, padx=5, pady=5)

        self.btn_filter = Button(filter_frame, text="🔍 Применить фильтр", command=self.apply_filter,
                                 bg="#2196F3", fg="white", font=("Arial", 9, "bold"))
        self.btn_filter.grid(row=0, column=4, padx=10, pady=5)

        self.btn_reset = Button(filter_frame, text="❌ Сбросить фильтр", command=self.reset_filter,
                                bg="#FF9800", fg="white", font=("Arial", 9, "bold"))
        self.btn_reset.grid(row=0, column=5, padx=10, pady=5)

        # ------------------- Таблица книг -------------------
        columns = ("Название", "Автор", "Жанр", "Страницы")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=12)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=180, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        # Кнопка удаления
        self.btn_delete = Button(self.root, text="🗑 Удалить выбранную книгу", command=self.delete_book,
                                 bg="#f44336", fg="white", font=("Arial", 10, "bold"))
        self.btn_delete.pack(pady=5)

    # ------------------- Добавление книги -------------------
    def add_book(self):
        title = self.entries["Название"].get().strip()
        author = self.entries["Автор"].get().strip()
        genre = self.entries["Жанр"].get().strip()
        pages = self.entries["Страницы"].get().strip()

        # Проверка на пустые поля
        if not title or not author or not genre or not pages:
            messagebox.showwarning("Ошибка", "Все поля должны быть заполнены!")
            return

        # Проверка, что страницы — число
        if not pages.isdigit():
            messagebox.showerror("Ошибка", "Количество страниц должно быть целым числом!")
            return

        pages = int(pages)

        # Добавление книги
        new_book = {
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages
        }
        self.books.append(new_book)
        self.save_data()
        self.clear_entries()
        self.update_book_list()
        messagebox.showinfo("Успех", f"Книга \"{title}\" добавлена!")

    # ------------------- Отображение списка -------------------
    def update_book_list(self, filtered_books=None):
        # Очищаем таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)

        books_to_show = filtered_books if filtered_books is not None else self.books

        for book in books_to_show:
            self.tree.insert("", END, values=(book["title"], book["author"], book["genre"], book["pages"]))

    # ------------------- Фильтрация -------------------
    def apply_filter(self):
        genre = self.genre_filter.get().strip().lower()
        pages_str = self.pages_filter.get().strip()

        filtered = self.books[:]

        if genre:
            filtered = [b for b in filtered if genre in b["genre"].lower()]

        if pages_str:
            if pages_str.isdigit():
                pages_min = int(pages_str)
                filtered = [b for b in filtered if b["pages"] > pages_min]
            else:
                messagebox.showerror("Ошибка", "В поле 'Страниц >' должно быть число!")
                return

        self.update_book_list(filtered)

    def reset_filter(self):
        self.genre_filter.delete(0, END)
        self.pages_filter.delete(0, END)
        self.update_book_list()

    # ------------------- Удаление книги -------------------
    def delete_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите книгу для удаления!")
            return

        # Получаем название книги
        item = self.tree.item(selected[0])
        title = item["values"][0]

        # Удаляем из списка
        self.books = [b for b in self.books if b["title"] != title]
        self.save_data()
        self.update_book_list()
        messagebox.showinfo("Удалено", f"Книга \"{title}\" удалена!")

    # ------------------- Работа с JSON -------------------
    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.books, f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные:\n{e}")

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.books = json.load(f)
            except:
                self.books = []
        else:
            self.books = []

    def clear_entries(self):
        for entry in self.entries.values():
            entry.delete(0, END)

# ------------------- Запуск -------------------
if __name__ == "__main__":
    root = Tk()
    app = BookTracker(root)
    root.mainloop()