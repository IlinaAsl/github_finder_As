import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os

class GitHubUserFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
       
        self.favorites_file = "favorites.json"
        self.favorites = self.load_favorites()
       
        self.create_widgets()
        self.display_favorites()
   
    def create_widgets(self):
        search_frame = ttk.Frame(self.root, padding="10")
        search_frame.pack(fill=tk.X)
       
        ttk.Label(search_frame, text="Поиск пользователя GitHub:").pack(side=tk.LEFT)
       
        self.search_entry = ttk.Entry(search_frame, width=40)
        self.search_entry.pack(side=tk.LEFT, padx=10)
        self.search_entry.bind("<Return>", lambda e: self.search_user())
       
        self.search_button = ttk.Button(search_frame, text="Найти", command=self.search_user)
        self.search_button.pack(side=tk.LEFT)
       
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        self.results_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.results_frame, text="Результаты поиска")
       
        self.favorites_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.favorites_frame, text="Избранное")
       
        self.create_results_table()
        self.create_favorites_table()
       
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
   
    def create_results_table(self):
        columns = ("login", "id", "url", "action")
        self.results_tree = ttk.Treeview(self.results_frame, columns=columns, show="headings")
       
        self.results_tree.heading("login", text="Логин")
        self.results_tree.heading("id", text="ID")
        self.results_tree.heading("url", text="URL профиля")
        self.results_tree.heading("action", text="Действие")
       
        self.results_tree.column("login", width=150)
        self.results_tree.column("id", width=80)
        self.results_tree.column("url", width=350)
        self.results_tree.column("action", width=100)
       
        scrollbar = ttk.Scrollbar(self.results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=scrollbar.set)
       
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
       
        self.results_tree.bind("<ButtonRelease-1>", self.on_results_click)
   
    def create_favorites_table(self):
        columns = ("login", "name", "public_repos", "followers", "action")
        self.favorites_tree = ttk.Treeview(self.favorites_frame, columns=columns, show="headings")
       
        self.favorites_tree.heading("login", text="Логин")
        self.favorites_tree.heading("name", text="Имя")
        self.favorites_tree.heading("public_repos", text="Репозитории")
        self.favorites_tree.heading("followers", text="Подписчики")
        self.favorites_tree.heading("action", text="Действие")
       
        self.favorites_tree.column("login", width=150)
        self.favorites_tree.column("name", width=200)
        self.favorites_tree.column("public_repos", width=100)
        self.favorites_tree.column("followers", width=100)
        self.favorites_tree.column("action", width=100)
       
        scrollbar = ttk.Scrollbar(self.favorites_frame, orient=tk.VERTICAL, command=self.favorites_tree.yview)
        self.favorites_tree.configure(yscrollcommand=scrollbar.set)
       
        self.favorites_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
       
        self.favorites_tree.bind("<ButtonRelease-1>", self.on_favorites_click)
   
    def search_user(self):
        username = self.search_entry.get().strip()
       
        if not username:
            messagebox.showwarning("Предупреждение", "Поле поиска не может быть пустым!")
            self.status_var.set("Ошибка: поле поиска пустое")
            return
       
        self.status_var.set(f"Поиск пользователя: {username}...")
       
        try:
            response = requests.get(f"https://api.github.com/users/{username}")
           
            if response.status_code == 200:
                user_data = response.json()
                self.display_results([user_data])
                self.status_var.set(f"Найден пользователь: {username}")
            elif response.status_code == 404:
                messagebox.showinfo("Не найдено", f"Пользователь '{username}' не найден на GitHub")
                self.status_var.set(f"Пользователь {username} не найден")
            else:
                messagebox.showerror("Ошибка", f"Ошибка API: код {response.status_code}")
                self.status_var.set("Ошибка при поиске")
               
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка соединения", f"Не удалось подключиться к GitHub API\n{e}")
            self.status_var.set("Ошибка соединения")
   
    def display_results(self, users):
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
       
        for user in users:
            login = user.get("login", "N/A")
            user_id = user.get("id", "N/A")
            url = user.get("html_url", "N/A")
           
            action = "Удалить из изб." if login in self.favorites else "В избранное"
           
            self.results_tree.insert("", tk.END, values=(login, user_id, url, action), tags=(login,))
   
    def display_favorites(self):
        for item in self.favorites_tree.get_children():
            self.favorites_tree.delete(item)
       
        for login, user_data in self.favorites.items():
            name = user_data.get("name", "Не указано")
            public_repos = user_data.get("public_repos", 0)
            followers = user_data.get("followers", 0)
           
            self.favorites_tree.insert("", tk.END, values=(login, name, public_repos, followers, "Удалить"), tags=(login,))
   
    def on_results_click(self, event):
        region = self.results_tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.results_tree.identify_column(event.x)
            if column == "#4":
                item = self.results_tree.selection()[0] if self.results_tree.selection() else None
                if item:
                    values = self.results_tree.item(item, "values")
                    login = values[0]
                    action = values[3]
                   
                    if action == "В избранное":
                        self.add_to_favorites(login)
                    elif action == "Удалить из изб.":
                        self.remove_from_favorites(login)
   
    def on_favorites_click(self, event):
        region = self.favorites_tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.favorites_tree.identify_column(event.x)
            if column == "#5":
                item = self.favorites_tree.selection()[0] if self.favorites_tree.selection() else None
                if item:
                    values = self.favorites_tree.item(item, "values")
                    login = values[0]
                    self.remove_from_favorites(login)
   
    def add_to_favorites(self, login):
        try:
            response = requests.get(f"https://api.github.com/users/{login}")
            if response.status_code == 200:
                user_data = response.json()
                self.favorites[login] = user_data
                self.save_favorites()
                self.display_favorites()
                self.display_results([user_data])
                self.status_var.set(f"Пользователь {login} добавлен в избранное")
            else:
                messagebox.showerror("Ошибка", f"Не удалось получить данные пользователя {login}")
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка", f"Ошибка подключения: {e}")
   
    def remove_from_favorites(self, login):
        if login in self.favorites:
            del self.favorites[login]
            self.save_favorites()
            self.display_favorites()
           
            current_tab = self.notebook.index(self.notebook.select())
            if current_tab == 0:
                self.search_user()
           
            self.status_var.set(f"Пользователь {login} удалён из избранного")
   
    def load_favorites(self):
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {}
        return {}
   
    def save_favorites(self):
        with open(self.favorites_file, "w", encoding="utf-8") as f:
            json.dump(self.favorites, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()