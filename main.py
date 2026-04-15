import tkinter as tk
from tkinter import messagebox, font, filedialog
import os
import json
import hashlib
from datetime import datetime

# --- Цветовая схема (Белая тема) ---
COLORS = {
    'bg_main': '#ffffff',
    'bg_sidebar': '#f5f5f5',
    'bg_input': '#f0f0f0',
    'fg_text': '#333333',
    'accent_green': '#2ecc71',
    'accent_red': '#e74c3c',
    'accent_blue': '#3498db',
    'accent_purple': '#9b59b6',
    'accent_orange': '#f39c12',
    'border': '#e0e0e0',
}


class HoverButton(tk.Button):
    def __init__(self, master, **kw):
        self.default_bg = kw.get('bg', COLORS['bg_input'])
        self.hover_bg = kw.get('activebackground', COLORS['accent_blue'])
        self.default_fg = kw.get('fg', COLORS['fg_text'])
        super().__init__(master, **kw)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, e):
        self.config(bg=self.hover_bg, fg='white')

    def on_leave(self, e):
        self.config(bg=self.default_bg, fg=self.default_fg)


class NotesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Заметки Pro 🔐")
        self.root.geometry("900x650")
        self.root.configure(bg=COLORS['bg_main'])
        self.root.minsize(700, 550)

        self.current_user = None
        self.notes_list = []
        self.current_index = None
        self.db_file = "users_database.json"
        self.current_mode = "login"
        self.search_results = []  # Для хранения результатов поиска

        self.font_title = font.Font(family="Segoe UI", size=14, weight="bold")
        self.font_text = font.Font(family="Consolas", size=12)
        self.font_list = font.Font(family="Segoe UI", size=11)

        self.setup_login_screen()
        self.setup_main_screen()

        self.main_frame.pack_forget()
        self.refresh_user_list()

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def load_database(self):
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_database(self, data):
        try:
            with open(self.db_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

    def setup_login_screen(self):
        self.login_frame = tk.Frame(self.root, bg=COLORS['bg_main'])
        self.login_frame.pack(fill=tk.BOTH, expand=True)

        lbl_title = tk.Label(self.login_frame, text="🔐 Заметки Pro",
                             bg=COLORS['bg_main'], fg=COLORS['fg_text'],
                             font=("Segoe UI", 32, "bold"))
        lbl_title.pack(pady=(40, 10))

        lbl_subtitle = tk.Label(self.login_frame, text="Выберите режим",
                                bg=COLORS['bg_main'], fg='#666666',
                                font=("Segoe UI", 13))
        lbl_subtitle.pack(pady=(0, 30))

        btn_frame = tk.Frame(self.login_frame, bg=COLORS['bg_main'])
        btn_frame.pack(pady=20)

        self.btn_login = HoverButton(btn_frame, text="🔓 ВОЙТИ",
                                     bg=COLORS['accent_blue'], fg='white',
                                     font=("Segoe UI", 16, "bold"),
                                     command=self.show_login_mode,
                                     width=18, height=2)
        self.btn_login.pack(side=tk.LEFT, padx=15)

        self.btn_register = HoverButton(btn_frame, text="📝 РЕГИСТРАЦИЯ",
                                        bg=COLORS['bg_input'], fg=COLORS['fg_text'],
                                        font=("Segoe UI", 16, "bold"),
                                        command=self.show_register_mode,
                                        width=18, height=2)
        self.btn_register.pack(side=tk.LEFT, padx=15)

        sep = tk.Frame(self.login_frame, bg=COLORS['border'], height=2)
        sep.pack(fill=tk.X, padx=150, pady=25)

        self.form_container = tk.Frame(self.login_frame, bg=COLORS['bg_main'])
        self.form_container.pack(pady=10, fill=tk.BOTH, expand=True)

        self.login_form = tk.Frame(self.form_container, bg=COLORS['bg_main'])

        lbl_users = tk.Label(self.login_form, text="👥 Выберите пользователя:",
                             bg=COLORS['bg_main'], fg=COLORS['fg_text'],
                             font=self.font_title)
        lbl_users.pack(pady=(0, 10))

        self.user_listbox = tk.Listbox(self.login_form,
                                       bg=COLORS['bg_sidebar'],
                                       fg=COLORS['fg_text'],
                                       selectbackground=COLORS['accent_blue'],
                                       selectforeground='white',
                                       font=self.font_list,
                                       borderwidth=0,
                                       highlightthickness=2,
                                       highlightbackground=COLORS['border'],
                                       height=6, width=40, justify='center')
        self.user_listbox.pack(pady=10)
        self.user_listbox.bind('<<ListboxSelect>>', self.on_user_select)
        self.user_listbox.bind('<Double-Button-1>', lambda e: self.open_password_window())

        self.btn_enter = HoverButton(self.login_form, text="🔓 Войти",
                                     bg=COLORS['accent_blue'], fg='white',
                                     font=("Segoe UI", 13, "bold"),
                                     command=self.open_password_window,
                                     state=tk.DISABLED)
        self.btn_enter.pack(pady=15, ipadx=30, ipady=8)

        self.register_form = tk.Frame(self.form_container, bg=COLORS['bg_main'])

        lbl_new = tk.Label(self.register_form, text="✨ Новый аккаунт",
                           bg=COLORS['bg_main'], fg=COLORS['fg_text'],
                           font=self.font_title)
        lbl_new.pack(pady=(0, 15))

        lbl_name = tk.Label(self.register_form, text="👤 Имя пользователя:",
                            bg=COLORS['bg_main'], fg=COLORS['fg_text'])
        lbl_name.pack(pady=5)

        self.entry_name = tk.Entry(self.register_form,
                                   bg=COLORS['bg_input'],
                                   fg=COLORS['fg_text'],
                                   font=self.font_title,
                                   justify='center',
                                   borderwidth=0,
                                   highlightthickness=2,
                                   highlightbackground=COLORS['border'],
                                   highlightcolor=COLORS['accent_green'])
        self.entry_name.pack(pady=5, ipadx=20, ipady=10)

        lbl_pass = tk.Label(self.register_form, text="🔑 Пароль (мин. 4 символа):",
                            bg=COLORS['bg_main'], fg=COLORS['fg_text'])
        lbl_pass.pack(pady=(15, 5))

        self.entry_pass = tk.Entry(self.register_form,
                                   bg=COLORS['bg_input'],
                                   fg=COLORS['fg_text'],
                                   font=self.font_title,
                                   justify='center',
                                   borderwidth=0,
                                   highlightthickness=2,
                                   highlightbackground=COLORS['border'],
                                   highlightcolor=COLORS['accent_green'],
                                   show='•')
        self.entry_pass.pack(pady=5, ipadx=20, ipady=10)
        self.entry_pass.bind('<Return>', lambda e: self.register_user())

        self.btn_create = HoverButton(self.register_form, text="➕ Создать аккаунт",
                                      bg=COLORS['accent_green'], fg='white',
                                      font=("Segoe UI", 13, "bold"),
                                      command=self.register_user)
        self.btn_create.pack(pady=15, ipadx=30, ipady=8)

        self.lbl_status = tk.Label(self.login_frame, text="",
                                   bg=COLORS['bg_main'], fg=COLORS['accent_blue'],
                                   font=("Segoe UI", 10))
        self.lbl_status.pack(pady=15)

        self.show_login_mode()

    def setup_main_screen(self):
        self.main_frame = tk.Frame(self.root, bg=COLORS['bg_main'])

        sidebar = tk.Frame(self.main_frame, bg=COLORS['bg_sidebar'], width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        self.lbl_user = tk.Label(sidebar, text="",
                                 bg=COLORS['bg_sidebar'], fg=COLORS['accent_blue'],
                                 font=("Segoe UI", 12, "bold"), pady=15)
        self.lbl_user.pack()

        # ============================================
        # 🔍 ПОИСК ПО ЗАМЕТКАМ
        # ============================================
        search_frame = tk.Frame(sidebar, bg=COLORS['bg_sidebar'])
        search_frame.pack(pady=(0, 10), padx=10, fill=tk.X)

        lbl_search = tk.Label(search_frame, text="🔍 Поиск:",
                              bg=COLORS['bg_sidebar'], fg=COLORS['fg_text'],
                              font=("Segoe UI", 10, "bold"))
        lbl_search.pack(anchor='w', pady=(0, 5))

        self.search_entry = tk.Entry(search_frame,
                                     bg=COLORS['bg_input'],
                                     fg=COLORS['fg_text'],
                                     font=("Segoe UI", 11),
                                     borderwidth=0,
                                     highlightthickness=2,
                                     highlightbackground=COLORS['border'],
                                     highlightcolor=COLORS['accent_orange'])
        self.search_entry.pack(fill=tk.X, ipady=6)
        self.search_entry.bind('<KeyRelease>', self.perform_search)
        self.search_entry.bind('<Escape>', lambda e: self.clear_search())

        btn_clear_search = HoverButton(search_frame, text="✕ Очистить поиск",
                                       bg=COLORS['accent_red'], fg='white',
                                       font=("Segoe UI", 9),
                                       command=self.clear_search)
        btn_clear_search.pack(fill=tk.X, pady=(5, 0))

        btn_new = HoverButton(sidebar, text="+ Новая заметка",
                              bg=COLORS['accent_green'], fg='white',
                              font=("Segoe UI", 10, "bold"), command=self.clear_editor)
        btn_new.pack(pady=(10, 5), padx=10, fill=tk.X)

        btn_export = HoverButton(sidebar, text="📤 Экспорт в Markdown",
                                 bg=COLORS['accent_purple'], fg='white',
                                 font=("Segoe UI", 10, "bold"), command=self.export_note)
        btn_export.pack(pady=(0, 5), padx=10, fill=tk.X)

        btn_export_all = HoverButton(sidebar, text="📦 Экспорт всех заметок",
                                     bg=COLORS['accent_orange'], fg='white',
                                     font=("Segoe UI", 9), command=self.export_all_notes)
        btn_export_all.pack(pady=(0, 5), padx=10, fill=tk.X)

        btn_pass = HoverButton(sidebar, text="🔑 Сменить пароль",
                               bg=COLORS['bg_input'], fg=COLORS['fg_text'],
                               font=("Segoe UI", 9), command=self.change_password)
        btn_pass.pack(pady=(0, 5), padx=10, fill=tk.X)

        btn_logout = HoverButton(sidebar, text="🚪 Выйти",
                                 bg=COLORS['accent_red'], fg='white',
                                 font=("Segoe UI", 9, "bold"), command=self.logout)
        btn_logout.pack(pady=(0, 10), padx=10, fill=tk.X)

        self.notes_listbox = tk.Listbox(sidebar,
                                        bg=COLORS['bg_sidebar'],
                                        fg=COLORS['fg_text'],
                                        selectbackground=COLORS['accent_blue'],
                                        selectforeground='white',
                                        font=self.font_list,
                                        borderwidth=0,
                                        highlightthickness=0)
        self.notes_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        scroll1 = tk.Scrollbar(sidebar, command=self.notes_listbox.yview)
        scroll1.pack(side=tk.RIGHT, fill=tk.Y)
        self.notes_listbox.config(yscrollcommand=scroll1.set)
        self.notes_listbox.bind('<<ListboxSelect>>', self.on_note_select)

        editor = tk.Frame(self.main_frame, bg=COLORS['bg_main'])
        editor.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=30, pady=30)

        lbl_title = tk.Label(editor, text="Заголовок",
                             bg=COLORS['bg_main'], fg=COLORS['fg_text'],
                             font=self.font_title, anchor='w')
        lbl_title.pack(fill=tk.X, pady=(0, 8))

        self.entry_title = tk.Entry(editor,
                                    bg=COLORS['bg_input'],
                                    fg=COLORS['fg_text'],
                                    font=self.font_title,
                                    borderwidth=0,
                                    highlightthickness=2,
                                    highlightbackground=COLORS['border'],
                                    highlightcolor=COLORS['accent_blue'])
        self.entry_title.pack(fill=tk.X, ipady=8)

        lbl_body = tk.Label(editor, text="Текст заметки",
                            bg=COLORS['bg_main'], fg=COLORS['fg_text'],
                            font=("Segoe UI", 10, "bold"), anchor='w')
        lbl_body.pack(fill=tk.X, pady=(25, 8))

        self.text_area = tk.Text(editor,
                                 bg=COLORS['bg_input'],
                                 fg=COLORS['fg_text'],
                                 font=self.font_text,
                                 borderwidth=0,
                                 highlightthickness=0,
                                 padx=20, pady=20)
        self.text_area.pack(fill=tk.BOTH, expand=True)

        scroll2 = tk.Scrollbar(self.text_area, command=self.text_area.yview)
        scroll2.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_area.config(yscrollcommand=scroll2.set)

        btn_frame = tk.Frame(editor, bg=COLORS['bg_main'])
        btn_frame.pack(fill=tk.X, pady=(25, 10))

        btn_save = HoverButton(btn_frame, text="💾 Сохранить",
                               bg=COLORS['accent_blue'], fg='white',
                               font=("Segoe UI", 11, "bold"), command=self.save_note)
        btn_save.pack(side=tk.LEFT, padx=5, ipadx=20, ipady=8)

        btn_export = HoverButton(btn_frame, text="📤 Экспорт MD",
                                 bg=COLORS['accent_purple'], fg='white',
                                 font=("Segoe UI", 11, "bold"), command=self.export_note)
        btn_export.pack(side=tk.LEFT, padx=5, ipadx=20, ipady=8)

        btn_delete = HoverButton(btn_frame, text="🗑️ Удалить",
                                 bg=COLORS['accent_red'], fg='white',
                                 font=("Segoe UI", 11, "bold"), command=self.delete_note)
        btn_delete.pack(side=tk.LEFT, padx=5, ipadx=20, ipady=8)

        self.status_bar = tk.Label(self.main_frame, text="Готов ✓",
                                   bg=COLORS['bg_sidebar'], fg=COLORS['fg_text'],
                                   font=("Segoe UI", 9), anchor='w', padx=15)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ============================================
    # 🔍 ФУНКЦИИ ПОИСКА
    # ============================================
    def perform_search(self, event=None):
        """Поиск по заметкам в реальном времени"""
        query = self.search_entry.get().strip().lower()

        if not query:
            self.show_all_notes()
            return

        self.search_results = []
        self.notes_listbox.delete(0, tk.END)

        for i, note in enumerate(self.notes_list):
            title = note.get('title', '').lower()
            body = note.get('body', '').lower()

            if query in title or query in body:
                self.search_results.append(i)
                display_text = f"🔍 {note['title']}"
                self.notes_listbox.insert(tk.END, display_text)

        count = len(self.search_results)
        if count > 0:
            self.status_bar.config(text=f"🔍 Найдено: {count} заметок")
        else:
            self.status_bar.config(text="🔍 Ничего не найдено")

    def show_all_notes(self):
        """Показать все заметки"""
        self.notes_listbox.delete(0, tk.END)
        for note in self.notes_list:
            self.notes_listbox.insert(tk.END, note['title'])

        count = len(self.notes_list)
        self.status_bar.config(text=f"👤 {self.current_user} | Заметок: {count}")
        self.search_results = []

    def clear_search(self):
        """Очистить поиск"""
        self.search_entry.delete(0, tk.END)
        self.show_all_notes()

    def on_note_select(self, event):
        """Обработка выбора заметки (учитывает поиск)"""
        try:
            sel = self.notes_listbox.curselection()
            if sel:
                list_index = sel[0]

                # Если есть результаты поиска, используем их
                if self.search_results:
                    self.current_index = self.search_results[list_index]
                else:
                    self.current_index = list_index

                note = self.notes_list[self.current_index]
                self.entry_title.delete(0, tk.END)
                self.entry_title.insert(0, note['title'])
                self.text_area.delete("1.0", tk.END)
                self.text_area.insert("1.0", note['body'])
                self.status_bar.config(text=f"Выбрано: {note['title']}")
        except:
            pass

    def show_login_mode(self):
        self.current_mode = "login"
        self.register_form.pack_forget()
        self.login_form.pack(pady=10, fill=tk.BOTH, expand=True)
        self.btn_login.config(bg=COLORS['accent_blue'], fg='white')
        self.btn_register.config(bg=COLORS['bg_input'], fg=COLORS['fg_text'])
        self.refresh_user_list()
        self.lbl_status.config(text="🔓 Выберите пользователя")

    def show_register_mode(self):
        self.current_mode = "register"
        self.login_form.pack_forget()
        self.register_form.pack(pady=10, fill=tk.BOTH, expand=True)
        self.btn_register.config(bg=COLORS['accent_green'], fg='white')
        self.btn_login.config(bg=COLORS['bg_input'], fg=COLORS['fg_text'])
        self.entry_name.focus()
        self.lbl_status.config(text="📝 Заполните форму")

    def refresh_user_list(self):
        self.user_listbox.delete(0, tk.END)
        db = self.load_database()

        if db:
            for username in db.keys():
                count = len(db[username].get('notes', []))
                self.user_listbox.insert(tk.END, f"👤 {username} ({count} заметок)")
            self.lbl_status.config(text=f"🔐 Пользователей: {len(db)}")
        else:
            self.user_listbox.insert(tk.END, "Нет пользователей")
            self.user_listbox.itemconfig(0, fg='#999999')
            self.lbl_status.config(text="Создайте первого!")

    def on_user_select(self, event):
        try:
            if self.user_listbox.curselection():
                self.btn_enter.config(state=tk.NORMAL)
                self.lbl_status.config(text="👆 Нажмите 'Войти' или двойной клик")
        except:
            pass

    def get_selected_username(self):
        try:
            sel = self.user_listbox.curselection()
            if sel:
                text = self.user_listbox.get(sel[0])
                return text.split(" ")[1]
        except:
            pass
        return None

    def open_password_window(self):
        username = self.get_selected_username()
        if not username:
            messagebox.showwarning("Внимание", "Выберите пользователя!")
            return

        pwd_win = tk.Toplevel(self.root)
        pwd_win.title(f"🔐 Вход: {username}")
        pwd_win.geometry("400x280")
        pwd_win.configure(bg=COLORS['bg_main'])
        pwd_win.resizable(False, False)
        pwd_win.transient(self.root)
        pwd_win.grab_set()

        pwd_win.update_idletasks()
        x = (pwd_win.winfo_screenwidth() - 400) // 2
        y = (pwd_win.winfo_screenheight() - 280) // 2
        pwd_win.geometry(f"+{x}+{y}")

        lbl = tk.Label(pwd_win, text=f"👤 {username}",
                       bg=COLORS['bg_main'], fg=COLORS['fg_text'],
                       font=("Segoe UI", 18, "bold"))
        lbl.pack(pady=20)

        lbl_pass = tk.Label(pwd_win, text="🔑 Пароль:",
                            bg=COLORS['bg_main'], fg=COLORS['fg_text'])
        lbl_pass.pack(pady=10)

        entry_pwd = tk.Entry(pwd_win,
                             bg=COLORS['bg_input'],
                             fg=COLORS['fg_text'],
                             font=("Segoe UI", 14),
                             justify='center',
                             borderwidth=0,
                             highlightthickness=2,
                             highlightbackground=COLORS['border'],
                             highlightcolor=COLORS['accent_blue'],
                             show='•',
                             width=25)
        entry_pwd.pack(pady=10, ipady=10)
        entry_pwd.focus()

        lbl_msg = tk.Label(pwd_win, text="",
                           bg=COLORS['bg_main'], fg=COLORS['accent_red'])
        lbl_msg.pack(pady=5)

        def check_password():
            password = entry_pwd.get().strip()
            if not password:
                lbl_msg.config(text="⚠️ Введите пароль!")
                return

            db = self.load_database()
            user_data = db.get(username)

            if not user_data:
                lbl_msg.config(text="❌ Пользователь не найден!")
                return

            stored_hash = user_data.get('password', '')
            input_hash = self.hash_password(password)

            if stored_hash != input_hash:
                lbl_msg.config(text="❌ Неверный пароль!")
                entry_pwd.delete(0, tk.END)
                entry_pwd.focus()
                return

            lbl_msg.config(text="✅ Успех!")
            pwd_win.after(500, pwd_win.destroy)
            self.login_success(username)

        btn_ok = HoverButton(pwd_win, text="🔓 Войти",
                             bg=COLORS['accent_blue'], fg='white',
                             font=("Segoe UI", 12, "bold"), command=check_password)
        btn_ok.pack(pady=15, ipadx=25, ipady=8)

        btn_cancel = HoverButton(pwd_win, text="❌ Отмена",
                                 bg=COLORS['accent_red'], fg='white',
                                 font=("Segoe UI", 12, "bold"), command=pwd_win.destroy)
        btn_cancel.pack(pady=5, ipadx=25, ipady=8)

        entry_pwd.bind('<Return>', lambda e: check_password())

    def login_success(self, username):
        self.current_user = username
        self.lbl_user.config(text=f"🔐 {username}")
        self.load_user_notes()
        self.login_frame.pack_forget()
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        count = len(self.notes_list)
        self.status_bar.config(text=f"👤 {username} | Заметок: {count}")

    def register_user(self):
        name = self.entry_name.get().strip()
        password = self.entry_pass.get().strip()

        if not name:
            messagebox.showwarning("Внимание", "Введите имя!")
            return

        if len(password) < 4:
            messagebox.showwarning("Внимание", "Пароль минимум 4 символа!")
            return

        db = self.load_database()

        if name in db:
            messagebox.showwarning("Внимание", f"Пользователь '{name}' уже есть!")
            return

        db[name] = {'password': self.hash_password(password), 'notes': []}
        self.save_database(db)

        self.entry_name.delete(0, tk.END)
        self.entry_pass.delete(0, tk.END)

        messagebox.showinfo("Успех", f"Аккаунт '{name}' создан!\nПерейдите на 'ВОЙТИ'")
        self.refresh_user_list()
        self.show_login_mode()

    def logout(self):
        self.save_all_notes()
        self.current_user = None
        self.notes_list = []
        self.current_index = None
        self.clear_editor()
        self.notes_listbox.delete(0, tk.END)
        self.search_results = []
        self.main_frame.pack_forget()
        self.login_frame.pack(fill=tk.BOTH, expand=True)
        self.refresh_user_list()
        self.btn_enter.config(state=tk.DISABLED)
        self.lbl_status.config(text="")

    def load_user_notes(self):
        db = self.load_database()
        user_data = db.get(self.current_user, {})
        self.notes_list = user_data.get('notes', [])
        self.notes_listbox.delete(0, tk.END)
        for note in self.notes_list:
            self.notes_listbox.insert(tk.END, note['title'])
        self.search_results = []
        self.search_entry.delete(0, tk.END)

    def save_all_notes(self):
        if not self.current_user:
            return
        db = self.load_database()
        db[self.current_user]['notes'] = self.notes_list
        self.save_database(db)

    def clear_editor(self):
        self.current_index = None
        self.entry_title.delete(0, tk.END)
        self.text_area.delete("1.0", tk.END)
        self.notes_listbox.selection_clear(0, tk.END)
        self.entry_title.focus()
        self.status_bar.config(text="Новая заметка 📝")

    def save_note(self):
        title = self.entry_title.get().strip()
        body = self.text_area.get("1.0", tk.END).strip()

        if not title and not body:
            messagebox.showwarning("Пусто", "Заметка не может быть пустой!")
            return

        if not title:
            title = body.split('\n')[0][:30] + "..."

        note_data = {"title": title, "body": body}

        if self.current_index is not None:
            self.notes_list[self.current_index] = note_data
            if self.search_results:
                self.notes_listbox.delete(self.current_index)
                self.notes_listbox.insert(self.current_index, f"🔍 {title}")
            else:
                self.notes_listbox.delete(self.current_index)
                self.notes_listbox.insert(self.current_index, title)
            self.notes_listbox.selection_set(self.current_index)
            self.status_bar.config(text="Обновлено ✓")
        else:
            self.notes_list.append(note_data)
            self.notes_listbox.insert(tk.END, title)
            self.current_index = len(self.notes_list) - 1
            self.notes_listbox.selection_set(self.current_index)
            self.status_bar.config(text="Создано ✓")

        self.save_all_notes()
        self.refresh_user_list()

    def delete_note(self):
        if self.current_index is None:
            messagebox.showwarning("Внимание", "Выберите заметку!")
            return

        if messagebox.askyesno("Подтверждение", "Удалить заметку?"):
            self.notes_listbox.delete(self.current_index)
            del self.notes_list[self.current_index]
            self.current_index = None
            self.clear_editor()
            self.save_all_notes()
            self.refresh_user_list()
            self.status_bar.config(text="Удалено 🗑️")

    def export_note(self):
        if self.current_index is None:
            messagebox.showwarning("Внимание", "Выберите заметку для экспорта!")
            return

        note = self.notes_list[self.current_index]
        title = note.get('title', 'Без названия')
        body = note.get('body', '')

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        md_content = f"""# {title}

---

**Автор:** {self.current_user}  
**Дата экспорта:** {timestamp}

---

## Содержание

{body}

---

*Экспортировано из Заметки Pro 🔐*
"""

        file_path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown Files", "*.md"), ("All Files", "*.*")],
            initialfile=f"{title}.md",
            title="Экспорт заметки в Markdown"
        )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(md_content)

                self.status_bar.config(text=f"📤 Экспортировано: {os.path.basename(file_path)}")
                messagebox.showinfo("Успех", f"Заметка экспортирована в:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось экспортировать: {e}")

    def export_all_notes(self):
        if not self.notes_list:
            messagebox.showwarning("Внимание", "Нет заметок для экспорта!")
            return

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        md_content = f"""# 📝 Заметки пользователя: {self.current_user}

**Дата экспорта:** {timestamp}  
**Всего заметок:** {len(self.notes_list)}

---

"""
        for i, note in enumerate(self.notes_list, 1):
            title = note.get('title', 'Без названия')
            body = note.get('body', '')
            md_content += f"""## {i}. {title}

{body}

---

"""

        file_path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown Files", "*.md"), ("All Files", "*.*")],
            initialfile=f"{self.current_user}_all_notes.md",
            title="Экспорт всех заметок в Markdown"
        )

        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(md_content)

                self.status_bar.config(text=f"📤 Экспортировано все: {os.path.basename(file_path)}")
                messagebox.showinfo("Успех", f"Все заметки экспортированы в:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось экспортировать: {e}")

    def change_password(self):
        if not self.current_user:
            return

        win = tk.Toplevel(self.root)
        win.title("Сменить пароль")
        win.geometry("350x250")
        win.configure(bg=COLORS['bg_main'])
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        lbl = tk.Label(win, text="🔑 Смена пароля",
                       bg=COLORS['bg_main'], fg=COLORS['fg_text'],
                       font=("Segoe UI", 14, "bold"))
        lbl.pack(pady=15)

        lbl_old = tk.Label(win, text="Старый пароль:",
                           bg=COLORS['bg_main'], fg=COLORS['fg_text'])
        lbl_old.pack(pady=5)
        entry_old = tk.Entry(win, bg=COLORS['bg_input'], fg=COLORS['fg_text'],
                             font=self.font_title, show='•', justify='center')
        entry_old.pack(pady=5, ipadx=20, ipady=8)

        lbl_new = tk.Label(win, text="Новый пароль:",
                           bg=COLORS['bg_main'], fg=COLORS['fg_text'])
        lbl_new.pack(pady=5)
        entry_new = tk.Entry(win, bg=COLORS['bg_input'], fg=COLORS['fg_text'],
                             font=self.font_title, show='•', justify='center')
        entry_new.pack(pady=5, ipadx=20, ipady=8)

        def save():
            old = entry_old.get().strip()
            new = entry_new.get().strip()

            if len(new) < 4:
                messagebox.showwarning("Внимание", "Минимум 4 символа!")
                return

            db = self.load_database()
            stored = db[self.current_user].get('password', '')

            if self.hash_password(old) != stored:
                messagebox.showerror("Ошибка", "Неверный старый пароль!")
                return

            db[self.current_user]['password'] = self.hash_password(new)
            self.save_database(db)
            messagebox.showinfo("Успех", "Пароль изменён!")
            win.destroy()

        btn_ok = HoverButton(win, text="💾 Сохранить",
                             bg=COLORS['accent_green'], fg='white', command=save)
        btn_ok.pack(pady=15, ipadx=20, ipady=8)

        btn_cancel = HoverButton(win, text="❌ Отмена",
                                 bg=COLORS['accent_red'], fg='white', command=win.destroy)
        btn_cancel.pack(pady=5, ipadx=20, ipady=8)


if __name__ == "__main__":
    root = tk.Tk()
    app = NotesApp(root)
    root.mainloop()