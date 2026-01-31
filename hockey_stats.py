import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import json
import csv
from datetime import datetime
import os
from tkinter.font import Font


class NHLStatsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NHL Match Statistics Tracker Pro")
        self.root.geometry("1600x1200+500+100")
        self.root.configure(bg="#1e3a5f")

        # Иконка приложения
        try:
            self.root.iconbitmap("nhl_icon.ico")
        except:
            pass

        # NHL цветовая схема с градиентами
        self.nhl_primary = "#1e3a5f"  # Основной синий NHL
        self.nhl_primary_light = "#2a4a7a"
        self.nhl_accent = "#c8102e"  # Акцентный красный NHL
        self.nhl_accent_light = "#e02040"
        self.nhl_secondary = "#0066b3"  # Вторичный синий
        self.bg_color = "#f0f4f8"  # Светлый фон с легким синим оттенком
        self.text_color = "#1a1a1a"  # Цвет текста
        self.header_color = "#2c3e50"  # Цвет заголовков
        self.success_color = "#27ae60"  # Зеленый для успешных действий
        self.warning_color = "#f39c12"  # Оранжевый для предупреждений
        self.card_bg = "white"  # Фон карточек
        self.mono_font = ("Consolas", 10)  # Моноширинный шрифт для статистики

        # Современные шрифты
        self.title_font = ("Segoe UI", 16, "bold")
        self.header_font = ("Segoe UI", 12, "bold")
        self.normal_font = ("Segoe UI", 10)
        self.small_font = ("Segoe UI", 9)

        # Инициализация данных
        self.matches = []
        self.current_edit_match_index = None
        self.team_stats_vars = {"away": {}, "home": {}}

        # Команды
        self.teams = [
            "Anaheim Ducks", "Utah Mammoth", "Boston Bruins", "Buffalo Sabres",
            "Calgary Flames", "Carolina Hurricanes", "Chicago Blackhawks",
            "Colorado Avalanche", "Columbus Blue Jackets", "Dallas Stars",
            "Detroit Red Wings", "Edmonton Oilers", "Florida Panthers",
            "Los Angeles Kings", "Minnesota Wild", "Montreal Canadiens",
            "Nashville Predators", "New Jersey Devils", "New York Islanders",
            "New York Rangers", "Ottawa Senators", "Philadelphia Flyers",
            "Pittsburgh Penguins", "San Jose Sharks", "Seattle Kraken",
            "St. Louis Blues", "Tampa Bay Lightning", "Toronto Maple Leafs",
            "Vancouver Canucks", "Vegas Golden Knights", "Washington Capitals",
            "Winnipeg Jets"
        ]

        # Конференции и дивизионы
        # Конференции и дивизионы
        self.conferences = {
            "Eastern Conference": {
                "Atlantic Division": ["Boston Bruins", "Buffalo Sabres", "Detroit Red Wings",
                                      "Florida Panthers", "Montreal Canadiens", "Ottawa Senators",
                                      "Tampa Bay Lightning", "Toronto Maple Leafs"],
                "Metropolitan Division": ["Carolina Hurricanes", "Columbus Blue Jackets",
                                          "New Jersey Devils", "New York Islanders",
                                          "New York Rangers", "Philadelphia Flyers",
                                          "Pittsburgh Penguins", "Washington Capitals"]
            },
            "Western Conference": {
                "Central Division": ["Utah Mammoth", "Chicago Blackhawks", "Colorado Avalanche",
                                     "Dallas Stars", "Minnesota Wild", "Nashville Predators",
                                     "St. Louis Blues", "Winnipeg Jets"],
                "Pacific Division": ["Anaheim Ducks", "Calgary Flames", "Edmonton Oilers",
                                     "Los Angeles Kings", "San Jose Sharks", "Seattle Kraken",
                                     "Vancouver Canucks", "Vegas Golden Knights"]
            }
        }

        # Города и арены
        self.cities = [
            "Raleigh, North Carolina", "Columbus, Ohio", "Newark, New Jersey", "Elmont, New York", "New York, New York",
            "Philadelphia, Pennsylvania","Pittsburgh, Pennsylvania", "Washington, D.C.", "Boston, Massachusetts",
            "uffalo, New York", "Detroit, Michigan", "Sunrise, Florida ", "Montréal, Québec",  "Ottawa, Ontario",
            "City: Tampa, Florida", "Toronto, Ontario", "Chicago, Illinois", "Denver, Colorado", "Dallas, Texas",
            "Saint Paul, Minnesota", "Nashville, Tennessee", "St. Louis, Missouri", "Winnipeg, Manitoba",
            "Anaheim, California",  "Calgary, Alberta", "Edmonton, Alberta", "Los Angeles, California",
            "San Jose, California",  "Seattle, Washington", "Vancouver, British Columbia", "Paradise, Nevada "
        ]

        self.arenas = [
            "PNC Arena",  "Nationwide Arena", "Prudential Center","UBS Arena","Madison Square Garden",
            "Wells Fargo Center", "PPG Paints Arena", "Capital One Arena", "TD Garden","KeyBank Center",
            "Little Caesars Arena", "Amerant Bank Arena", "Bell Centre",    "United Center","Canadian Tire Centre",
            "Amalie Arena", "T-Mobile Arena", "Scotiabank Arena", "Honda Center","Ball Arena", "Rogers Arena",
            "Enterprise Center", "Delta Center", "Climate Pledge Arena","American Airlines Center",
            "Scotiabank Saddledome", "Canada Life Centre", "SAP Center at San Jose","Crypto.com Arena",
            "Xcel Energy Center", "Rogers Place", "Bridgestone Arena",
        ]

        # Причины удалений
        self.penalty_reasons = [
            "Tripping", "Hooking", "Holding", "Interference", "Slashing",
            "Cross-checking", "High-sticking", "Delay of game", "Too many men on the ice",
            "Roughing", "Fighting", "Unsportsmanlike conduct", "Boarding",
            "Charging", "Checking from behind", "Elbowing", "Kneeing",
            "Spearing", "Misconduct", "Goalie interference"
        ]

        # Типы голов (ДОБАВЛЕНО)
        self.goal_types = [
            "Even-strength goal",
            "Power-play goal",
            "Shorthanded goal",
            "Empty net goal",
            "Penalty shot goal"
        ]

        # Длительности удалений (ДОБАВЛЕНО)
        self.penalty_durations = ["2", "4", "5", "10"]

        # Ростеры команд
        self.team_rosters = {}  # {team_name: [player1, player2, ...]}
        self.team_goalies = {}  # {team_name: [goalie1, goalie2, ...]}
        self.load_default_rosters()

        # Создаем стилизованный заголовок
        self.create_header()

        # Настраиваем стили
        self.setup_styles()

        # Статус бар (должен быть создан ДО загрузки данных)
        self.create_status_bar()

        # Создаем интерфейс
        self.create_menu()
        self.create_notebook()

        # Загружаем тестовые данные (теперь статус бар уже создан)
        self.load_sample_data()

        # История переходов игроков
        self.player_transfers = []  # Список переходов игроков
        self.create_transfers_tab()  # Создаем вкладку для переходов

    def create_transfers_tab(self):
        """Создание вкладки для отслеживания переходов игроков"""
        transfers_frame = ttk.Frame(self.notebook, style="Modern.TFrame")
        self.notebook.add(transfers_frame, text="🔄 Переходы игроков")

        # Заголовок
        title_label = ttk.Label(transfers_frame,
                                text="Отслеживание переходов игроков",
                                style="Title.TLabel")
        title_label.pack(pady=(10, 20))

        # Фрейм для добавления переходов
        add_frame = ttk.Frame(transfers_frame, style="Modern.TFrame")
        add_frame.pack(fill="x", padx=20, pady=(0, 10))

        # Поля для ввода информации о переходе
        tk.Label(add_frame, text="Игрок:", font=self.normal_font).grid(row=0, column=0, sticky="w", padx=5)
        self.transfer_player_var = tk.StringVar()
        tk.Entry(add_frame, textvariable=self.transfer_player_var, width=30).grid(row=0, column=1, padx=5)

        tk.Label(add_frame, text="Из команды:", font=self.normal_font).grid(row=0, column=2, sticky="w", padx=5)
        self.transfer_from_var = tk.StringVar()
        ttk.Combobox(add_frame, textvariable=self.transfer_from_var, values=self.teams, state="readonly",
                     width=20).grid(row=0, column=3, padx=5)

        tk.Label(add_frame, text="В команду:", font=self.normal_font).grid(row=0, column=4, sticky="w", padx=5)
        self.transfer_to_var = tk.StringVar()
        ttk.Combobox(add_frame, textvariable=self.transfer_to_var, values=self.teams, state="readonly", width=20).grid(
            row=0, column=5, padx=5)

        tk.Label(add_frame, text="Дата:", font=self.normal_font).grid(row=1, column=0, sticky="w", padx=5, pady=10)
        self.transfer_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(add_frame, textvariable=self.transfer_date_var, width=15).grid(row=1, column=1, padx=5, pady=10)

        tk.Label(add_frame, text="Тип перехода:", font=self.normal_font).grid(row=1, column=2, sticky="w", padx=5,
                                                                              pady=10)
        self.transfer_type_var = tk.StringVar()
        ttk.Combobox(add_frame, textvariable=self.transfer_type_var,
                     values=["Трансфер", "Обмен", "Свободный агент", "Драфт", "Аренда"],
                     state="readonly", width=15).grid(row=1, column=3, padx=5, pady=10)

        tk.Label(add_frame, text="Сумма/Детали:", font=self.normal_font).grid(row=1, column=4, sticky="w", padx=5,
                                                                              pady=10)
        self.transfer_details_var = tk.StringVar()
        tk.Entry(add_frame, textvariable=self.transfer_details_var, width=25).grid(row=1, column=5, padx=5, pady=10)

        # Кнопка добавления
        ttk.Button(add_frame, text="➕ Добавить переход",
                   command=self.add_player_transfer,
                   style="Success.TButton").grid(row=2, column=0, columnspan=6, pady=10)

        # Treeview для отображения переходов
        columns = ["Дата", "Игрок", "Из команды", "В команду", "Тип", "Детали"]
        col_widths = {"Дата": 100, "Игрок": 150, "Из команды": 120, "В команду": 120, "Тип": 100, "Детали": 150}

        tree_frame, self.transfers_tree = self.create_modern_treeview(transfers_frame, columns, col_widths, height=15)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Кнопки управления
        button_frame = ttk.Frame(transfers_frame, style="Modern.TFrame")
        button_frame.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(button_frame, text="🗑️ Удалить выбранный",
                   command=self.delete_selected_transfer,
                   style="Accent.TButton").pack(side="left", padx=5)

        ttk.Button(button_frame, text="📥 Экспорт в CSV",
                   command=self.export_transfers_csv,
                   style="Success.TButton").pack(side="right", padx=5)

        ttk.Button(button_frame, text="📤 Импорт из CSV",
                   command=self.import_transfers_csv,
                   style="Modern.TButton").pack(side="right", padx=5)

    def add_player_transfer(self):
        """Добавление перехода игрока"""
        player = self.transfer_player_var.get().strip()
        from_team = self.transfer_from_var.get()
        to_team = self.transfer_to_var.get()
        date = self.transfer_date_var.get()
        transfer_type = self.transfer_type_var.get()
        details = self.transfer_details_var.get().strip()

        if not player or not from_team or not to_team:
            self.set_status("⚠️ Заполните все обязательные поля", "warning")
            return

        transfer = {
            "player": player,
            "from_team": from_team,
            "to_team": to_team,
            "date": date,
            "type": transfer_type,
            "details": details,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        self.player_transfers.append(transfer)

        # Добавляем в Treeview
        values = [date, player, from_team, to_team, transfer_type, details]
        self.transfers_tree.insert("", "end", values=values)

        # Очищаем поля
        self.transfer_player_var.set("")
        self.transfer_from_var.set("")
        self.transfer_to_var.set("")
        self.transfer_date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.transfer_type_var.set("")
        self.transfer_details_var.set("")

        self.set_status(f"✅ Переход игрока {player} добавлен", "success")

    def delete_selected_transfer(self):
        """Удаление выбранного перехода"""
        selection = self.transfers_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите переход для удаления", "warning")
            return

        # Получаем индекс выбранного элемента
        item = selection[0]
        item_index = self.transfers_tree.index(item)

        if 0 <= item_index < len(self.player_transfers):
            # Удаляем из списка
            del self.player_transfers[item_index]

            # Удаляем из Treeview
            self.transfers_tree.delete(item)

            self.set_status("✅ Переход удален", "success")

    def export_transfers_csv(self):
        """Экспорт переходов в CSV"""
        if not self.player_transfers:
            self.set_status("⚠️ Нет данных для экспорта", "warning")
            return

        filename = filedialog.asksaveasfilename(
            title="Экспорт переходов игроков",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f, delimiter=';')

                    # Заголовок
                    writer.writerow(["Переходы игроков NHL"])
                    writer.writerow(["Экспортировано:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                    writer.writerow([])

                    # Заголовки таблицы
                    headers = ["Дата", "Игрок", "Из команды", "В команду", "Тип перехода", "Детали"]
                    writer.writerow(headers)

                    # Данные
                    for transfer in self.player_transfers:
                        row = [
                            transfer['date'],
                            transfer['player'],
                            transfer['from_team'],
                            transfer['to_team'],
                            transfer['type'],
                            transfer['details']
                        ]
                        writer.writerow(row)

                    writer.writerow([])
                    writer.writerow([f"Всего переходов: {len(self.player_transfers)}"])

                self.set_status(f"✅ Экспортировано {len(self.player_transfers)} переходов", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка экспорта: {str(e)}", "error")

    def import_transfers_csv(self):
        """Импорт переходов из CSV"""
        filename = filedialog.askopenfilename(
            title="Импорт переходов игроков",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f, delimiter=';')
                    rows = list(reader)

                # Пропускаем заголовки (первые 3 строки)
                if len(rows) >= 4:
                    # Находим строку с заголовками таблицы
                    for i, row in enumerate(rows):
                        if len(row) >= 6 and row[0] == "Дата":
                            data_start = i + 1
                            break
                    else:
                        data_start = 3

                    # Читаем данные
                    imported_count = 0
                    for row in rows[data_start:]:
                        if len(row) >= 6 and row[0]:  # Проверяем, что это строка с данными
                            transfer = {
                                "date": row[0],
                                "player": row[1],
                                "from_team": row[2],
                                "to_team": row[3],
                                "type": row[4],
                                "details": row[5] if len(row) > 5 else "",
                                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            }
                            self.player_transfers.append(transfer)
                            imported_count += 1

                    # Обновляем Treeview
                    self.refresh_transfers_tree()

                    self.set_status(f"✅ Импортировано {imported_count} переходов", "success")
                else:
                    self.set_status("⚠️ Неверный формат файла", "warning")

            except Exception as e:
                self.set_status(f"❌ Ошибка импорта: {str(e)}", "error")

    def refresh_transfers_tree(self):
        """Обновление Treeview переходов"""
        # Очищаем Treeview
        for item in self.transfers_tree.get_children():
            self.transfers_tree.delete(item)

        # Добавляем все переходы
        for transfer in self.player_transfers:
            values = [
                transfer['date'],
                transfer['player'],
                transfer['from_team'],
                transfer['to_team'],
                transfer['type'],
                transfer['details']
            ]
            self.transfers_tree.insert("", "end", values=values)

    def save_roster_to_file(self):
        """Сохранить ростер команды в файл"""
        if not hasattr(self, 'current_roster_team'):
            messagebox.showwarning("Внимание", "Сначала выберите команду в управлении ростерами")
            return

        team = self.current_roster_team

        filename = filedialog.asksaveasfilename(
            title="Сохранить ростер команды",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
            initialfile=f"{team.replace(' ', '_')}_roster.json"
        )

        if filename:
            try:
                roster_data = {
                    'team': team,
                    'players': self.team_rosters.get(team, []),
                    'goalies': self.team_goalies.get(team, []),
                    'export_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }

                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(roster_data, f, indent=2, ensure_ascii=False)

                self.set_status(f"✅ Ростер команды {team} сохранен в {filename}", "success")
            except Exception as e:
                self.set_status(f"❌ Ошибка сохранения: {str(e)}", "error")

    def load_roster_from_file(self):
        """Загрузить ростер команды из файла"""
        filename = filedialog.askopenfilename(
            title="Загрузить ростер команды",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    roster_data = json.load(f)

                team = roster_data.get('team', '')
                players = roster_data.get('players', [])
                goalies = roster_data.get('goalies', [])

                if not team:
                    messagebox.showerror("Ошибка", "Файл не содержит информации о команде")
                    return

                # Обновляем ростеры
                self.team_rosters[team] = players
                self.team_goalies[team] = goalies

                # Обновляем интерфейс если он открыт
                if hasattr(self, 'roster_management_tab') and hasattr(self,
                                                                      'current_roster_team') and self.current_roster_team == team:
                    self.load_roster_data(team)

                self.set_status(f"✅ Ростер команды {team} загружен из {filename}", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка загрузки: {str(e)}", "error")

    def create_default_rosters(self):
        """Создание стандартных ростеров для всех команд"""
        confirm = messagebox.askyesno(
            "Подтверждение",
            "Это создаст стандартные ростеры для всех команд.\nСуществующие данные будут перезаписаны.\nПродолжить?"
        )

        if confirm:
            self.load_default_rosters()
            self.set_status("✅ Стандартные ростеры созданы для всех команд", "success")

    def save_current_roster(self):
        """Сохранить текущий ростер"""
        if not hasattr(self, 'current_roster_team'):
            self.set_status("⚠️ Сначала выберите команду", "warning")
            return

        team = self.current_roster_team

        # Сохраняем полевых игроков
        players = []
        for i, player_data in enumerate(self.roster_players_entries):
            player = {}
            for key, var in player_data.items():
                player[key] = var.get()
            players.append(player)

        # Сохраняем вратарей
        goalies = []
        for i, goalie_data in enumerate(self.roster_goalies_entries):
            goalie = {}
            for key, var in goalie_data.items():
                goalie[key] = var.get()
            goalies.append(goalie)

        # Обновляем данные в памяти
        self.team_rosters[team] = players
        self.team_goalies[team] = goalies

        self.set_status(f"✅ Ростер команды {team} сохранен", "success")

    def load_default_rosters(self):
        """Загрузка стандартных ростеров для команд"""
        # Очищаем существующие ростеры
        self.team_rosters = {}
        self.team_goalies = {}

        # Пример стандартного роста для нескольких команд
        for team in self.teams:
            self.team_rosters[team] = []
            self.team_goalies[team] = []

            if "Boston Bruins" in team:
                self.team_rosters[team] = [
                    {"name": "David Pastrnak", "number": "88", "position": "RW", "height": "6'0\"", "weight": "195",
                     "age": "27", "birth_date": "1996-05-25", "birth_place": "Гавличкув-Bрод, Чехия"},
                    {"name": "Brad Marchand", "number": "63", "position": "LW", "height": "5'9\"", "weight": "181",
                     "age": "35", "birth_date": "1988-05-11", "birth_place": "Галифакс, Канада"},
                    {"name": "Charlie McAvoy", "number": "73", "position": "D", "height": "6'1\"", "weight": "208",
                     "age": "26", "birth_date": "1997-12-21", "birth_place": "Лонг-Бич, США"}
                ]
                self.team_goalies[team] = [
                    {"name": "Linus Ullmark", "number": "35", "height": "6'4\"", "weight": "212", "age": "30",
                     "birth_date": "1993-07-31", "birth_place": "Лулео, Швеция", "style": "Butterfly"},
                    {"name": "Jeremy Swayman", "number": "1", "height": "6'3\"", "weight": "200", "age": "25",
                     "birth_date": "1993-07-31", "birth_place": "Лулео, Швеция", "style": "Butterfly"}
                ]
            elif "New York Rangers" in team:
                self.team_rosters[team] = [
                    {"name": "Artemi Panarin", "number": "10", "position": "LW", "height": "6'0\"", "weight": "168",
                     "age": "32", "birth_date": "1996-05-25", "birth_place": "Гавличкув-Bрод, Чехия"},
                    {"name": "Mika Zibanejad", "number": "93", "position": "C", "height": "6'2\"", "weight": "200",
                     "age": "30", "birth_date": "1988-05-11", "birth_place": "Галифакс, Канада"},
                    {"name": "Adam Fox", "number": "23", "position": "D", "height": "5'11\"", "weight": "181",
                     "age": "26", "birth_date": "1997-12-21", "birth_place": "Лонг-Бич, США"}
                ]
                self.team_goalies[team] = [
                    {"name": "Igor Shesterkin", "number": "31", "height": "6'1\"", "weight": "182", "age": "28",
                     "birth_date": "1993-07-31", "birth_place": "Лулео, Швеция", "style": "Butterfly"},
                    {"name": "Jonathan Quick", "number": "32", "height": "6'1\"", "weight": "210", "age": "38",
                     "birth_date": "1993-07-31", "birth_place": "Лулео, Швеция", "style": "Butterfly"}
                ]
            elif "Edmonton Oilers" in team:
                self.team_rosters[team] = [
                    {"name": "Connor McDavid", "number": "97", "position": "C", "height": "6'1\"", "weight": "193",
                     "age": "27", "birth_date": "1996-05-25", "birth_place": "Гавличкув-Bрод, Чехия"},
                    {"name": "Leon Draisaitl", "number": "29", "position": "C", "height": "6'2\"", "weight": "208",
                     "age": "28", "birth_date": "1988-05-11", "birth_place": "Галифакс, Канада"},
                    {"name": "Evan Bouchard", "number": "2", "position": "D", "height": "6'3\"", "weight": "202",
                     "age": "24", "birth_date": "1997-12-21", "birth_place": "Лонг-Бич, США"}
                ]
                self.team_goalies[team] = [
                    {"name": "Stuart Skinner", "number": "74", "height": "6'4\"", "weight": "220", "age": "25",
                     "birth_date": "1993-07-31", "birth_place": "Лулео, Швеция", "style": "Butterfly"},
                    {"name": "Jack Campbell", "number": "36", "height": "6'3\"", "weight": "200", "age": "32",
                     "birth_date": "1993-07-31", "birth_place": "Лулео, Швеция", "style": "Butterfly"}
                ]
            else:
                # Базовая структура для других команд
                self.team_rosters[team] = [
                    {"name": f"Игрок 1 ({team})", "number": "11", "position": "C", "height": "6'0\"", "weight": "190",
                     "age": "25", "birth_date": "1996-05-25", "birth_place": "Гавличкув-Bрод, Чехия"},
                    {"name": f"Игрок 2 ({team})", "number": "22", "position": "D", "height": "6'2\"", "weight": "200",
                     "age": "26", "birth_date": "1988-05-11", "birth_place": "Галифакс, Канада"},
                    {"name": f"Игрок 3 ({team})", "number": "33", "position": "LW", "height": "5'11\"", "weight": "185",
                     "age": "24", "birth_date": "1997-12-21", "birth_place": "Лонг-Бич, США"}
                ]
                self.team_goalies[team] = [
                    {"name": f"Вратарь 1 ({team})", "number": "30", "height": "6'2\"", "weight": "195", "age": "27",
                     "birth_date": "1993-07-31", "birth_place": "Лулео, Швеция", "style": "Butterfly"},
                    {"name": f"Вратарь 2 ({team})", "number": "31", "height": "6'1\"", "weight": "190", "age": "25",
                     "birth_date": "1993-07-31", "birth_place": "Лулео, Швеция", "style": "Butterfly"}
                ]

    def create_header(self):
        """Создание стилизованного заголовка"""
        header_frame = tk.Frame(self.root, bg=self.nhl_primary, height=80)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)

        # Логотип NHL (текстовый)
        logo_label = tk.Label(header_frame,
                              text="NHL STATS PRO",
                              font=("Impact", 28, "bold"),
                              fg="white",
                              bg=self.nhl_primary)
        logo_label.pack(side="left", padx=20)

        # Подзаголовок
        subtitle_label = tk.Label(header_frame,
                                  text="PROFESSIONAL HOCKEY STATISTICS TRACKER",
                                  font=self.small_font,
                                  fg="#a0a0a0",
                                  bg=self.nhl_primary)
        subtitle_label.pack(side="left", pady=(30, 0))

        # Время и дата
        self.time_label = tk.Label(header_frame,
                                   font=self.small_font,
                                   fg="white",
                                   bg=self.nhl_primary)
        self.time_label.pack(side="right", padx=20)
        self.update_time()

        # Статистика матчей
        self.matches_count_label = tk.Label(header_frame,
                                            font=self.small_font,
                                            fg="white",
                                            bg=self.nhl_primary)
        self.matches_count_label.pack(side="right", padx=20)
        self.update_matches_count()

    def update_time(self):
        """Обновление времени"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=f"Время: {current_time}")
        self.root.after(1000, self.update_time)

    def update_matches_count(self):
        """Обновление счетчика матчей"""
        count = len(self.matches)
        self.matches_count_label.config(text=f"Матчей: {count}")
        self.root.after(5000, self.update_matches_count)

    def create_status_bar(self):
        """Создание статус бара"""
        self.status_bar = tk.Label(self.root,
                                   text="Готов к работе",
                                   bd=1,
                                   relief=tk.SUNKEN,
                                   anchor=tk.W,
                                   bg=self.nhl_primary_light,
                                   fg="white",
                                   font=self.small_font)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def set_status(self, message, status_type="info"):
        """Установка статуса"""
        # Проверяем, создан ли статус бар
        if not hasattr(self, 'status_bar'):
            return

        colors = {
            "info": ("white", self.nhl_primary_light),
            "success": ("white", self.success_color),
            "warning": ("white", self.warning_color),
            "error": ("white", self.nhl_accent)
        }

        fg, bg = colors.get(status_type, colors["info"])
        self.status_bar.config(text=message, fg=fg, bg=bg)

        # Автоматическое очищение через 5 секунд
        if status_type != "info":
            self.root.after(5000, lambda: self.set_status("Готов к работе", "info"))

    def setup_styles(self):
        """Настройка стилей для виджетов с современным дизайном"""
        self.style = ttk.Style()

        # Используем тему 'clam' для лучшей кастомизации
        self.style.theme_use('clam')

        # Стиль для кнопок
        self.style.configure('Modern.TButton',
                             font=self.normal_font,
                             borderwidth=1,
                             relief="flat",
                             foreground="white",
                             background=self.nhl_primary,
                             padding=8)
        self.style.map('Modern.TButton',
                       background=[('active', self.nhl_primary_light),
                                   ('pressed', self.nhl_secondary)],
                       foreground=[('active', 'white')])

        # Стиль для акцентных кнопок
        self.style.configure('Accent.TButton',
                             font=self.normal_font,
                             borderwidth=1,
                             relief="flat",
                             foreground="white",
                             background=self.nhl_accent,
                             padding=8)
        self.style.map('Accent.TButton',
                       background=[('active', self.nhl_accent_light),
                                   ('pressed', '#a0102e')])

        # Стиль для успешных кнопок
        self.style.configure('Success.TButton',
                             font=self.normal_font,
                             borderwidth=1,
                             relief="flat",
                             foreground="white",
                             background=self.success_color,
                             padding=8)

        # Стиль для рамок
        self.style.configure('Modern.TFrame',
                             background=self.bg_color)

        # Стиль для меток
        self.style.configure('Header.TLabel',
                             font=self.header_font,
                             background=self.bg_color,
                             foreground=self.header_color)
        self.style.configure('Title.TLabel',
                             font=self.title_font,
                             background=self.bg_color,
                             foreground=self.nhl_primary)

        # Стиль для вкладок
        self.style.configure('Modern.TNotebook',
                             background=self.bg_color,
                             borderwidth=0)
        self.style.configure('Modern.TNotebook.Tab',
                             font=self.normal_font,
                             padding=[10, 5],
                             background=self.nhl_primary_light,
                             foreground="white")
        self.style.map('Modern.TNotebook.Tab',
                       background=[('selected', self.nhl_primary),
                                   ('active', self.nhl_primary_light)])

        # Стиль для комбобоксов
        self.style.configure('Modern.TCombobox',
                             selectbackground=self.nhl_primary,
                             selectforeground="white")

        # Стиль для скроллбары
        self.style.configure('Modern.Vertical.TScrollbar',
                             background=self.nhl_primary_light,
                             troughcolor=self.bg_color,
                             borderwidth=0,
                             relief="flat")
        self.style.configure('Modern.Horizontal.TScrollbar',
                             background=self.nhl_primary_light,
                             troughcolor=self.bg_color,
                             borderwidth=0,
                             relief="flat")

        # Конфигурируем цвет фона основного окна
        self.root.configure(bg=self.bg_color)

    def create_menu(self):
        """Создание стилизованного меню"""
        menubar = tk.Menu(self.root,
                          bg=self.nhl_primary,
                          fg="white",
                          activebackground=self.nhl_primary_light,
                          activeforeground="white",
                          font=self.small_font)
        self.root.config(menu=menubar)

        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0,
                            bg=self.nhl_primary,
                            fg="white",
                            activebackground=self.nhl_primary_light,
                            activeforeground="white")
        menubar.add_cascade(label="Файл", menu=file_menu)

        file_menu.add_command(label="📂 Загрузить из JSON",
                              command=self.load_from_json,
                              accelerator="Ctrl+O")
        file_menu.add_command(label="💾 Сохранить в JSON",
                              command=self.save_to_json,
                              accelerator="Ctrl+S")
        file_menu.add_separator()

        export_menu = tk.Menu(file_menu, tearoff=0,
                              bg=self.nhl_primary,
                              fg="white",
                              activebackground=self.nhl_primary_light,
                              activeforeground="white")
        file_menu.add_cascade(label="📊 Экспорт данных", menu=export_menu)
        export_menu.add_command(label="Статистика игроков (CSV)",
                                command=self.export_player_stats)
        export_menu.add_command(label="Статистика вратарей (CSV)",
                                command=self.export_goalie_stats)
        export_menu.add_command(label="Таблица матчей (CSV)",
                                command=self.export_standings_csv)

        file_menu.add_separator()
        file_menu.add_command(label="🚪 Выход",
                              command=self.root.quit,
                              accelerator="Alt+F4")

        # Меню Данные
        data_menu = tk.Menu(menubar, tearoff=0,
                            bg=self.nhl_primary,
                            fg="white",
                            activebackground=self.nhl_primary_light,
                            activeforeground="white")
        menubar.add_cascade(label="Данные", menu=data_menu)

        data_menu.add_command(label="🗑️ Очистить все матчи",
                              command=self.clear_all_matches)
        data_menu.add_command(label="🧪 Добавить тестовые данные",
                              command=self.load_sample_data)

        # Меню Ростеры
        roster_menu = tk.Menu(menubar, tearoff=0,
                              bg=self.nhl_primary,
                              fg="white",
                              activebackground=self.nhl_primary_light,
                              activeforeground="white")
        menubar.add_cascade(label="Ростеры", menu=roster_menu)

        roster_menu.add_command(label="👥 Управление ростером команды",
                                command=self.manage_team_roster)
        roster_menu.add_command(label="📥 Загрузить ростер из файла",
                                command=self.load_roster_from_file)
        roster_menu.add_command(label="📤 Сохранить ростер в файл",
                                command=self.save_roster_to_file)
        roster_menu.add_command(label="🔄 Создать стандартные ростеры",
                                command=self.create_default_rosters)
        roster_menu.add_separator()
        roster_menu.add_command(label="🔄 Отслеживание переходов",
                                command=lambda: self.notebook.select(len(self.notebook.tabs()) - 1))

        # Меню Помощь
        help_menu = tk.Menu(menubar, tearoff=0,
                            bg=self.nhl_primary,
                            fg="white",
                            activebackground=self.nhl_primary_light,
                            activeforeground="white")
        menubar.add_cascade(label="Помощь", menu=help_menu)

        help_menu.add_command(label="📖 Руководство",
                              command=self.show_help)
        help_menu.add_command(label="ℹ️ О программе",
                              command=self.show_about)

        # Привязка горячих клавиш
        self.root.bind('<Control-o>', lambda e: self.load_from_json())
        self.root.bind('<Control-s>', lambda e: self.save_to_json())
        self.root.bind('<Control-n>', lambda e: self.clear_form())

    def show_help(self):
        """Показать руководство"""
        help_text = """NHL Statistics Tracker Pro - Руководство пользователя

Основные функции:
1. Добавление матчей - вкладка "Добавить/Редактировать матч"
2. Просмотр статистики - вкладки "Статистика игроков" и "Статистика вратарей"
3. Управление рострами - вкладка "Управление ростером"

Горячие клавиши:
• Ctrl+O - Загрузить из JSON
• Ctrl+S - Сохранить в JSON
• Ctrl+N - Очистить форму

Для получения дополнительной помощи обращайтесь к документации."""

        help_window = tk.Toplevel(self.root)
        help_window.title("Руководство пользователя")
        help_window.geometry("600x400")
        help_window.configure(bg=self.bg_color)

        text_widget = scrolledtext.ScrolledText(help_window,
                                                wrap=tk.WORD,
                                                font=self.normal_font,
                                                bg="white",
                                                fg=self.text_color)
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)
        text_widget.insert("1.0", help_text)
        text_widget.config(state="disabled")

    def show_about(self):
        """Показать информацию о программе"""
        about_text = """NHL Match Statistics Tracker Pro
Версия 2.0

Профессиональное приложение для отслеживания статистики 
матчей Национальной хоккейной лиги.

Разработано с использованием Python и Tkinter.

© 2024 NHL Stats Team. Все права защищены."""

        messagebox.showinfo("О программе", about_text)

    def create_notebook(self):
        """Создание стилизованных вкладок приложения"""
        # Контейнер для вкладок
        notebook_frame = tk.Frame(self.root, bg=self.nhl_primary)
        notebook_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Создаем Notebook с кастомным стилем
        self.notebook = ttk.Notebook(notebook_frame, style="Modern.TNotebook")
        self.notebook.pack(fill="both", expand=True)

        # Создаем вкладки в правильном порядке
        self.create_add_match_tab()
        self.create_player_stats_tab()  # Объединенная вкладка для игроков и вратарей
        self.create_view_matches_tab()
        self.create_team_stats_tab()  # <-- ЭТО НОВАЯ ВКЛАДКА
        self.create_roster_management_tab()

    def create_add_match_tab(self):
        """Вкладка добавления/редактирования матчей с современным дизайном"""
        self.add_match_frame = ttk.Frame(self.notebook, style="Modern.TFrame")
        self.notebook.add(self.add_match_frame, text="➕ Добавить/Редактировать")

        # Заголовок вкладки
        header_label = ttk.Label(self.add_match_frame,
                                 text="Добавление нового матча NHL",
                                 style="Title.TLabel")
        header_label.pack(pady=(15, 10))

        # Создаем внутренние вкладки для формы
        self.inner_notebook = ttk.Notebook(self.add_match_frame, style="Modern.TNotebook")
        self.inner_notebook.pack(fill="both", expand=True, padx=10, pady=5)

        # Создаем вкладки формы в правильном порядке:
        # 1. Основная информация
        self.create_basic_info_tab()

        # 2. Статистика матча
        self.create_team_stats_tab_side_by_side()

        # 3. Статистика игроков Гости
        self.create_player_stats_tab_for_team("Гости", "1")

        # 4. Статистика игроков Хозяева
        self.create_player_stats_tab_for_team("Хозяева", "2")

        # 5. Голы
        self.create_goals_tab()

        # 6. Удаления
        self.create_penalties_tab()

        # 7. 3 звезды матча (НОВАЯ ВКЛАДКА)
        self.create_three_stars_tab()

        # Панель кнопок
        button_frame = ttk.Frame(self.add_match_frame, style="Modern.TFrame")
        button_frame.pack(fill="x", padx=10, pady=10)

        ttk.Button(button_frame,
                   text="✅ Добавить матч",
                   style="Success.TButton",
                   command=self.add_match).pack(side="left", padx=5)
        ttk.Button(button_frame,
                   text="✏️ Сохранить изменения",
                   style="Accent.TButton",
                   command=self.update_match).pack(side="left", padx=5)
        ttk.Button(button_frame,
                   text="🗑️ Очистить форму",
                   style="Modern.TButton",
                   command=self.clear_form).pack(side="left", padx=5)

    def create_three_stars_tab(self):
        """Создание вкладки с выбором 3 звезд матча"""
        stars_frame = ttk.Frame(self.inner_notebook, style="Modern.TFrame")
        self.inner_notebook.add(stars_frame, text="⭐ 3 звезды матча")

        # Основной контейнер
        main_container = tk.Frame(stars_frame, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=20, pady=20)

        # Заголовок
        title_label = tk.Label(main_container,
                               text="Три звезды матча",
                               font=self.title_font,
                               fg=self.nhl_primary,
                               bg=self.bg_color)
        title_label.pack(pady=(0, 20))

        # Создаем фрейм для звезд
        stars_container = tk.Frame(main_container, bg=self.bg_color)
        stars_container.pack(fill="both", expand=True)

        # Создаем таблицу для 3 звезд
        self.create_stars_table(stars_container)

        # Кнопка для автозаполнения
        button_frame = tk.Frame(main_container, bg=self.bg_color)
        button_frame.pack(fill="x", pady=(20, 10))

        ttk.Button(button_frame,
                   text="🏆 Автоматически выбрать звезд",
                   style="Success.TButton",
                   command=self.auto_select_stars).pack(pady=5)

        ttk.Button(button_frame,
                   text="👥 Выбрать игроков из ростера",
                   style="Modern.TButton",
                   command=self.select_stars_from_roster).pack(pady=5)

        ttk.Button(button_frame,
                   text="🗑️ Очистить",
                   style="Accent.TButton",
                   command=self.clear_stars_table).pack(pady=5)

    def create_stars_table(self, parent):
        """Создание таблицы для ввода 3 звезд матча"""
        # Рамка вокруг таблицы
        table_frame = tk.Frame(parent,
                               bg=self.nhl_primary,
                               bd=2,
                               relief="solid")
        table_frame.pack(padx=10, pady=10)

        # Определяем ширины столбцов
        col_widths = {
            "Звезда": 20,  # Уменьшил ширину, так как текст "Первая звезда" длинный
            "Имя": 40,
            "Достижение": 50
        }

        # Создаем заголовки
        header_frame = tk.Frame(table_frame, bg=self.nhl_primary)
        header_frame.pack(fill="x")

        # Заголовки столбцов
        columns = [
            ("Звезда", "star", col_widths["Звезда"]),
            ("Имя", "name", col_widths["Имя"]),
            ("Достижение", "achievement", col_widths["Достижение"])
        ]

        for col_idx, (col_name, _, width) in enumerate(columns):
            header = tk.Label(header_frame,
                              text=col_name,
                              font=("Segoe UI", 11, "bold"),
                              bg=self.nhl_primary,
                              fg="white",
                              width=width,
                              relief="raised",
                              bd=1,
                              padx=8,
                              pady=8)
            header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")

        # Создаем строки для 3 звезд
        self.stars_entries = []

        star_labels = [
            ("Первая звезда", "⭐ Первая звезда"),  # Короткий для метки, полный для сохранения
            ("Вторая звезда", "⭐⭐ Вторая звезда"),
            ("Третья звезда", "⭐⭐⭐ Третья звезда")
        ]

        default_achievements = [
            "Лучший игрок матча, решающий гол или результат",
            "Важный вклад в победу, ключевые моменты",
            "Стабильная игра, отличная эффективность"
        ]

        star_colors = ["#FFD700", "#C0C0C0", "#CD7F32"]  # Золото, серебро, бронза

        for row_idx in range(3):
            row_frame = tk.Frame(table_frame, bg="white")
            row_frame.pack(fill="x", padx=1, pady=(2, 2))  # Увеличил отступ между строками

            row_entries = {}

            for col_idx, (col_name, var_name, width) in enumerate(columns):
                if col_name == "Звезда":
                    # Метка с номером звезды (короткий текст)
                    label_text = star_labels[row_idx][0]  # Берем короткий текст
                    label = tk.Label(row_frame,
                                     text=label_text,
                                     font=("Segoe UI", 10, "bold"),
                                     bg=star_colors[row_idx],
                                     fg="black",
                                     width=width,
                                     relief="solid",
                                     bd=1,
                                     padx=8,
                                     pady=8,
                                     anchor="center",
                                     wraplength=width * 8)  # Автоматический перенос текста
                    label.grid(row=0, column=col_idx, sticky="nsew", padx=1, pady=1)
                    row_entries[var_name] = tk.StringVar(value=star_labels[row_idx][1])  # Полный текст для сохранения

                elif col_name == "Имя":
                    # Entry для имени игрока
                    entry_frame = tk.Frame(row_frame, bg="white")
                    entry_frame.grid(row=0, column=col_idx, sticky="nsew", padx=1, pady=1)

                    entry_var = tk.StringVar(value="")
                    entry = tk.Entry(entry_frame,
                                     textvariable=entry_var,
                                     font=self.normal_font,
                                     bg="white",
                                     fg=self.text_color,
                                     relief="solid",
                                     bd=1,
                                     width=width)
                    entry.pack(fill="both", expand=True, padx=2, pady=2)
                    row_entries[var_name] = entry_var

                    # Добавляем подсказку
                    if row_idx == 0:
                        entry.insert(0, "Введите имя лучшего игрока...")
                        entry.config(fg="gray")

                        def on_focus_in(event, e=entry):
                            if e.get() == "Введите имя лучшего игрока...":
                                e.delete(0, tk.END)
                                e.config(fg=self.text_color)

                        def on_focus_out(event, e=entry):
                            if not e.get():
                                e.insert(0, "Введите имя лучшего игрока...")
                                e.config(fg="gray")

                        entry.bind('<FocusIn>', on_focus_in)
                        entry.bind('<FocusOut>', on_focus_out)

                else:  # "Достижение"
                    # Entry для описания достижения
                    entry_frame = tk.Frame(row_frame, bg="white")
                    entry_frame.grid(row=0, column=col_idx, sticky="nsew", padx=1, pady=1)

                    entry_var = tk.StringVar(value=default_achievements[row_idx])
                    entry = tk.Entry(entry_frame,
                                     textvariable=entry_var,
                                     font=self.normal_font,
                                     bg="white",
                                     fg=self.text_color,
                                     relief="solid",
                                     bd=1,
                                     width=width)
                    entry.pack(fill="both", expand=True, padx=2, pady=2)
                    row_entries[var_name] = entry_var

            self.stars_entries.append(row_entries)

        # Настраиваем веса колонок для правильного растягивания
        for col_idx in range(len(columns)):
            table_frame.columnconfigure(col_idx, weight=1)

        # Настраиваем минимальные размеры для лучшего отображения
        table_frame.config(padx=5, pady=5)

    def auto_select_stars(self):
        """Автоматический выбор 3 звезд на основе статистики"""
        # Здесь можно добавить логику автоматического выбора звезд
        # на основе статистики игроков из текущего матча
        messagebox.showinfo("Автовыбор звезд",
                            "Функция автоматического выбора звезд матча будет реализована в следующей версии")

        # Временные тестовые данные
        team1 = self.team1_combo.get() if hasattr(self, 'team1_combo') else "Гости"
        team2 = self.team2_combo.get() if hasattr(self, 'team2_combo') else "Хозяева"

        test_stars = [
            {"name": f"Лучший игрок {team1}", "achievement": "2 гола, 1 передача"},
            {"name": f"Вратарь {team2}", "achievement": "35 сейвов, 94.6% отраженных бросков"},
            {"name": f"Защитник {team1}", "achievement": "1 гол, +3, 25:00 ВНЛ"}
        ]

        for i, star_data in enumerate(test_stars):
            if i < len(self.stars_entries):
                self.stars_entries[i]['name'].set(star_data['name'])
                self.stars_entries[i]['achievement'].set(star_data['achievement'])

        self.set_status("✅ Временные звезды матча установлены", "info")

    def select_stars_from_roster(self):
        """Выбор игроков для звезд из роста команды"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Выбор игроков для звезд матча")
        dialog.geometry("600x400")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Выбор команды
        team_frame = tk.Frame(dialog, bg=self.bg_color)
        team_frame.pack(fill="x", padx=20, pady=(20, 10))

        tk.Label(team_frame,
                 text="Выберите команду:",
                 font=self.header_font,
                 fg=self.nhl_primary,
                 bg=self.bg_color).pack(side="left", padx=(0, 10))

        team_var = tk.StringVar()
        team_combo = ttk.Combobox(team_frame,
                                  textvariable=team_var,
                                  values=self.teams,
                                  state="readonly",
                                  font=self.normal_font,
                                  width=30)
        team_combo.pack(side="left", padx=(0, 20))
        team_combo.current(0)

        # Выбор звезды
        star_frame = tk.Frame(dialog, bg=self.bg_color)
        star_frame.pack(fill="x", padx=20, pady=(0, 10))

        tk.Label(star_frame,
                 text="Для какой звезды:",
                 font=self.header_font,
                 fg=self.nhl_primary,
                 bg=self.bg_color).pack(side="left", padx=(0, 10))

        star_var = tk.StringVar(value="Первая звезда")
        star_combo = ttk.Combobox(star_frame,
                                  textvariable=star_var,
                                  values=["Первая звезда", "Вторая звезда", "Третья звезда"],
                                  state="readonly",
                                  font=self.normal_font,
                                  width=20)
        star_combo.pack(side="left")

        # Treeview для игроков
        tree_frame = tk.Frame(dialog, bg=self.bg_color)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        columns = ["#", "Имя", "Позиция", "Команда"]
        col_widths = {"#": 50, "Имя": 200, "Позиция": 80, "Команда": 150}

        _, tree = self.create_modern_treeview(tree_frame, columns, col_widths, height=8)

        def load_players():
            """Загрузка игроков выбранной команды"""
            for item in tree.get_children():
                tree.delete(item)

            team = team_var.get()
            if not team:
                return

            # Объединяем полевых игроков и вратарей
            players = self.team_rosters.get(team, [])
            goalies = self.team_goalies.get(team, [])

            all_players = players + goalies

            for i, player in enumerate(all_players):
                values = [
                    player.get('number', ''),
                    player.get('name', ''),
                    player.get('position', 'GK' if player in goalies else player.get('position', '')),
                    team
                ]
                tree.insert("", "end", iid=str(i), values=values)

        # Загружаем игроков при выборе команды
        team_combo.bind('<<ComboboxSelected>>', lambda e: load_players())
        load_players()  # Загружаем начальные данные

        def on_select():
            """Обработчик выбора игрока"""
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Внимание", "Выберите игрока!")
                return

            player_index = int(selection[0])
            team = team_var.get()

            players = self.team_rosters.get(team, [])
            goalies = self.team_goalies.get(team, [])
            all_players = players + goalies

            if player_index < len(all_players):
                selected_player = all_players[player_index]
                player_name = selected_player.get('name', '')

                # Определяем индекс звезды
                star_text = star_var.get()
                star_index = {"Первая звезда": 0, "Вторая звезда": 1, "Третья звезда": 2}[star_text]

                # Заполняем соответствующую строку
                if star_index < len(self.stars_entries):
                    self.stars_entries[star_index]['name'].set(player_name)

                    # Автозаполнение достижения на основе позиции
                    position = selected_player.get('position', '')
                    if position == 'GK':
                        achievement = "Отличная игра в воротах, ключевые сейвы"
                    elif position == 'D':
                        achievement = "Надежная игра в защите, ключевые блоки"
                    else:
                        achievement = "Отличная игра в атаке, результативные действия"

                    self.stars_entries[star_index]['achievement'].set(achievement)

                    self.set_status(f"✅ {player_name} выбран как {star_text.lower()}", "success")

            dialog.destroy()

        # Кнопки
        button_frame = tk.Frame(dialog, bg=self.bg_color)
        button_frame.pack(fill="x", padx=20, pady=(0, 20))

        ttk.Button(button_frame,
                   text="✅ Выбрать",
                   style="Success.TButton",
                   command=on_select).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def clear_stars_table(self):
        """Очистка таблицы звезд"""
        star_configs = [
            {"hint": "MVP матча", "default_achievement": "Лучший игрок матча, решающий гол или результат"},
            {"hint": "Ключевой игрок", "default_achievement": "Важный вклад в победу, ключевые моменты"},
            {"hint": "Отличная игра", "default_achievement": "Стабильная игра, отличная эффективность"}
        ]

        for i, row_entries in enumerate(self.stars_entries):
            if i < len(star_configs):
                config = star_configs[i]
                row_entries['name'].set("")
                row_entries['achievement'].set(config["default_achievement"])

        self.set_status("✅ Таблица звезд очищена", "info")

    def create_goals_tab(self):
        """Создание вкладки с голами матча"""
        goals_frame = ttk.Frame(self.inner_notebook, style="Modern.TFrame")
        self.inner_notebook.add(goals_frame, text="⚽ Голы")

        # Создаем основной Notebook для разделения на гостей и хозяев
        self.goals_main_notebook = ttk.Notebook(goals_frame, style="Modern.TNotebook")
        self.goals_main_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Вкладка для голов гостей
        self.create_team_goals_tab("Гости", "1")

        # Вкладка для голов хозяев
        self.create_team_goals_tab("Хозяева", "2")

    def create_team_goals_tab(self, team_name, team_suffix):
        """Создание вкладки с голами для команды"""
        team_frame = ttk.Frame(self.goals_main_notebook, style="Modern.TFrame")
        self.goals_main_notebook.add(team_frame, text=f"⚽ Голы {team_name}")

        # Создаем Notebook для периодов внутри вкладки команды
        periods_notebook = ttk.Notebook(team_frame, style="Modern.TNotebook")
        periods_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Сохраняем ссылку на Notebook периодов для этой команды
        setattr(self, f'goals_periods_notebook_{team_suffix}', periods_notebook)

        # Определяем цветовую схему в зависимости от команды
        if team_name == "Гости":
            primary_color = self.nhl_primary  # Синий для гостей
            text_color = "white"
            bg_color = self.nhl_primary_light
        else:  # Хозяева
            primary_color = self.nhl_accent  # Красный для хозяев
            text_color = "white"
            bg_color = "#e02040"  # Светло-красный

        # Создаем вкладки для каждого периода
        periods = ["1-ый период", "2-ой период", "3-ий период", "Овертайм"]
        period_keys = ["period1", "period2", "period3", "overtime"]

        for period_name, period_key in zip(periods, period_keys):
            period_frame = ttk.Frame(periods_notebook, style="Modern.TFrame")
            periods_notebook.add(period_frame, text=period_name)

            # Создаем таблицу для голов в этом периоде
            self.create_goals_table(period_frame, team_suffix, period_key, primary_color, text_color)

    def create_goals_table(self, parent, team_suffix, period_key, primary_color, text_color):
        """Создание таблицы для ввода голов"""
        # Основной контейнер для центрирования
        main_container = tk.Frame(parent, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Контейнер для центрирования таблицы
        center_container = tk.Frame(main_container, bg=self.bg_color)
        center_container.place(relx=0.5, rely=0.5, anchor="center")

        # Заголовок периода
        period_names = {
            "period1": "1-ый период",
            "period2": "2-ой период",
            "period3": "3-ий период",
            "overtime": "Овертайм"
        }

        period_label = tk.Label(center_container,
                                text=period_names.get(period_key, "Период"),
                                font=self.header_font,
                                fg=primary_color,
                                bg=self.bg_color)
        period_label.pack(pady=(0, 15))

        # Рамка вокруг таблицы
        table_frame = tk.Frame(center_container,
                               bg=primary_color,
                               bd=2,
                               relief="solid")
        table_frame.pack(padx=20, pady=10)

        # Создаем Canvas для таблицы с фиксированной высотой
        canvas = tk.Canvas(table_frame,
                           bg="white",
                           highlightthickness=0,
                           height=310,
                           width=620)  # Увеличили ширину для размещения кнопок

        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=canvas.yview,
                                  style="Modern.Vertical.TScrollbar")

        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Определяем цвет фона для кнопок
        if team_suffix == "1":
            btn_bg_color = self.nhl_primary_light
        else:  # Хозяева
            btn_bg_color = "#e02040"  # Светло-красный

        # Заголовки столбцов с кнопками
        columns = [
            ("Время", "time", 8),
            ("Бомбардир", "scorer", 15),
            ("", "scorer_btn", 2),  # Кнопка выбора бомбардира
            ("Ассистент 1", "assist1", 15),
            ("", "assist1_btn", 2),  # Кнопка выбора ассистента 1
            ("Ассистент 2", "assist2", 15),
            ("", "assist2_btn", 2),  # Кнопка выбора ассистента 2
            ("Тип гола", "goal_type", 20)
        ]

        # Создаем заголовки
        for col_idx, (col_name, _, width) in enumerate(columns):
            if col_name:  # Пропускаем заголовки для кнопок
                header = tk.Label(scrollable_frame,
                                  text=col_name,
                                  font=("Segoe UI", 9, "bold"),
                                  bg=primary_color,
                                  fg=text_color,
                                  width=width,
                                  relief="raised",
                                  bd=1)
                header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")
            else:
                # Пустая ячейка для кнопок
                header = tk.Label(scrollable_frame,
                                  text="",
                                  bg=primary_color,
                                  fg=text_color,
                                  width=width,
                                  relief="raised",
                                  bd=1)
                header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")

        # Инициализируем структуру для хранения Entry виджетов
        entries_key = f'goals_entries_{team_suffix}_{period_key}'
        if not hasattr(self, entries_key):
            setattr(self, entries_key, [])

        entries_list = getattr(self, entries_key)
        entries_list.clear()

        # Количество строк для голов (максимум 10 на период)
        num_rows = 10

        # Создаем строки с Entry, Combobox и кнопками
        for row_idx in range(1, num_rows + 1):
            row_entries = {}
            row_buttons = {}

            for col_idx, (col_name, var_name, width) in enumerate(columns):
                if col_name == "Тип гола":  # Используем Combobox для типа гола
                    combo_var = tk.StringVar(value="Even-strength goal")
                    combo = ttk.Combobox(scrollable_frame,
                                         textvariable=combo_var,
                                         values=self.goal_types,
                                         state="readonly",
                                         width=width - 2,
                                         font=self.normal_font)
                    combo.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew", ipady=2)
                    row_entries[var_name] = combo_var

                elif "btn" in var_name:  # Это кнопка выбора игрока
                    # Определяем тип игрока (scorer, assist1, assist2)
                    player_type = var_name.replace("_btn", "")
                    btn = tk.Button(scrollable_frame,
                                    text="👥",
                                    font=("Segoe UI", 9),
                                    bg=primary_color,
                                    fg=text_color,
                                    activebackground=btn_bg_color,
                                    activeforeground=text_color,
                                    relief="raised",
                                    bd=1,
                                    width=2,
                                    command=lambda ts=team_suffix, pt=player_type, ri=row_idx:
                                    self.select_player_from_roster(ts, pt, ri))
                    btn.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew")
                    row_buttons[var_name] = btn

                else:  # Используем Entry для остальных полей
                    entry_var = tk.StringVar(value="")
                    entry = tk.Entry(scrollable_frame,
                                     textvariable=entry_var,
                                     width=width,
                                     font=("Consolas", 9),
                                     bg="white" if row_idx % 2 == 0 else "#f5f5f5",
                                     relief="solid",
                                     bd=1)
                    entry.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew")

                    # Пример заполнения для первых строк
                    if row_idx <= 3 and col_name == "Время":
                        entry_var.set(f"{row_idx}:{row_idx * 10:02d}")
                    elif row_idx <= 3 and col_name == "Бомбардир":
                        entry_var.set(f"Игрок {row_idx}")
                    elif row_idx <= 3 and col_name == "Ассистент 1":
                        entry_var.set(f"Ассистент {row_idx}")

                    row_entries[var_name] = entry_var

            # Сохраняем кнопки отдельно
            setattr(self, f'goal_buttons_{team_suffix}_{period_key}_{row_idx}', row_buttons)
            entries_list.append(row_entries)

        # Настраиваем веса колонок
        for col_idx in range(len(columns)):
            scrollable_frame.grid_columnconfigure(col_idx, weight=1)

        # Упаковываем canvas и scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопка для добавления дополнительной строки
        button_container = tk.Frame(center_container, bg=self.bg_color)
        button_container.pack(pady=(15, 0))

        add_button = tk.Button(button_container,
                               text="➕ Добавить строку для гола",
                               font=self.normal_font,
                               bg=primary_color,
                               fg=text_color,
                               activebackground=btn_bg_color,
                               activeforeground=text_color,
                               relief="raised",
                               bd=2,
                               padx=10,
                               pady=5,
                               command=lambda: self.add_goal_row(team_suffix, period_key, primary_color, text_color))
        add_button.pack()
        # Сохраняем ссылки на структуры данных для дальнейшего доступа
        entries_key = f'goals_entries_{team_suffix}_{period_key}'
        if not hasattr(self, entries_key):
            setattr(self, entries_key, [])

    def add_goal_row(self, team_suffix, period_key, primary_color, text_color):
        """Добавление дополнительной строки для ввода гола"""
        entries_key = f'goals_entries_{team_suffix}_{period_key}'
        if not hasattr(self, entries_key):
            return

        entries_list = getattr(self, entries_key)

        # Находим родительский контейнер
        for widget in self.root.winfo_children():
            if isinstance(widget, ttk.Notebook) and widget == self.inner_notebook:
                # Находим нужный период
                for period_frame in widget.winfo_children():
                    if hasattr(period_frame, 'winfo_children'):
                        # Здесь нужно найти конкретную таблицу и добавить строку
                        # Это требует более сложной логики, но для простоты можно обновить весь интерфейс
                        pass

    def create_penalties_tab(self):
        """Создание вкладки с удалениями матча"""
        penalties_frame = ttk.Frame(self.inner_notebook, style="Modern.TFrame")
        self.inner_notebook.add(penalties_frame, text="🔴 Удаления")

        # Создаем основной Notebook для разделения на гостей и хозяев
        self.penalties_main_notebook = ttk.Notebook(penalties_frame, style="Modern.TNotebook")
        self.penalties_main_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Вкладка для удалений гостей
        self.create_team_penalties_tab("Гости", "1")

        # Вкладка для удалений хозяев
        self.create_team_penalties_tab("Хозяева", "2")

    def create_team_penalties_tab(self, team_name, team_suffix):
        """Создание вкладки с удалениями для команды"""
        team_frame = ttk.Frame(self.penalties_main_notebook, style="Modern.TFrame")
        self.penalties_main_notebook.add(team_frame, text=f"🔴 Удаления {team_name}")

        # Создаем Notebook для периодов внутри вкладки команды
        periods_notebook = ttk.Notebook(team_frame, style="Modern.TNotebook")
        periods_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Сохраняем ссылку на Notebook периодов для этой команды
        setattr(self, f'penalties_periods_notebook_{team_suffix}', periods_notebook)

        # Определяем цветовую схему в зависимости от команды
        if team_name == "Гости":
            primary_color = self.nhl_primary  # Синий для гостей
            text_color = "white"
            bg_color = self.nhl_primary_light
        else:  # Хозяева
            primary_color = self.nhl_accent  # Красный для хозяев
            text_color = "white"
            bg_color = "#e02040"  # Светло-красный

        # Создаем вкладки для каждого периода
        periods = ["1-ый период", "2-ой период", "3-ий период", "Овертайм"]
        period_keys = ["period1", "period2", "period3", "overtime"]

        for period_name, period_key in zip(periods, period_keys):
            period_frame = ttk.Frame(periods_notebook, style="Modern.TFrame")
            periods_notebook.add(period_frame, text=period_name)

            # Создаем таблицу для удалений в этом периоде
            self.create_penalties_table(period_frame, team_suffix, period_key, primary_color, text_color)

    def create_penalties_table(self, parent, team_suffix, period_key, primary_color, text_color):
        """Создание таблицы для ввода удалений"""
        # Основной контейнер для центрирования
        main_container = tk.Frame(parent, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Контейнер для центрирования таблицы
        center_container = tk.Frame(main_container, bg=self.bg_color)
        center_container.place(relx=0.5, rely=0.5, anchor="center")

        # Заголовок периода
        period_names = {
            "period1": "1-ый период",
            "period2": "2-ой период",
            "period3": "3-ий период",
            "overtime": "Овертайм"
        }

        period_label = tk.Label(center_container,
                                text=period_names.get(period_key, "Период"),
                                font=self.header_font,
                                fg=primary_color,
                                bg=self.bg_color)
        period_label.pack(pady=(0, 15))

        # Рамка вокруг таблицы
        table_frame = tk.Frame(center_container,
                               bg=primary_color,
                               bd=2,
                               relief="solid")
        table_frame.pack(padx=20, pady=10)

        # Создаем Canvas для таблицы с фиксированной высотой
        canvas = tk.Canvas(table_frame,
                           bg="white",
                           highlightthickness=0,
                           height=310,
                           width=510)  # Увеличили ширину для размещения кнопок

        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=canvas.yview,
                                  style="Modern.Vertical.TScrollbar")

        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Определяем цвет фона для кнопок
        if team_suffix == "1":
            btn_bg_color = self.nhl_primary_light
        else:  # Хозяева
            btn_bg_color = "#e02040"  # Светло-красный

        # Заголовки столбцов с кнопкой
        columns = [
            ("Время", "time", 8),
            ("Игрок", "player", 20),
            ("", "player_btn", 2),  # Кнопка выбора игрока
            ("Длительность", "duration", 12),
            ("Причина", "reason", 25)
        ]

        # Создаем заголовки
        for col_idx, (col_name, _, width) in enumerate(columns):
            if col_name:  # Пропускаем заголовки для кнопок
                header = tk.Label(scrollable_frame,
                                  text=col_name,
                                  font=("Segoe UI", 9, "bold"),
                                  bg=primary_color,
                                  fg=text_color,
                                  width=width,
                                  relief="raised",
                                  bd=1)
                header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")
            else:
                # Пустая ячейка для кнопок
                header = tk.Label(scrollable_frame,
                                  text="",
                                  bg=primary_color,
                                  fg=text_color,
                                  width=width,
                                  relief="raised",
                                  bd=1)
                header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")

        # Инициализируем структуру для хранения Entry и Combobox виджетов
        entries_key = f'penalties_entries_{team_suffix}_{period_key}'
        if not hasattr(self, entries_key):
            setattr(self, entries_key, [])

        entries_list = getattr(self, entries_key)
        entries_list.clear()

        # Количество строк для удалений (максимум 10 на период)
        num_rows = 10

        # Создаем строки с Entry, Combobox и кнопками
        for row_idx in range(1, num_rows + 1):
            row_entries = {}
            row_buttons = {}

            for col_idx, (col_name, var_name, width) in enumerate(columns):
                if col_name == "Длительность":  # Combobox для длительности
                    combo_var = tk.StringVar(value="2")
                    combo = ttk.Combobox(scrollable_frame,
                                         textvariable=combo_var,
                                         values=self.penalty_durations,
                                         state="readonly",
                                         width=width - 2,
                                         font=self.normal_font)
                    combo.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew", ipady=2)
                    row_entries[var_name] = combo_var

                elif col_name == "Причина":  # Combobox для причины
                    combo_var = tk.StringVar(value="Tripping")
                    combo = ttk.Combobox(scrollable_frame,
                                         textvariable=combo_var,
                                         values=self.penalty_reasons,
                                         state="readonly",
                                         width=width - 2,
                                         font=self.normal_font)
                    combo.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew", ipady=2)
                    row_entries[var_name] = combo_var

                elif "btn" in var_name:  # Это кнопка выбора игрока
                    btn = tk.Button(scrollable_frame,
                                    text="👥",
                                    font=("Segoe UI", 9),
                                    bg=primary_color,
                                    fg=text_color,
                                    activebackground=btn_bg_color,
                                    activeforeground=text_color,
                                    relief="raised",
                                    bd=1,
                                    width=2,
                                    command=lambda ts=team_suffix, ri=row_idx:
                                    self.select_player_for_penalty(ts, ri))
                    btn.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew")
                    row_buttons[var_name] = btn

                else:  # Используем Entry для остальных полей
                    entry_var = tk.StringVar(value="")
                    entry = tk.Entry(scrollable_frame,
                                     textvariable=entry_var,
                                     width=width,
                                     font=("Consolas", 9),
                                     bg="white" if row_idx % 2 == 0 else "#f5f5f5",
                                     relief="solid",
                                     bd=1)
                    entry.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew")

                    # Пример заполнения для первых строк
                    if row_idx <= 3 and col_name == "Время":
                        entry_var.set(f"{row_idx}:{row_idx * 10:02d}")
                    elif row_idx <= 3 and col_name == "Игрок":
                        entry_var.set(f"Игрок {row_idx}")

                    row_entries[var_name] = entry_var

            # Сохраняем кнопки отдельно
            setattr(self, f'penalty_buttons_{team_suffix}_{period_key}_{row_idx}', row_buttons)
            entries_list.append(row_entries)

        # Настраиваем веса колонок
        for col_idx in range(len(columns)):
            scrollable_frame.grid_columnconfigure(col_idx, weight=1)

        # Упаковываем canvas и scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопка для добавления дополнительной строки
        button_container = tk.Frame(center_container, bg=self.bg_color)
        button_container.pack(pady=(15, 0))

        add_button = tk.Button(button_container,
                               text="➕ Добавить строку для удаления",
                               font=self.normal_font,
                               bg=primary_color,
                               fg=text_color,
                               activebackground=btn_bg_color,
                               activeforeground=text_color,
                               relief="raised",
                               bd=2,
                               padx=10,
                               pady=5,
                               command=lambda: self.add_penalty_row(team_suffix, period_key, primary_color, text_color))
        add_button.pack()
        # Сохраняем ссылки на структуры данных для дальнейшего доступа
        entries_key = f'goals_entries_{team_suffix}_{period_key}'
        if not hasattr(self, entries_key):
            setattr(self, entries_key, [])

    def select_player_from_roster(self, team_suffix, player_type, row_idx):
        """Выбор игрока из роста команды для голов"""
        # Определяем команду
        if team_suffix == "1":
            team = self.team1_combo.get() if hasattr(self, 'team1_combo') else ""
        else:
            team = self.team2_combo.get() if hasattr(self, 'team2_combo') else ""

        if not team:
            self.set_status("⚠️ Сначала выберите команду в основной информации", "warning")
            return

        # Получаем рост команды
        roster = self.team_rosters.get(team, [])

        if not roster:
            self.set_status(f"⚠️ В ростере команды {team} нет игроков", "warning")
            return

        # Создаем диалог выбора игрока
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Выбор игрока ({team})")
        dialog.geometry("500x400")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Заголовок
        title_label = tk.Label(dialog,
                               text=f"Выберите игрока ({player_type}):",
                               font=self.header_font,
                               fg=self.nhl_primary,
                               bg=self.bg_color)
        title_label.pack(pady=(10, 5))

        # Treeview для отображения игроков
        columns = ["#", "Имя", "Позиция"]
        col_widths = {"#": 50, "Имя": 250, "Позиция": 80}

        tree_frame, tree = self.create_modern_treeview(dialog, columns, col_widths, height=10)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Заполняем таблицу игроками
        for i, player in enumerate(roster):
            values = [
                player.get('number', ''),
                player.get('name', ''),
                player.get('position', '')
            ]
            tree.insert("", "end", iid=str(i), values=values)

        def on_select():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Внимание", "Выберите игрока!")
                return

            player_index = int(selection[0])
            selected_player = roster[player_index]
            player_name = selected_player.get('name', '')

            # ВАЖНО: Получаем правильный Notebook периодов для этой команды
            periods_notebook = getattr(self, f'goals_periods_notebook_{team_suffix}', None)

            if periods_notebook:
                # Определяем активную вкладку периода
                try:
                    current_tab_index = periods_notebook.index(periods_notebook.select())
                    periods = ["period1", "period2", "period3", "overtime"]

                    if 0 <= current_tab_index < len(periods):
                        period_key = periods[current_tab_index]
                        entries_key = f'goals_entries_{team_suffix}_{period_key}'

                        if hasattr(self, entries_key):
                            entries_list = getattr(self, entries_key)
                            if row_idx - 1 < len(entries_list):
                                row_entries = entries_list[row_idx - 1]

                                # Обновляем соответствующее поле
                                if player_type in row_entries:
                                    row_entries[player_type].set(player_name)
                                    self.set_status(f"✅ Игрок {player_name} выбран как {player_type}", "success")
                except Exception as e:
                    self.set_status(f"⚠️ Ошибка при выборе периода: {str(e)}", "warning")

            dialog.destroy()

        # Кнопки
        button_frame = tk.Frame(dialog, bg=self.bg_color)
        button_frame.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(button_frame,
                   text="✅ Выбрать",
                   style="Success.TButton",
                   command=on_select).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def select_player_for_penalty(self, team_suffix, row_idx):
        """Выбор игрока из роста команды для удалений"""
        # Определяем команду
        if team_suffix == "1":
            team = self.team1_combo.get() if hasattr(self, 'team1_combo') else ""
        else:
            team = self.team2_combo.get() if hasattr(self, 'team2_combo') else ""

        if not team:
            self.set_status("⚠️ Сначала выберите команду в основной информации", "warning")
            return

        # Получаем рост команды
        roster = self.team_rosters.get(team, [])

        if not roster:
            self.set_status(f"⚠️ В ростере команды {team} нет игроков", "warning")
            return

        # Создаем диалог выбора игрока
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Выбор игрока ({team})")
        dialog.geometry("500x400")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Заголовок
        title_label = tk.Label(dialog,
                               text="Выберите игрока для удаления:",
                               font=self.header_font,
                               fg=self.nhl_primary,
                               bg=self.bg_color)
        title_label.pack(pady=(10, 5))

        # Treeview для отображения игроков
        columns = ["#", "Имя", "Позиция"]
        col_widths = {"#": 50, "Имя": 250, "Позиция": 80}

        tree_frame, tree = self.create_modern_treeview(dialog, columns, col_widths, height=10)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Заполняем таблицу игроками
        for i, player in enumerate(roster):
            values = [
                player.get('number', ''),
                player.get('name', ''),
                player.get('position', '')
            ]
            tree.insert("", "end", iid=str(i), values=values)

        def on_select():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Внимание", "Выберите игрока!")
                return

            player_index = int(selection[0])
            selected_player = roster[player_index]
            player_name = selected_player.get('name', '')

            # ВАЖНО: Получаем правильный Notebook периодов для этой команды
            periods_notebook = getattr(self, f'penalties_periods_notebook_{team_suffix}', None)

            if periods_notebook:
                # Определяем активную вкладку периода
                try:
                    current_tab_index = periods_notebook.index(periods_notebook.select())
                    periods = ["period1", "period2", "period3", "overtime"]

                    if 0 <= current_tab_index < len(periods):
                        period_key = periods[current_tab_index]
                        entries_key = f'penalties_entries_{team_suffix}_{period_key}'

                        if hasattr(self, entries_key):
                            entries_list = getattr(self, entries_key)
                            if row_idx - 1 < len(entries_list):
                                row_entries = entries_list[row_idx - 1]

                                # Обновляем поле игрока
                                if 'player' in row_entries:
                                    row_entries['player'].set(player_name)
                                    self.set_status(f"✅ Игрок {player_name} выбран для удаления", "success")
                except Exception as e:
                    self.set_status(f"⚠️ Ошибка при выборе периода: {str(e)}", "warning")

            dialog.destroy()

        # Кнопки
        button_frame = tk.Frame(dialog, bg=self.bg_color)
        button_frame.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(button_frame,
                   text="✅ Выбрать",
                   style="Success.TButton",
                   command=on_select).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def add_penalty_row(self, team_suffix, period_key, primary_color, text_color):
        """Добавление дополнительной строки для ввода удаления"""
        entries_key = f'penalties_entries_{team_suffix}_{period_key}'
        if not hasattr(self, entries_key):
            return

        entries_list = getattr(self, entries_key)

        # В реальном приложении здесь должна быть логика для добавления строки в существующую таблицу
        # Для упрощения просто выводим сообщение
        self.set_status("Для добавления строки перезагрузите форму", "info")

    def create_player_stats_tab_for_team(self, team_name, team_suffix):
        """Создание вкладки с таблицей статистики игроков для команды"""
        frame = ttk.Frame(self.inner_notebook, style="Modern.TFrame")
        self.inner_notebook.add(frame, text=f"👥 Статистика игроков {team_name}")

        # Определяем цветовую схему в зависимости от команды
        if team_name == "Гости":
            primary_color = self.nhl_primary  # Синий для гостей
            text_color = "white"
            btn_bg_color = self.nhl_primary_light  # Используем для activebackground
        else:  # Хозяева
            primary_color = self.nhl_accent  # Красный для хозяев
            text_color = "white"
            btn_bg_color = "#e02040"  # Светло-красный

        # Заголовок с цветом команды
        header_frame = tk.Frame(frame, bg=primary_color, height=50)
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.pack_propagate(False)

        header_label = tk.Label(header_frame,
                                text=f"Статистика игроков - {team_name}",
                                font=self.header_font,
                                fg=text_color,
                                bg=primary_color)
        header_label.pack(expand=True)

        # Создаем Notebook для разделения на вратарей и полевых игроков
        team_notebook = ttk.Notebook(frame, style="Modern.TNotebook")
        team_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # ВКЛАДКА ДЛЯ ПОЛЕВЫХ ИГРОКОВ
        player_frame = ttk.Frame(team_notebook, style="Modern.TFrame")
        team_notebook.add(player_frame, text="🏒 Полевые игроки")

        # Заголовок таблицы полевых игроков
        player_header = tk.Label(player_frame,
                                 text="Статистика полевых игроков",
                                 font=self.header_font,
                                 fg=primary_color,
                                 bg=self.bg_color)
        player_header.pack(pady=(10, 15))

        # Описание с инструкцией
        player_desc = tk.Label(player_frame,
                               text="Нажмите кнопку 👤 рядом с полем 'Имя' для выбора игрока из роста команды",
                               font=self.small_font,
                               fg=self.text_color,
                               bg=self.bg_color)
        player_desc.pack(pady=(0, 15))

        # Основной контейнер для центрирования таблицы полевых игроков
        player_main_container = tk.Frame(player_frame, bg=self.bg_color)
        player_main_container.pack(fill="both", expand=True)

        # Внутренний контейнер для центрирования таблицы полевых игроков
        player_inner_container = tk.Frame(player_main_container, bg=self.bg_color)
        player_inner_container.place(relx=0.5, rely=0.5, anchor="center")

        # Рамка вокруг таблицы с цветом команды
        player_table_frame = tk.Frame(player_inner_container,
                                      bg=primary_color,
                                      bd=2,
                                      relief="solid")
        player_table_frame.pack(padx=20, pady=10)

        # Создаем Canvas и Scrollbar внутри цветной рамки
        canvas = tk.Canvas(player_table_frame,
                           bg="white",
                           highlightthickness=0,
                           height=500,
                           width=810)  # Увеличили ширину для кнопки

        scrollbar = ttk.Scrollbar(player_table_frame,
                                  orient="vertical",
                                  command=canvas.yview,
                                  style="Modern.Vertical.TScrollbar")

        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Создаем таблицу полевых игроков (Grid из Entry виджетов и кнопок)
        player_columns = [
            ("#", "number", 5),
            ("Name", "name", 20),
            ("", "name_btn", 2),  # Кнопка выбора игрока
            ("POS", "pos", 5),
            ("G", "goals", 5),
            ("A", "assists", 5),
            ("P", "points", 5),
            ("SOG", "shots", 5),
            ("TOI", "toi", 8),
            ("Shift", "shift", 5),
            ("+/-", "plus_minus", 5),
            ("PIM", "pim", 5),
            ("BLK", "blocks", 5),
            ("Hits", "hits", 5),
            ("GV", "giveaways", 5),
            ("TK", "takeaways", 5),
            ("FO%", "faceoff_percent", 5)
        ]

        # Создаем заголовки столбцов для полевых игроков
        for col_idx, (col_name, _, width) in enumerate(player_columns):
            if col_name:  # Пропускаем заголовки для кнопок
                header = tk.Label(scrollable_frame,
                                  text=col_name,
                                  font=("Segoe UI", 9, "bold"),
                                  bg=primary_color,
                                  fg=text_color,
                                  width=width,
                                  relief="raised",
                                  bd=1)
                header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")
            else:
                # Пустая ячейка для кнопок
                header = tk.Label(scrollable_frame,
                                  text="",
                                  bg=primary_color,
                                  fg=text_color,
                                  width=width,
                                  relief="raised",
                                  bd=1)
                header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")

        # Инициализируем структуру для хранения данных игроков и кнопок
        if not hasattr(self, f'player_stats_entries_{team_suffix}'):
            setattr(self, f'player_stats_entries_{team_suffix}', [])

        if not hasattr(self, f'player_stats_buttons_{team_suffix}'):
            setattr(self, f'player_stats_buttons_{team_suffix}', [])

        player_entries = getattr(self, f'player_stats_entries_{team_suffix}')
        player_buttons = getattr(self, f'player_stats_buttons_{team_suffix}')
        player_entries.clear()
        player_buttons.clear()

        # Количество строк для полевых игроков (по умолчанию 18)
        num_player_rows = 18

        # Создаем строки с Entry виджетами и кнопками для полевых игроков
        for row_idx in range(1, num_player_rows + 1):
            row_entries = {}
            row_buttons = {}

            for col_idx, (col_name, var_name, width) in enumerate(player_columns):
                if "btn" in var_name:  # Это кнопка выбора игрока
                    btn = tk.Button(scrollable_frame,
                                    text="👤",
                                    font=("Segoe UI", 9),
                                    bg=primary_color,
                                    fg=text_color,
                                    activebackground=btn_bg_color,
                                    activeforeground=text_color,
                                    relief="raised",
                                    bd=1,
                                    width=2,
                                    command=lambda ts=team_suffix, ri=row_idx:
                                    self.select_player_for_stats(ts, ri))
                    btn.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew")
                    row_buttons[var_name] = btn

                else:  # Используем Entry для остальных полей
                    # Создаем Entry
                    entry_var = tk.StringVar(value="")
                    entry = tk.Entry(scrollable_frame,
                                     textvariable=entry_var,
                                     width=width,
                                     font=("Consolas", 9),
                                     bg="white" if row_idx % 2 == 0 else "#f5f5f5",
                                     relief="solid",
                                     bd=1,
                                     justify="center")
                    entry.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew")

                    # Для первых трех строк установим примерные значения
                    if row_idx <= 3:
                        if col_name == "#":  # Номер
                            entry_var.set(str(row_idx * 11))
                        elif col_name == "Name":  # Имя
                            entry_var.set(f"Игрок {row_idx}")
                            # Добавляем подсказку
                            entry.config(fg="gray")
                            entry.insert(tk.END, " (нажмите 👤 для выбора)")
                        elif col_name == "POS":  # Позиция
                            positions = ["C", "LW", "RW", "D", "D"]
                            entry_var.set(positions[(row_idx - 1) % len(positions)])

                    row_entries[var_name] = entry_var

            player_entries.append(row_entries)
            player_buttons.append(row_buttons)

        # Настраиваем веса колонок для полевых игроков
        for col_idx in range(len(player_columns)):
            scrollable_frame.grid_columnconfigure(col_idx, weight=1)

        # Упаковываем canvas и scrollbar для полевых игроков
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопка для автозаполнения полевых игроков из роста команды
        player_button_frame = tk.Frame(player_frame, bg=self.bg_color)
        player_button_frame.pack(pady=10)

        fill_player_button = tk.Button(player_button_frame,
                                       text=f"📋 Заполнить полевых игроков из роста {team_name}",
                                       font=self.normal_font,
                                       bg=primary_color,
                                       fg=text_color,
                                       activebackground=btn_bg_color,
                                       activeforeground=text_color,
                                       relief="raised",
                                       bd=2,
                                       padx=10,
                                       pady=5,
                                       command=lambda ts=team_suffix: self.fill_players_from_roster(ts))

        fill_player_button.bind("<Enter>", lambda e, b=fill_player_button, pc=primary_color, bc=btn_bg_color:
        b.config(bg=bc))
        fill_player_button.bind("<Leave>", lambda e, b=fill_player_button, pc=primary_color:
        b.config(bg=pc))

        fill_player_button.pack()

        # ВКЛАДКА ДЛЯ ВРАТАРЕЙ
        goalie_frame = ttk.Frame(team_notebook, style="Modern.TFrame")
        team_notebook.add(goalie_frame, text="🥅 Вратари")

        # Заголовок таблицы вратарей
        goalie_header = tk.Label(goalie_frame,
                                 text="Статистика вратарей",
                                 font=self.header_font,
                                 fg=primary_color,
                                 bg=self.bg_color)
        goalie_header.pack(pady=(10, 15))

        # Описание с инструкцией
        goalie_desc = tk.Label(goalie_frame,
                               text="Нажмите кнопку 👤 рядом с полем 'Имя' для выбора вратаря из роста команды",
                               font=self.small_font,
                               fg=self.text_color,
                               bg=self.bg_color)
        goalie_desc.pack(pady=(0, 10))

        # Основной контейнер для центрирования таблицы вратарей
        goalie_main_container = tk.Frame(goalie_frame, bg=self.bg_color)
        goalie_main_container.pack(fill="both", expand=True)

        # Внутренний контейнер для центрирования таблицы вратарей
        goalie_inner_container = tk.Frame(goalie_main_container, bg=self.bg_color)
        goalie_inner_container.place(relx=0.5, rely=0.5, anchor="center")

        # Рамка вокруг таблицы вратарей с цветом команды
        goalie_table_frame = tk.Frame(goalie_inner_container,
                                      bg=primary_color,
                                      bd=2,
                                      relief="solid")
        goalie_table_frame.pack(padx=20, pady=10)

        # Создаем Canvas и Scrollbar для таблицы вратарей
        goalie_canvas = tk.Canvas(goalie_table_frame,
                                  bg="white",
                                  highlightthickness=0,
                                  height=75,
                                  width=820)  # Увеличили ширину для кнопки

        goalie_h_scrollbar = ttk.Scrollbar(goalie_table_frame,
                                           orient="horizontal",
                                           command=goalie_canvas.xview,
                                           style="Modern.Horizontal.TScrollbar")

        goalie_v_scrollbar = ttk.Scrollbar(goalie_table_frame,
                                           orient="vertical",
                                           command=goalie_canvas.yview,
                                           style="Modern.Vertical.TScrollbar")

        goalie_scrollable_frame = tk.Frame(goalie_canvas, bg="white")

        goalie_scrollable_frame.bind(
            "<Configure>",
            lambda e: goalie_canvas.configure(scrollregion=goalie_canvas.bbox("all"))
        )

        goalie_canvas.create_window((0, 0), window=goalie_scrollable_frame, anchor="nw")
        goalie_canvas.configure(xscrollcommand=goalie_h_scrollbar.set, yscrollcommand=goalie_v_scrollbar.set)

        # Создаем таблицу вратарей (Grid из Entry виджетов и кнопок)
        goalie_columns = [
            ("#", "number", 5),
            ("Name", "name", 20),
            ("", "name_btn", 2),  # Кнопка выбора вратаря
            ("GP", "games", 5),
            ("W", "wins", 5),
            ("L", "losses", 5),
            ("OT", "overtime_losses", 5),
            ("SA", "shots_against", 6),
            ("SV", "saves", 6),
            ("GA", "goals_against", 5),
            ("PPG", "powerplay_goals", 5),
            ("SHG", "shorthanded_goals", 5),
            ("TOI", "time_on_ice", 8),
            ("SO", "shutouts", 5),
            ("G", "goals", 5),
            ("A", "assists", 5),
            ("P", "points", 5)
        ]

        # Создаем заголовки столбцов для вратарей
        for col_idx, (col_name, _, width) in enumerate(goalie_columns):
            if col_name:  # Пропускаем заголовки для кнопок
                header = tk.Label(goalie_scrollable_frame,
                                  text=col_name,
                                  font=("Segoe UI", 9, "bold"),
                                  bg=primary_color,
                                  fg=text_color,
                                  width=width,
                                  relief="raised",
                                  bd=1)
                header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")
            else:
                # Пустая ячейка для кнопок
                header = tk.Label(goalie_scrollable_frame,
                                  text="",
                                  bg=primary_color,
                                  fg=text_color,
                                  width=width,
                                  relief="raised",
                                  bd=1)
                header.grid(row=0, column=col_idx, padx=1, pady=1, sticky="ew")

        # Инициализируем структуру для хранения данных вратарей
        if not hasattr(self, f'goalie_stats_entries_{team_suffix}'):
            setattr(self, f'goalie_stats_entries_{team_suffix}', [])

        if not hasattr(self, f'goalie_stats_buttons_{team_suffix}'):
            setattr(self, f'goalie_stats_buttons_{team_suffix}', [])

        goalie_entries = getattr(self, f'goalie_stats_entries_{team_suffix}')
        goalie_buttons = getattr(self, f'goalie_stats_buttons_{team_suffix}')
        goalie_entries.clear()
        goalie_buttons.clear()

        # Количество строк для вратарей (по умолчанию 2)
        num_goalie_rows = 2

        # Создаем строки с Entry виджетами и кнопками для вратарей
        for row_idx in range(1, num_goalie_rows + 1):
            row_entries = {}
            row_buttons = {}

            for col_idx, (col_name, var_name, width) in enumerate(goalie_columns):
                if "btn" in var_name:  # Это кнопка выбора вратаря
                    btn = tk.Button(goalie_scrollable_frame,
                                    text="👤",
                                    font=("Segoe UI", 9),
                                    bg=primary_color,
                                    fg=text_color,
                                    activebackground=btn_bg_color,
                                    activeforeground=text_color,
                                    relief="raised",
                                    bd=1,
                                    width=2,
                                    command=lambda ts=team_suffix, ri=row_idx:
                                    self.select_goalie_for_stats(ts, ri))
                    btn.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew")
                    row_buttons[var_name] = btn

                else:  # Используем Entry для остальных полей
                    # Создаем Entry
                    entry_var = tk.StringVar(value="")
                    entry = tk.Entry(goalie_scrollable_frame,
                                     textvariable=entry_var,
                                     width=width,
                                     font=("Consolas", 9),
                                     bg="white" if row_idx % 2 == 0 else "#f5f5f5",
                                     relief="solid",
                                     bd=1,
                                     justify="center")
                    entry.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="ew")

                    # Для первых двух строк установим примерные значения
                    if row_idx <= 2:
                        if col_name == "#":  # Номер
                            entry_var.set(str(30 + row_idx))
                        elif col_name == "Name":  # Имя
                            entry_var.set(f"Вратарь {row_idx}")
                            # Добавляем подсказку
                            entry.config(fg="gray")
                            entry.insert(tk.END, " (нажмите 👤 для выбора)")

                    row_entries[var_name] = entry_var

            goalie_entries.append(row_entries)
            goalie_buttons.append(row_buttons)

        # Настраиваем веса колонок для вратарей
        for col_idx in range(len(goalie_columns)):
            goalie_scrollable_frame.grid_columnconfigure(col_idx, weight=1)

        # Упаковываем canvas и scrollbar для вратарей
        goalie_canvas.grid(row=0, column=0, sticky="nsew")
        goalie_v_scrollbar.grid(row=0, column=1, sticky="ns")
        goalie_h_scrollbar.grid(row=1, column=0, sticky="ew")

        # Настраиваем веса для правильного растягивания
        goalie_table_frame.grid_rowconfigure(0, weight=1)
        goalie_table_frame.grid_columnconfigure(0, weight=1)

        # Кнопка для автозаполнения вратарей из роста команды
        goalie_button_frame = tk.Frame(goalie_frame, bg=self.bg_color)
        goalie_button_frame.pack(pady=10)

        fill_goalie_button = tk.Button(goalie_button_frame,
                                       text=f"📋 Заполнить вратарей из роста {team_name}",
                                       font=self.normal_font,
                                       bg=primary_color,
                                       fg=text_color,
                                       activebackground=btn_bg_color,
                                       activeforeground=text_color,
                                       relief="raised",
                                       bd=2,
                                       padx=10,
                                       pady=5,
                                       command=lambda ts=team_suffix: self.fill_goalies_from_roster(ts))

        fill_goalie_button.bind("<Enter>", lambda e, b=fill_goalie_button, pc=primary_color, bc=btn_bg_color:
        b.config(bg=bc))
        fill_goalie_button.bind("<Leave>", lambda e, b=fill_goalie_button, pc=primary_color:
        b.config(bg=pc))

        fill_goalie_button.pack()

    def select_player_for_stats(self, team_suffix, row_idx):
        """Выбор игрока из роста команды для статистики"""
        # Определяем команду
        if team_suffix == "1":
            team = self.team1_combo.get() if hasattr(self, 'team1_combo') else ""
        else:
            team = self.team2_combo.get() if hasattr(self, 'team2_combo') else ""

        if not team:
            self.set_status("⚠️ Сначала выберите команду в основной информации", "warning")
            return

        # Создаем диалог выбора игрока
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Выбор полевого игрока ({team})")
        dialog.geometry("500x400")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Главный контейнер
        main_container = tk.Frame(dialog, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Заголовок
        title_label = tk.Label(main_container,
                               text=f"Выберите полевого игрока:",
                               font=self.header_font,
                               fg=self.nhl_primary,
                               bg=self.bg_color)
        title_label.pack(pady=(0, 10))

        # Treeview для отображения игроков
        columns = ["#", "Имя", "Позиция", "Рост", "Вес", "Возраст"]
        col_widths = {"#": 50, "Имя": 150, "Позиция": 70, "Рост": 60, "Вес": 60, "Возраст": 60}

        tree_container, tree = self.create_modern_treeview(main_container, columns, col_widths, height=10)
        tree_container.pack(fill="both", expand=True, pady=(0, 10))

        # Заполняем таблицу полевыми игроками
        roster = self.team_rosters.get(team, [])

        for i, player in enumerate(roster):
            values = [
                player.get('number', ''),
                player.get('name', ''),
                player.get('position', ''),
                player.get('height', ''),
                player.get('weight', ''),
                player.get('age', '')
            ]
            tree.insert("", "end", iid=str(i), values=values)

        def on_select():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Внимание", "Выберите игрока!")
                return

            player_index = int(selection[0])
            if player_index < len(roster):
                selected_player = roster[player_index]

                # Получаем записи для этой команды
                player_entries = getattr(self, f'player_stats_entries_{team_suffix}', [])

                if row_idx - 1 < len(player_entries):
                    entries = player_entries[row_idx - 1]

                    # Заполняем базовые данные игрока
                    entries.get('number', tk.StringVar()).set(selected_player.get('number', ''))
                    entries.get('name', tk.StringVar()).set(selected_player.get('name', ''))
                    entries.get('pos', tk.StringVar()).set(selected_player.get('position', ''))

                    # Для остальных полей устанавливаем "0"
                    for key in ['goals', 'assists', 'points', 'shots', 'pim', 'blocks',
                                'hits', 'giveaways', 'takeaways']:
                        if key in entries:
                            entries[key].set("0")

                    # Поля, которые могут быть пустыми
                    for key in ['toi', 'shift', 'plus_minus', 'faceoff_percent']:
                        if key in entries:
                            entries[key].set("")

                    self.set_status(f"✅ Игрок {selected_player.get('name', '')} добавлен в статистику", "success")

            dialog.destroy()

        # Кнопки
        button_frame = tk.Frame(main_container, bg=self.bg_color)
        button_frame.pack(fill="x")

        ttk.Button(button_frame,
                   text="✅ Выбрать",
                   style="Success.TButton",
                   command=on_select).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def select_goalie_for_stats(self, team_suffix, row_idx):
        """Выбор вратаря из роста команды для статистики"""
        # Определяем команду
        if team_suffix == "1":
            team = self.team1_combo.get() if hasattr(self, 'team1_combo') else ""
        else:
            team = self.team2_combo.get() if hasattr(self, 'team2_combo') else ""

        if not team:
            self.set_status("⚠️ Сначала выберите команду в основной информации", "warning")
            return

        # Создаем диалог выбора вратаря
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Выбор вратаря ({team})")
        dialog.geometry("500x400")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Главный контейнер
        main_container = tk.Frame(dialog, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Заголовок
        title_label = tk.Label(main_container,
                               text=f"Выберите вратаря:",
                               font=self.header_font,
                               fg=self.nhl_primary,
                               bg=self.bg_color)
        title_label.pack(pady=(0, 10))

        # Treeview для отображения вратарей
        columns = ["#", "Имя", "Стиль", "Рост", "Вес", "Возраст"]
        col_widths = {"#": 50, "Имя": 150, "Стиль": 100, "Рост": 60, "Вес": 60, "Возраст": 60}

        tree_container, tree = self.create_modern_treeview(main_container, columns, col_widths, height=10)
        tree_container.pack(fill="both", expand=True, pady=(0, 10))

        # Заполняем таблицу вратарями
        goalies = self.team_goalies.get(team, [])

        for i, goalie in enumerate(goalies):
            values = [
                goalie.get('number', ''),
                goalie.get('name', ''),
                goalie.get('style', ''),
                goalie.get('height', ''),
                goalie.get('weight', ''),
                goalie.get('age', '')
            ]
            tree.insert("", "end", iid=str(i), values=values)

        def on_select():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Внимание", "Выберите вратаря!")
                return

            goalie_index = int(selection[0])
            if goalie_index < len(goalies):
                selected_goalie = goalies[goalie_index]

                # Получаем записи для вратарей этой команды
                goalie_entries = getattr(self, f'goalie_stats_entries_{team_suffix}', [])

                if row_idx - 1 < len(goalie_entries):
                    entries = goalie_entries[row_idx - 1]

                    # Заполняем базовые данные вратаря
                    entries.get('number', tk.StringVar()).set(selected_goalie.get('number', ''))
                    entries.get('name', tk.StringVar()).set(selected_goalie.get('name', ''))

                    # Для остальных полей устанавливаем "0" или пустые значения
                    for key in ['games', 'wins', 'losses', 'overtime_losses', 'shots_against',
                                'saves', 'goals_against', 'powerplay_goals', 'shorthanded_goals',
                                'shutouts', 'goals', 'assists', 'points']:
                        if key in entries:
                            entries[key].set("0")

                    # Поля, которые могут быть пустыми
                    for key in ['save_percentage', 'goals_against_avg', 'time_on_ice']:
                        if key in entries:
                            entries[key].set("")

                    self.set_status(f"✅ Вратарь {selected_goalie.get('name', '')} добавлен в статистику", "success")

            dialog.destroy()

        # Кнопки
        button_frame = tk.Frame(main_container, bg=self.bg_color)
        button_frame.pack(fill="x")

        ttk.Button(button_frame,
                   text="✅ Выбрать",
                   style="Success.TButton",
                   command=on_select).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def fill_players_from_roster(self, team_suffix):
        """Заполнение таблицы игроков данными из роста команды"""
        # Определяем команду
        if team_suffix == "1":
            team = self.team1_combo.get() if hasattr(self, 'team1_combo') else ""
        else:
            team = self.team2_combo.get() if hasattr(self, 'team2_combo') else ""

        if not team:
            self.set_status("⚠️ Сначала выберите команду", "warning")
            return

        # Получаем записи для этой команды
        player_entries = getattr(self, f'player_stats_entries_{team_suffix}', [])

        # Получаем рост команды
        roster = self.team_rosters.get(team, [])

        # Заполняем первые строки данными из роста
        for i, player_data in enumerate(roster[:len(player_entries)]):
            if i < len(player_entries):
                entries = player_entries[i]

                # Заполняем базовые данные игрока
                entries.get('number', tk.StringVar()).set(player_data.get('number', ''))
                entries.get('name', tk.StringVar()).set(player_data.get('name', ''))
                entries.get('pos', tk.StringVar()).set(player_data.get('position', ''))

                # Для остальных полей оставляем "0" или пусто
                for key in ['goals', 'assists', 'points', 'shots', 'pim', 'blocks',
                            'hits', 'giveaways', 'takeaways', 'faceoff_percent']:
                    if key in entries:
                        entries[key].set("0")

                # Поля, которые могут быть пустыми
                for key in ['toi', 'shift', 'plus_minus']:
                    if key in entries:
                        entries[key].set("")

        self.set_status(f"✅ Таблица игроков заполнена данными из роста {team}", "success")

    def fill_goalies_from_roster(self, team_suffix):
        """Заполнение таблицы вратарей данными из роста команды"""
        # Определяем команду
        if team_suffix == "1":
            team = self.team1_combo.get() if hasattr(self, 'team1_combo') else ""
        else:
            team = self.team2_combo.get() if hasattr(self, 'team2_combo') else ""

        if not team:
            self.set_status("⚠️ Сначала выберите команду", "warning")
            return

        # Получаем записи для вратарей этой команды
        goalie_entries = getattr(self, f'goalie_stats_entries_{team_suffix}', [])

        # Получаем рост вратарей команды
        goalies = self.team_goalies.get(team, [])

        # Заполняем строки данными из роста
        for i, goalie_data in enumerate(goalies[:len(goalie_entries)]):
            if i < len(goalie_entries):
                entries = goalie_entries[i]

                # Заполняем базовые данные вратаря
                entries.get('number', tk.StringVar()).set(goalie_data.get('number', ''))
                entries.get('name', tk.StringVar()).set(goalie_data.get('name', ''))

                # Для остальных полей оставляем "0" или пусто
                for key in ['games', 'wins', 'losses', 'overtime_losses', 'shots_against',
                            'saves', 'save_percentage', 'goals_against', 'goals_against_avg',
                            'powerplay_goals', 'shorthanded_goals', 'shutouts', 'goals',
                            'assists', 'points']:
                    if key in entries:
                        entries[key].set("0" if key not in ['save_percentage', 'goals_against_avg'] else "")

                # Поля, которые могут быть пустыми
                if 'time_on_ice' in entries:
                    entries['time_on_ice'].set("")

        self.set_status(f"✅ Таблица вратарей заполнена данными из роста {team}", "success")

    def create_basic_info_tab(self):
        """Создание вкладки с основной информацией"""
        form_frame = ttk.Frame(self.inner_notebook, style="Modern.TFrame")
        self.inner_notebook.add(form_frame, text="📋 Основная информация")

        # Создаем основную рамку для центрирования с прокруткой
        main_container = ttk.Frame(form_frame, style="Modern.TFrame")
        main_container.pack(expand=True, fill="both", padx=20, pady=20)

        # Создаем Canvas для прокрутки
        canvas = tk.Canvas(main_container, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style="Modern.TFrame")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Центральный контейнер
        center_frame = ttk.Frame(scrollable_frame, style="Modern.TFrame")
        center_frame.pack(expand=True, padx=50)

        # Заголовок
        title_label = ttk.Label(center_frame,
                                text="Основная информация о матче",
                                style="Title.TLabel")
        title_label.pack(pady=(0, 20))

        # Фрейм для формы с использованием grid
        form_container = ttk.Frame(center_frame, style="Modern.TFrame")
        form_container.pack()

        # Настраиваем колонки
        form_container.grid_columnconfigure(0, minsize=200, weight=0)  # Колонка для меток
        form_container.grid_columnconfigure(1, minsize=250, weight=1)  # Колонка для полей ввода

        # Создаем все виджеты
        row = 0

        # Дата матча
        ttk.Label(form_container, text="Дата матча (ГГГГ-ММ-ДД):",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.date_entry = ttk.Entry(form_container, font=self.normal_font)
        self.date_entry.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        row += 1

        # Гости
        ttk.Label(form_container, text="Гости:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.team1_combo = ttk.Combobox(form_container, values=self.teams,
                                        state="readonly", font=self.normal_font)
        self.team1_combo.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        self.team1_combo.current(0)
        row += 1

        # Хозяева
        ttk.Label(form_container, text="Хозяева:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.team2_combo = ttk.Combobox(form_container, values=self.teams,
                                        state="readonly", font=self.normal_font)
        self.team2_combo.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        self.team2_combo.current(1)
        row += 1

        # Тренер гостей
        ttk.Label(form_container, text="Тренер гостей:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.coach1_entry = ttk.Entry(form_container, font=self.normal_font)
        self.coach1_entry.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        row += 1

        # Тренер хозяев
        ttk.Label(form_container, text="Тренер хозяев:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.coach2_entry = ttk.Entry(form_container, font=self.normal_font)
        self.coach2_entry.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        row += 1

        # Город
        ttk.Label(form_container, text="Город:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.city_combo = ttk.Combobox(form_container, values=self.cities,
                                       state="readonly", font=self.normal_font)
        self.city_combo.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        self.city_combo.current(0)
        row += 1

        # Арена
        ttk.Label(form_container, text="Арена:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.arena_combo = ttk.Combobox(form_container, values=self.arenas,
                                        state="readonly", font=self.normal_font)
        self.arena_combo.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        self.arena_combo.current(0)
        row += 1

        # Счет
        ttk.Label(form_container, text="Счет (Гости : Хозяева):",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))

        score_frame = ttk.Frame(form_container, style="Modern.TFrame")
        score_frame.grid(row=row, column=1, sticky="w", pady=8)

        self.score1_var = tk.StringVar(value="0")
        score1_entry = ttk.Entry(score_frame, textvariable=self.score1_var,
                                 width=5, font=self.normal_font, justify="center")
        score1_entry.pack(side="left", padx=2, ipady=4)

        ttk.Label(score_frame, text=" : ", font=self.normal_font).pack(side="left", padx=2)

        self.score2_var = tk.StringVar(value="0")
        score2_entry = ttk.Entry(score_frame, textvariable=self.score2_var,
                                 width=5, font=self.normal_font, justify="center")
        score2_entry.pack(side="left", padx=2, ipady=4)
        row += 1

        # Овертайм
        ttk.Label(form_container, text="Дополнительно:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))

        options_frame = ttk.Frame(form_container, style="Modern.TFrame")
        options_frame.grid(row=row, column=1, sticky="w", pady=8)

        self.overtime_var = tk.BooleanVar(value=False)
        overtime_check = ttk.Checkbutton(options_frame, text="Овертайм",
                                         variable=self.overtime_var)
        overtime_check.pack(side="left", padx=5)

        self.shootout_var = tk.BooleanVar(value=False)
        shootout_check = ttk.Checkbutton(options_frame, text="Буллиты",
                                         variable=self.shootout_var)
        shootout_check.pack(side="left", padx=5)
        row += 1

        # Судьи
        ttk.Label(form_container, text="Судьи (через запятую):",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.referees_entry = ttk.Entry(form_container, font=self.normal_font)
        self.referees_entry.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        row += 1

        # Линейные судьи
        ttk.Label(form_container, text="Линейные судьи (через запятую):",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.linesmen_entry = ttk.Entry(form_container, font=self.normal_font)
        self.linesmen_entry.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        row += 1

        # Не попавшие в заявку Гости (замена Запасные игроки)
        ttk.Label(form_container, text="Не попавшие в заявку Гости:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.not_in_squad1_entry = ttk.Entry(form_container, font=self.normal_font)
        self.not_in_squad1_entry.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        row += 1

        # Не попавшие в заявку Хозяева (замена Запасные игроки)
        ttk.Label(form_container, text="Не попавшие в заявку Хозяева:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="w", pady=8, padx=(0, 15))
        self.not_in_squad2_entry = ttk.Entry(form_container, font=self.normal_font)
        self.not_in_squad2_entry.grid(row=row, column=1, sticky="ew", pady=8, ipady=4)
        row += 1

        # Заметки
        ttk.Label(form_container, text="Заметки о матче:",
                  style="Header.TLabel", anchor="w").grid(row=row, column=0, sticky="nw", pady=8, padx=(0, 15))

        self.notes_text = scrolledtext.ScrolledText(form_container, height=5,
                                                    font=self.normal_font)
        self.notes_text.grid(row=row, column=1, sticky="nsew", pady=8)

        # Настраиваем размеры строк для заметок
        form_container.grid_rowconfigure(row, weight=1)
        row += 1

        # Добавляем заполнитель для лучшего центрирования
        top_spacer = ttk.Frame(scrollable_frame, style="Modern.TFrame", height=20)
        top_spacer.pack(side="top", fill="x")

        bottom_spacer = ttk.Frame(scrollable_frame, style="Modern.TFrame", height=20)
        bottom_spacer.pack(side="bottom", fill="x")

        # Упаковка canvas и scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_team_stats_tab_side_by_side(self):
        """Вкладка для ввода статистики матча - гости слева, хозяева справа"""
        stats_frame = ttk.Frame(self.inner_notebook, style="Modern.TFrame")
        self.inner_notebook.add(stats_frame, text="📊 Статистика матча")

        # Основной контейнер с разделением
        main_container = ttk.Frame(stats_frame, style="Modern.TFrame")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)

        # Гости - левая колонка (синий цвет)
        guest_frame = tk.LabelFrame(main_container,
                                    text=" ГОСТИ ",
                                    font=("Segoe UI", 14, "bold"),
                                    fg=self.nhl_primary,
                                    bg=self.bg_color,
                                    relief="solid",
                                    bd=1)
        guest_frame.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=5)

        # Хозяева - правая колонка (красный цвет)
        home_frame = tk.LabelFrame(main_container,
                                   text=" ХОЗЯЕВА ",
                                   font=("Segoe UI", 14, "bold"),
                                   fg=self.nhl_accent,
                                   bg=self.bg_color,
                                   relief="solid",
                                   bd=1)
        home_frame.pack(side="right", fill="both", expand=True, padx=(10, 0), pady=5)

        # Создаем статистику для гостей
        self.create_team_stats_column(guest_frame, "1")

        # Создаем статистику для хозяев
        self.create_team_stats_column(home_frame, "2")

        # Центральная линия с символикой
        center_frame = ttk.Frame(main_container, style="Modern.TFrame", width=20)
        center_frame.pack(side="left", fill="y", padx=5)

        # Декоративная линия
        separator = ttk.Separator(center_frame, orient="vertical")
        separator.pack(fill="y", expand=True)
        ttk.Label(center_frame, text="VS", font=("Segoe UI", 18, "bold"),
                  foreground=self.nhl_accent, background=self.bg_color).pack(pady=10)

    def create_team_stats_column(self, parent, team_suffix):
        """Создание колонки со статистикой для команды"""

        # Броски по воротам (Shots on Goal)
        self.create_stat_entry_row(parent, "Броски по воротам:", "shots", team_suffix)

        # Процент выигранных вбрасываний (Face-off %)
        self.create_stat_entry_row(parent, "% выигранных вбрасываний:", "faceoff", team_suffix, suffix="%")

        # Процент реализации большинства (Power Play %)
        self.create_stat_entry_row(parent, "% реализации большинства:", "powerplay", team_suffix, suffix="%")

        # Количество силовых приёмов (Hits)
        self.create_stat_entry_row(parent, "Силовые приёмы:", "hits", team_suffix)

        # Заблокированные броски (Blocked Shots)
        self.create_stat_entry_row(parent, "Заблокированные броски:", "blocks", team_suffix)

        # Штрафные минуты (Penalty Minutes)
        self.create_stat_entry_row(parent, "Штрафные минуты:", "penalty_min", team_suffix, suffix="мин")

        # Потери шайбы (Giveaways)
        self.create_stat_entry_row(parent, "Потери шайбы:", "giveaways", team_suffix)

        # Перехваты шайбы (Takeaways)
        self.create_stat_entry_row(parent, "Перехваты шайбы:", "takeaways", team_suffix)

    def create_stat_entry_row(self, parent, label_text, stat_name, team_suffix, suffix=""):
        """Создание строки со статистикой с использованием Entry"""
        row_frame = ttk.Frame(parent, style="Modern.TFrame")
        row_frame.pack(fill="x", pady=8)

        # Метка
        label = ttk.Label(row_frame, text=label_text, style="Header.TLabel", width=25, anchor="w")
        label.pack(side="left", padx=(0, 10))

        # Entry для ввода
        var_name = f"{stat_name}{team_suffix}"
        setattr(self, var_name, tk.StringVar(value="0"))

        entry = ttk.Entry(row_frame, textvariable=getattr(self, var_name),
                          width=12, font=self.normal_font, justify="right")
        entry.pack(side="left")

        # Суффикс (если есть)
        if suffix:
            ttk.Label(row_frame, text=suffix, font=self.normal_font).pack(side="left", padx=(5, 0))

    def create_stat_row(self, parent, label_text, stat_name, team_suffix, from_val, to_val, suffix=""):
        """Создание строки со статистикой"""
        row_frame = ttk.Frame(parent, style="Modern.TFrame")
        row_frame.pack(fill="x", pady=8)

        # Метка
        label = ttk.Label(row_frame, text=label_text, style="Header.TLabel", width=25, anchor="w")
        label.pack(side="left", padx=(0, 10))

        # Поле ввода
        var_name = f"{stat_name}{team_suffix}"
        setattr(self, var_name, tk.IntVar(value=0))

        # Устанавливаем начальное значение 50 для процентов
        if stat_name in ["faceoff", "powerplay"]:
            getattr(self, var_name).set(0)

        # Spinbox для ввода
        spinbox = ttk.Spinbox(row_frame, from_=from_val, to=to_val,
                              textvariable=getattr(self, var_name),
                              width=10, font=self.normal_font)
        spinbox.pack(side="left")

        # Суффикс (если есть)
        if suffix:
            ttk.Label(row_frame, text=suffix, font=self.normal_font).pack(side="left", padx=(5, 0))

    def create_player_stats_tab(self):
        """Вкладка статистики игроков и вратарей с топ-10 рейтингами"""
        frame = ttk.Frame(self.notebook, style="Modern.TFrame")
        self.notebook.add(frame, text="📊 Статистика игроков")

        # Основной контейнер с разделением на верхнюю (топ-10) и нижнюю (полная статистика) части
        main_container = tk.Frame(frame, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Верхняя часть - топ-10 рейтинги
        top_section = tk.Frame(main_container, bg=self.bg_color)
        top_section.pack(fill="x", pady=(0, 15))

        # Заголовок топ-секции
        top_title = tk.Label(top_section,
                             text="⭐ ТОП-10 ИГРОКОВ СЕЗОНА",
                             font=("Segoe UI", 14, "bold"),
                             fg=self.nhl_primary,
                             bg=self.bg_color)
        top_title.pack(pady=(0, 10))

        # Контейнер для топ-рейтингов
        top_ratings_container = tk.Frame(top_section, bg=self.bg_color)
        top_ratings_container.pack(fill="x")

        # Топ-10 по очкам (левая панель)
        self.create_top_points_panel(top_ratings_container)

        # Топ-10 по голам (правая панель)
        self.create_top_goals_panel(top_ratings_container)

        # Разделитель
        separator = ttk.Separator(main_container, orient="horizontal")
        separator.pack(fill="x", pady=10)

        # Создаем Notebook для разделения на игроков и вратарей (нижняя часть)
        player_stats_notebook = ttk.Notebook(main_container, style="Modern.TNotebook")
        player_stats_notebook.pack(fill="both", expand=True, pady=10)

        # Вкладка для статистики полевых игроков
        self.create_field_players_stats_tab(player_stats_notebook)

        # Вкладка для статистики вратарей
        self.create_goalie_stats_integrated_tab(player_stats_notebook)

        # Загружаем начальные данные
        self.refresh_top_players_stats()

    def create_top_points_panel(self, parent):
        """Создание панели с топ-10 игроков по очкам"""
        points_frame = tk.Frame(parent, bg=self.bg_color, relief="solid", bd=1)
        points_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        # Заголовок с иконкой
        header_frame = tk.Frame(points_frame, bg="#27ae60", height=40)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(header_frame,
                 text="🥇 ТОП-10 ПО ОЧКАМ",
                 font=("Segoe UI", 11, "bold"),
                 fg="white",
                 bg="#27ae60").pack(expand=True)

        # Treeview для топ-10
        columns = ["#", "Игрок", "Команда", "Очки", "Голы", "Передачи", "+/-", "СИЧ", "Время"]
        col_widths = {"#": 40, "Игрок": 150, "Команда": 120, "Очки": 50,
                      "Голы": 50, "Передачи": 70, "+/-": 50, "СИЧ": 50, "Время": 70}

        tree_frame, self.top_points_tree = self.create_modern_treeview(points_frame, columns, col_widths, height=12)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Настраиваем колонки
        self.top_points_tree.column("#", anchor="center", width=40)
        self.top_points_tree.column("Игрок", anchor="w", width=150)
        self.top_points_tree.column("Команда", anchor="center", width=120)
        self.top_points_tree.column("Очки", anchor="center", width=50)
        self.top_points_tree.column("Голы", anchor="center", width=50)
        self.top_points_tree.column("Передачи", anchor="center", width=70)
        self.top_points_tree.column("+/-", anchor="center", width=50)
        self.top_points_tree.column("СИЧ", anchor="center", width=50)
        self.top_points_tree.column("Время", anchor="center", width=70)

        # Настраиваем тэги для цветового оформления
        self.top_points_tree.tag_configure('gold', background='#fff9c4')
        self.top_points_tree.tag_configure('silver', background='#f5f5f5')
        self.top_points_tree.tag_configure('bronze', background='#ffecb3')

        # Кнопка под таблицей
        btn_frame = tk.Frame(points_frame, bg=self.bg_color)
        btn_frame.pack(fill="x", padx=5, pady=(0, 5))

        ttk.Button(btn_frame,
                   text="📋 Копировать топ-10",
                   style="Modern.TButton",
                   command=lambda: self.copy_top_players_to_clipboard('points')).pack()

    def create_top_goals_panel(self, parent):
        """Создание панели с топ-10 бомбардиров"""
        goals_frame = tk.Frame(parent, bg=self.bg_color, relief="solid", bd=1)
        goals_frame.pack(side="right", fill="both", expand=True, padx=(5, 0))

        # Заголовок с иконкой
        header_frame = tk.Frame(goals_frame, bg="#e74c3c", height=40)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(header_frame,
                 text="⚽ ТОП-10 БОМБАРДИРОВ",
                 font=("Segoe UI", 11, "bold"),
                 fg="white",
                 bg="#e74c3c").pack(expand=True)

        # Treeview для топ-10 бомбардиров
        columns = ["#", "Игрок", "Команда", "Голы", "Очки", "Броски", "%Т", "ИВБ", "ПБ"]
        col_widths = {"#": 40, "Игрок": 150, "Команда": 120, "Голы": 50,
                      "Очки": 50, "Броски": 60, "%Т": 50, "ИВБ": 50, "ПБ": 50}

        tree_frame, self.top_goals_tree = self.create_modern_treeview(goals_frame, columns, col_widths, height=12)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Настраиваем колонки
        self.top_goals_tree.column("#", anchor="center", width=40)
        self.top_goals_tree.column("Игрок", anchor="w", width=150)
        self.top_goals_tree.column("Команда", anchor="center", width=120)
        self.top_goals_tree.column("Голы", anchor="center", width=50)
        self.top_goals_tree.column("Очки", anchor="center", width=50)
        self.top_goals_tree.column("Броски", anchor="center", width=60)
        self.top_goals_tree.column("%Т", anchor="center", width=50)
        self.top_goals_tree.column("ИВБ", anchor="center", width=50)
        self.top_goals_tree.column("ПБ", anchor="center", width=50)

        # Настраиваем тэги для цветового оформления
        self.top_goals_tree.tag_configure('gold', background='#fff9c4')
        self.top_goals_tree.tag_configure('silver', background='#f5f5f5')
        self.top_goals_tree.tag_configure('bronze', background='#ffecb3')

        # Кнопка под таблицей
        btn_frame = tk.Frame(goals_frame, bg=self.bg_color)
        btn_frame.pack(fill="x", padx=5, pady=(0, 5))

        ttk.Button(btn_frame,
                   text="📋 Копировать топ-10",
                   style="Modern.TButton",
                   command=lambda: self.copy_top_players_to_clipboard('goals')).pack()

    def refresh_top_players_stats(self):
        """Обновление статистики топ-10 игроков"""
        # Собираем статистику всех игроков из всех матчей
        player_stats = self.collect_all_player_stats()

        # Обновляем топ-10 по очкам
        self.update_top_points_table(player_stats)

        # Обновляем топ-10 по голам
        self.update_top_goals_table(player_stats)

        self.set_status("✅ Топ-10 игроков обновлен", "success")

    def collect_all_player_stats(self):
        """Сбор статистики всех игроков из всех матчей"""
        player_stats = {}

        for match in self.matches:
            # Проверяем, есть ли статистика игроков в матче
            if 'player_stats1' not in match and 'player_stats2' not in match:
                continue

            # Обрабатываем игроков гостей
            team1 = match.get('team1', '')
            if 'player_stats1' in match:
                for player_data in match['player_stats1']:
                    self._process_player_data(player_data, team1, player_stats)

            # Обрабатываем игроков хозяев
            team2 = match.get('team2', '')
            if 'player_stats2' in match:
                for player_data in match['player_stats2']:
                    self._process_player_data(player_data, team2, player_stats)

        # После обработки всех матчей, вычисляем дополнительные статистики
        for stats in player_stats.values():
            # Среднее время на льду за игру
            if stats['games'] > 0:
                stats['avg_time_on_ice'] = stats['time_on_ice'] / stats['games']
            else:
                stats['avg_time_on_ice'] = 0

            # Процент реализации бросков
            if stats['shots'] > 0:
                stats['shot_percentage'] = (stats['goals'] / stats['shots']) * 100
            else:
                stats['shot_percentage'] = 0

        return player_stats

    def _process_player_data(self, player_data, team_name, player_stats):
        """Обработка данных одного игрока"""
        name = player_data.get('name', '').strip()
        if not name or name == 'Введите имя лучшего игрока...':
            return

        if name not in player_stats:
            player_stats[name] = {
                'team': team_name,
                'games': 0,
                'goals': 0,
                'assists': 0,
                'points': 0,
                'plus_minus': 0,
                'shots': 0,
                'shot_percentage': 0,
                'time_on_ice': 0,
                'powerplay_goals': 0,
                'shorthanded_goals': 0,
                'game_winning_goals': 0,
                'hits': 0,
                'blocks': 0,
                'giveaways': 0,
                'takeaways': 0,
                'faceoff_wins': 0,
                'faceoff_total': 0,
                'penalty_minutes': 0,
                'position': player_data.get('pos', '')  # Добавляем позицию
            }

        # Увеличиваем счетчик игр
        player_stats[name]['games'] += 1

        # Собираем числовую статистику
        self._add_stat(player_data, player_stats[name], 'goals')
        self._add_stat(player_data, player_stats[name], 'assists')
        self._add_stat(player_data, player_stats[name], 'points')
        self._add_stat(player_data, player_stats[name], 'plus_minus')
        self._add_stat(player_data, player_stats[name], 'shots')
        self._add_stat(player_data, player_stats[name], 'hits')
        self._add_stat(player_data, player_stats[name], 'blocks')
        self._add_stat(player_data, player_stats[name], 'giveaways')
        self._add_stat(player_data, player_stats[name], 'takeaways')
        self._add_stat(player_data, player_stats[name], 'penalty_minutes', 'pim')  # pim -> penalty_minutes

        # Обрабатываем время на льду
        toi = player_data.get('toi', '0:00')
        try:
            if ':' in toi:
                minutes, seconds = map(int, toi.split(':'))
                player_stats[name]['time_on_ice'] += minutes + seconds / 60
        except:
            pass

    def _add_stat(self, player_data, player_stat, stat_key, data_key=None):
        """Добавление статистики"""
        if data_key is None:
            data_key = stat_key

        value = player_data.get(data_key, '0')
        try:
            # Убираем нечисловые символы и конвертируем
            if isinstance(value, str):
                value = value.strip()
                # Убираем проценты и другие символы
                value = ''.join(filter(str.isdigit, value))
                value = int(value) if value else 0
            player_stat[stat_key] += value
        except:
            pass

    def update_top_points_table(self, player_stats):
        """Обновление таблицы топ-10 по очкам"""
        # Очищаем таблицу
        for item in self.top_points_tree.get_children():
            self.top_points_tree.delete(item)

        # Сортируем игроков по очкам
        sorted_players = sorted(player_stats.items(),
                                key=lambda x: (-x[1]['points'], -x[1]['goals'], -x[1]['assists']))

        # Берем топ-10
        top_10_players = sorted_players[:10]

        # Заполняем таблицу
        for i, (player_name, stats) in enumerate(top_10_players):
            # Форматируем среднее время на льду
            avg_toi = stats.get('avg_time_on_ice', 0)
            toi_formatted = f"{int(avg_toi)}:{int((avg_toi % 1) * 60):02d}" if avg_toi > 0 else "0:00"

            # Безопасное форматирование plus_minus
            plus_minus = stats.get('plus_minus', 0)
            try:
                plus_minus_formatted = f"{plus_minus:+}"
            except (ValueError, TypeError):
                plus_minus_formatted = str(plus_minus)

            values = [
                i + 1,  # Место
                player_name[:20],  # Имя (обрезаем если длинное)
                stats['team'][:15],  # Команда
                stats['points'],  # Очки
                stats['goals'],  # Голы
                stats['assists'],  # Передачи
                plus_minus_formatted,  # +/- (безопасно отформатировано)
                stats['shots'],  # Броски (СИЧ)
                toi_formatted  # Среднее время на льду
            ]

            item_id = self.top_points_tree.insert("", "end", values=values)

            # Цветовое оформление для призовых мест
            if i == 0:  # 1 место - золото
                self.top_points_tree.item(item_id, tags=('gold',))
            elif i == 1:  # 2 место - серебро
                self.top_points_tree.item(item_id, tags=('silver',))
            elif i == 2:  # 3 место - бронза
                self.top_points_tree.item(item_id, tags=('bronze',))

    def update_top_goals_table(self, player_stats):
        """Обновление таблицы топ-10 бомбардиров"""
        # Очищаем таблицу
        for item in self.top_goals_tree.get_children():
            self.top_goals_tree.delete(item)

        # Сортируем игроков по голам
        sorted_players = sorted(player_stats.items(),
                                key=lambda x: (-x[1]['goals'], -x[1]['points'], -x[1]['assists']))

        # Берем топ-10
        top_10_scorers = sorted_players[:10]

        # Заполняем таблицу
        for i, (player_name, stats) in enumerate(top_10_scorers):
            # Расчет процента реализации бросков
            shot_pct = stats.get('shot_percentage', 0)

            # Расчет ИВБ (игровых бросков) - упрощенно, как броски
            shots = stats.get('shots', 0)

            # Расчет ПБ (победных бросков) - упрощенно
            game_winning_goals = stats.get('game_winning_goals', 0)

            values = [
                i + 1,  # Место
                player_name[:20],  # Имя
                stats['team'][:15],  # Команда
                stats['goals'],  # Голы
                stats['points'],  # Очки
                shots,  # Броски (ИВБ)
                f"{shot_pct:.1f}%",  # %Т (точность бросков)
                shots,  # ИВБ (игровые броски)
                game_winning_goals  # ПБ (победные броски/голы)
            ]

            item_id = self.top_goals_tree.insert("", "end", values=values)

            # Цветовое оформление для призовых мест
            if i == 0:  # 1 место - золото
                self.top_goals_tree.item(item_id, tags=('gold',))
            elif i == 1:  # 2 место - серебро
                self.top_goals_tree.item(item_id, tags=('silver',))
            elif i == 2:  # 3 место - бронза
                self.top_goals_tree.item(item_id, tags=('bronze',))

    def copy_top_players_to_clipboard(self, category):
        """Копирование топ-10 игроков в буфер обмена"""
        if category == 'points':
            tree = self.top_points_tree
            title = "ТОП-10 ИГРОКОВ ПО ОЧКАМ"
        else:  # goals
            tree = self.top_goals_tree
            title = "ТОП-10 БОМБАРДИРОВ"

        # Получаем все элементы из дерева
        items = tree.get_children()
        if not items:
            self.set_status("⚠️ Нет данных для копирования", "warning")
            return

        # Формируем текст
        text = f"{title}\n"
        text += "=" * 60 + "\n\n"

        # Заголовки
        columns = tree["columns"]
        headers = []
        for col in columns:
            header = tree.heading(col)["text"]
            headers.append(header)

        # Форматируем заголовки
        header_format = "{:<3} {:<20} {:<15} {:<6} {:<6} {:<8} {:<6} {:<6} {:<6}\n"
        text += header_format.format(
            headers[0], headers[1], headers[2], headers[3],
            headers[4], headers[5], headers[6], headers[7], headers[8]
        )
        text += "-" * 70 + "\n"

        # Данные
        for item in items:
            values = tree.item(item)["values"]
            text += "{:<3} {:<20} {:<15} {:<6} {:<6} {:<8} {:<6} {:<6} {:<6}\n".format(
                values[0], values[1][:18], values[2][:13], values[3],
                values[4], values[5], values[6], values[7], values[8]
            )

        text += f"\nОбновлено: {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        # Копируем в буфер обмена
        self.root.clipboard_clear()
        self.root.clipboard_append(text)

        self.set_status(f"✅ Топ-10 скопирован в буфер обмена", "success")

    def create_field_players_stats_tab(self, parent_notebook):
        """Обновленный метод: создание вкладки для статистики полевых игроков с кнопкой обновления топ-10"""
        field_frame = ttk.Frame(parent_notebook, style="Modern.TFrame")
        parent_notebook.add(field_frame, text="🏒 Все полевые игроки")

        # Заголовок
        title_label = ttk.Label(field_frame,
                                text="Полная статистика полевых игроков",
                                style="Title.TLabel")
        title_label.pack(pady=(10, 20))

        # Фильтры с кнопкой обновления топ-10
        filter_frame = ttk.Frame(field_frame, style="Modern.TFrame")
        filter_frame.pack(fill="x", padx=20, pady=(0, 10))

        ttk.Label(filter_frame, text="Фильтры:", style="Header.TLabel").pack(side="left", padx=(0, 10))

        ttk.Label(filter_frame, text="Команда:", style="Normal.TLabel").pack(side="left", padx=(10, 5))
        self.field_team_combo = ttk.Combobox(filter_frame, values=["Все команды"] + self.teams,
                                             state="readonly", font=self.normal_font, width=25)
        self.field_team_combo.pack(side="left", padx=(0, 20))
        self.field_team_combo.current(0)

        ttk.Label(filter_frame, text="Позиция:", style="Normal.TLabel").pack(side="left", padx=(10, 5))
        self.position_combo = ttk.Combobox(filter_frame, values=["Все позиции", "C", "LW", "RW", "D"],
                                           state="readonly", font=self.normal_font, width=15)
        self.position_combo.pack(side="left", padx=(0, 20))
        self.position_combo.current(0)

        # Кнопки
        ttk.Button(filter_frame,
                   text="🔄 Применить фильтры",
                   style="Modern.TButton",
                   command=self.apply_player_filters).pack(side="left", padx=2)

        ttk.Button(filter_frame,
                   text="⭐ Обновить топ-10",
                   style="Success.TButton",
                   command=self.refresh_top_players_stats).pack(side="left", padx=2)

        # Создаем Treeview для статистики игроков
        columns = ["Игрок", "Команда", "Поз", "М", "Г", "А", "О", "+/-", "Штр", "Вбр%", "Бр", "Силы", "Блоки", "СрВНЛ"]
        col_widths = {"Игрок": 150, "Команда": 120, "Поз": 50, "М": 40, "Г": 40, "А": 40, "О": 40,
                      "+/-": 50, "Штр": 50, "Вбр%": 60, "Бр": 50, "Силы": 60, "Блоки": 60, "СрВНЛ": 70}

        tree_frame, self.field_players_tree = self.create_modern_treeview(field_frame, columns, col_widths, height=15)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Кнопки экспорта
        export_frame = ttk.Frame(field_frame, style="Modern.TFrame")
        export_frame.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(export_frame,
                   text="📥 Экспорт в CSV",
                   style="Success.TButton",
                   command=self.export_player_stats).pack(side="right", padx=5)

        ttk.Button(export_frame,
                   text="🔄 Обновить полный список",
                   style="Modern.TButton",
                   command=lambda: self.refresh_field_players_stats()).pack(side="left", padx=5)

        # Загружаем начальные данные
        self.refresh_field_players_stats()

    def apply_player_filters(self):
        """Применение фильтров для статистики игроков"""
        # Собираем статистику всех игроков
        player_stats = self.collect_all_player_stats()

        # Получаем значения фильтров
        team_filter = self.field_team_combo.get() if hasattr(self, 'field_team_combo') else "Все команды"
        position_filter = self.position_combo.get() if hasattr(self, 'position_combo') else "Все позиции"

        # Применяем фильтры
        filtered_stats = {}

        for player_name, stats in player_stats.items():
            # Фильтр по команде
            if team_filter != "Все команды" and stats['team'] != team_filter:
                continue

            # Фильтр по позиции
            if position_filter != "Все позиции" and stats.get('position', '') != position_filter:
                continue

            filtered_stats[player_name] = stats

        # Обновляем полную таблицу
        self.update_field_players_table(filtered_stats)

        self.set_status(f"✅ Применены фильтры: {len(filtered_stats)} игроков", "info")

    def refresh_field_players_stats(self):
        """Обновление полной статистики полевых игроков"""
        # Собираем статистику всех игроков
        player_stats = self.collect_all_player_stats()

        # Обновляем таблицу
        self.update_field_players_table(player_stats)

        self.set_status(f"✅ Статистика обновлена: {len(player_stats)} игроков", "success")

    def update_field_players_table(self, player_stats):
        """Обновление полной таблицы игроков"""
        # Очищаем дерево
        for item in self.field_players_tree.get_children():
            self.field_players_tree.delete(item)

        # Сортируем игроков по очкам
        sorted_players = sorted(player_stats.items(),
                                key=lambda x: (-x[1]['points'], -x[1]['goals'], -x[1]['assists']))

        # Заполняем таблицу (ограничиваем 100 игроками для производительности)
        max_players = min(100, len(sorted_players))

        for i, (player_name, stats) in enumerate(sorted_players[:max_players]):
            # Расчет среднего времени на льду за игру
            avg_toi = stats.get('avg_time_on_ice', 0)
            if avg_toi == 0 and stats['games'] > 0:
                avg_toi = stats['time_on_ice'] / stats['games']

            toi_formatted = f"{int(avg_toi)}:{int((avg_toi % 1) * 60):02d}" if avg_toi > 0 else "0:00"

            # Расчет процента выигранных вбрасываний
            faceoff_pct = 0
            if stats.get('faceoff_total', 0) > 0:
                faceoff_pct = (stats['faceoff_wins'] / stats['faceoff_total']) * 100

            # Безопасное форматирование plus_minus
            plus_minus = stats.get('plus_minus', 0)
            try:
                plus_minus_formatted = f"{plus_minus:+}"
            except (ValueError, TypeError):
                plus_minus_formatted = str(plus_minus)

            values = [
                player_name[:25],  # Имя
                stats['team'][:15],  # Команда
                stats.get('position', ''),  # Позиция
                stats['games'],  # Матчи
                stats['goals'],  # Голы
                stats['assists'],  # Передачи
                stats['points'],  # Очки
                plus_minus_formatted,  # +/- (безопасно отформатировано)
                stats.get('penalty_minutes', 0),  # Штрафные минуты
                f"{faceoff_pct:.1f}%",  # Вбр%
                stats['shots'],  # Броски
                stats['hits'],  # Силовые приемы
                stats['blocks'],  # Блоки
                toi_formatted  # Среднее время на льду
            ]

            self.field_players_tree.insert("", "end", values=values)

    def export_player_stats(self):
        """Экспорт статистики игроков в CSV"""
        # Собираем статистику всех игроков
        player_stats = self.collect_all_player_stats()

        if not player_stats:
            self.set_status("⚠️ Нет данных для экспорта", "warning")
            return

        filename = filedialog.asksaveasfilename(
            title="Экспорт статистики игроков",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f, delimiter=';')

                    # Заголовок
                    writer.writerow(["Статистика игроков NHL"])
                    writer.writerow(["Экспортировано:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                    writer.writerow([])

                    # Заголовки таблицы
                    headers = ["Игрок", "Команда", "Матчи", "Голы", "Передачи", "Очки",
                               "+/-", "Броски", "%Т", "СИЧ", "СрВНЛ", "Силы", "Блоки", "Штр"]
                    writer.writerow(headers)

                    # Данные
                    sorted_players = sorted(player_stats.items(),
                                            key=lambda x: (-x[1]['points'], -x[1]['goals'], -x[1]['assists']))

                    for player_name, stats in sorted_players:
                        # Форматирование среднего времени на льду
                        avg_toi = stats.get('avg_time_on_ice', 0)
                        if avg_toi == 0 and stats['games'] > 0:
                            avg_toi = stats['time_on_ice'] / stats['games']

                        toi_formatted = f"{int(avg_toi)}:{int((avg_toi % 1) * 60):02d}" if avg_toi > 0 else "0:00"

                        # Безопасное форматирование plus_minus
                        plus_minus = stats.get('plus_minus', 0)
                        try:
                            plus_minus_formatted = f"{plus_minus:+}"
                        except (ValueError, TypeError):
                            plus_minus_formatted = str(plus_minus)

                        # Процент реализации бросков
                        shot_pct = stats.get('shot_percentage', 0)
                        if shot_pct == 0 and stats['shots'] > 0:
                            shot_pct = (stats['goals'] / stats['shots']) * 100

                        row = [
                            player_name,
                            stats['team'],
                            stats['games'],
                            stats['goals'],
                            stats['assists'],
                            stats['points'],
                            plus_minus_formatted,
                            stats['shots'],
                            f"{shot_pct:.1f}%",
                            stats['shots'],  # СИЧ (игровые броски)
                            toi_formatted,
                            stats['hits'],
                            stats['blocks'],
                            stats.get('penalty_minutes', 0)
                        ]
                        writer.writerow(row)

                    writer.writerow([])
                    writer.writerow([f"Всего игроков: {len(player_stats)}"])

                self.set_status(f"✅ Экспортировано {len(player_stats)} игроков", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка экспорта: {str(e)}", "error")

    def create_goalie_stats_integrated_tab(self, parent_notebook):
        """Создание вкладки для статистики вратарей (интегрированной в статистику игроков)"""
        goalie_frame = ttk.Frame(parent_notebook, style="Modern.TFrame")
        parent_notebook.add(goalie_frame, text="🥅 Вратари")

        # Заголовок
        title_label = ttk.Label(goalie_frame,
                                text="Сводная статистика вратарей",
                                style="Title.TLabel")
        title_label.pack(pady=(10, 20))

        # Фильтры
        filter_frame = ttk.Frame(goalie_frame, style="Modern.TFrame")
        filter_frame.pack(fill="x", padx=20, pady=(0, 10))

        ttk.Label(filter_frame, text="Фильтры:", style="Header.TLabel").pack(side="left", padx=(0, 10))

        ttk.Label(filter_frame, text="Команда:", style="Normal.TLabel").pack(side="left", padx=(10, 5))
        goalie_team_combo = ttk.Combobox(filter_frame, values=["Все команды"] + self.teams,
                                         state="readonly", font=self.normal_font, width=25)
        goalie_team_combo.pack(side="left", padx=(0, 20))
        goalie_team_combo.current(0)

        ttk.Button(filter_frame,
                   text="🔄 Применить фильтры",
                   style="Modern.TButton",
                   command=lambda: self.apply_goalie_filters(goalie_team_combo)).pack(side="left")

        # Создаем Treeview для статистики вратарей
        columns = ["Вратарь", "Команда", "М", "В", "П", "ПО", "Проп", "%ОБ", "СрПроп", "Сухие", "Время"]
        col_widths = {"Вратарь": 150, "Команда": 120, "М": 40, "В": 40, "П": 40, "ПО": 50,
                      "Проп": 50, "%ОБ": 60, "СрПроп": 60, "Сухие": 60, "Время": 80}

        tree_frame, self.goalie_stats_tree = self.create_modern_treeview(goalie_frame, columns, col_widths, height=15)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Кнопки экспорта
        export_frame = ttk.Frame(goalie_frame, style="Modern.TFrame")
        export_frame.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(export_frame,
                   text="📥 Экспорт в CSV",
                   style="Success.TButton",
                   command=self.export_goalie_stats).pack(side="right", padx=5)

        ttk.Button(export_frame,
                   text="🔄 Обновить",
                   style="Modern.TButton",
                   command=lambda: self.refresh_goalie_stats()).pack(side="left", padx=5)

        # Загружаем тестовые данные вратарей
        self.refresh_goalie_stats()

    def apply_goalie_filters(self, team_combo):
        """Применение фильтров для статистики вратарей"""
        self.set_status("Фильтры для вратарей применены", "info")

    def refresh_goalie_stats(self):
        """Обновление статистики вратарей"""
        # Очищаем дерево
        for item in self.goalie_stats_tree.get_children():
            self.goalie_stats_tree.delete(item)

        # Добавляем тестовые данные вратарей
        test_goalies = [
            ["Игорь Шестеркин", "New York Rangers", "12", "8", "3", "1", "32", "93.5%", "2.45", "2", "720:15"],
            ["Линус Ульмарк", "Boston Bruins", "15", "10", "4", "1", "41", "92.1%", "2.73", "1", "900:30"],
            ["Илья Сорокин", "New York Islanders", "14", "7", "5", "2", "38", "92.8%", "2.71", "2", "840:45"],
            ["Коннор Хеллебайк", "Winnipeg Jets", "16", "9", "6", "1", "44", "91.5%", "2.75", "1", "960:20"],
            ["Андрей Василевский", "Tampa Bay Lightning", "13", "8", "4", "1", "36", "92.3%", "2.77", "0", "780:10"]
        ]

        for i, goalie_data in enumerate(test_goalies):
            self.goalie_stats_tree.insert("", "end", iid=str(i), values=goalie_data)

        self.set_status("Статистика вратарей обновлена", "success")

    def export_goalie_stats(self):
        """Экспорт статистики вратарей в CSV"""
        filename = filedialog.asksaveasfilename(
            title="Экспорт статистики вратарей",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f, delimiter=';')

                    # Заголовок
                    writer.writerow(["Статистика вратарей NHL"])
                    writer.writerow(["Экспортировано:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                    writer.writerow([])

                    # Заголовки таблицы
                    headers = ["Вратарь", "Команда", "Матчи", "Победы", "Поражения", "ПО",
                               "Пропущено", "%ОБ", "СрПроп", "Сухие игры", "Время на льду"]
                    writer.writerow(headers)

                    # Получаем все данные из Treeview
                    for item in self.goalie_stats_tree.get_children():
                        values = self.goalie_stats_tree.item(item)['values']
                        writer.writerow(values)

                    writer.writerow([])
                    writer.writerow([f"Всего вратарей: {len(self.goalie_stats_tree.get_children())}"])

                self.set_status("✅ Статистика вратарей экспортирована", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка экспорта: {str(e)}", "error")

    def export_standings_csv(self):
        """Экспорт таблицы команд в CSV"""
        filename = filedialog.asksaveasfilename(
            title="Экспорт таблицы команд",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8', newline='') as f:
                    writer = csv.writer(f, delimiter=';')

                    # Заголовок
                    writer.writerow(["Таблица команд NHL"])
                    writer.writerow(["Экспортировано:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                    writer.writerow([])

                    # Заголовки таблицы
                    headers = ["Команда", "Конференция", "Дивизион", "Матчи", "Победы",
                               "Поражения", "ОТ поражения", "Очки", "Забито", "Пропущено", "Разница"]
                    writer.writerow(headers)

                    # Рассчитываем статистику команд
                    team_stats = {}

                    for match in self.matches:
                        team1 = match.get('team1', '')
                        team2 = match.get('team2', '')
                        score1 = match.get('score1', 0)
                        score2 = match.get('score2', 0)
                        overtime = match.get('overtime', False)
                        shootout = match.get('shootout', False)

                        # Инициализируем статистику команд
                        for team in [team1, team2]:
                            if team not in team_stats:
                                team_stats[team] = {
                                    'games': 0, 'wins': 0, 'losses': 0, 'ot_losses': 0,
                                    'points': 0, 'goals_for': 0, 'goals_against': 0
                                }

                        # Обновляем статистику
                        team_stats[team1]['games'] += 1
                        team_stats[team2]['games'] += 1

                        team_stats[team1]['goals_for'] += score1
                        team_stats[team1]['goals_against'] += score2
                        team_stats[team2]['goals_for'] += score2
                        team_stats[team2]['goals_against'] += score1

                        if score1 > score2:
                            team_stats[team1]['wins'] += 1
                            team_stats[team1]['points'] += 2
                            if overtime or shootout:
                                team_stats[team2]['ot_losses'] += 1
                                team_stats[team2]['points'] += 1
                            else:
                                team_stats[team2]['losses'] += 1
                        else:
                            team_stats[team2]['wins'] += 1
                            team_stats[team2]['points'] += 2
                            if overtime or shootout:
                                team_stats[team1]['ot_losses'] += 1
                                team_stats[team1]['points'] += 1
                            else:
                                team_stats[team1]['losses'] += 1

                    # Записываем данные команд
                    for team, stats in team_stats.items():
                        # Определяем конференцию и дивизион
                        conference = ""
                        division = ""

                        for conf_name, divisions in self.conferences.items():
                            for div_name, teams in divisions.items():
                                if team in teams:
                                    conference = conf_name
                                    division = div_name
                                    break
                            if conference:
                                break

                        goal_difference = stats['goals_for'] - stats['goals_against']

                        row = [
                            team,
                            conference,
                            division,
                            stats['games'],
                            stats['wins'],
                            stats['losses'],
                            stats['ot_losses'],
                            stats['points'],
                            stats['goals_for'],
                            stats['goals_against'],
                            f"{goal_difference:+}"
                        ]
                        writer.writerow(row)

                    writer.writerow([])
                    writer.writerow([f"Всего команд: {len(team_stats)}"])

                self.set_status(f"✅ Таблица команд экспортирована ({len(team_stats)} команд)", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка экспорта: {str(e)}", "error")

    def create_view_matches_tab(self):
        """Вкладка просмотра и управления матчами с современным дизайном"""
        frame = ttk.Frame(self.notebook, style="Modern.TFrame")
        self.notebook.add(frame, text="👁️ Просмотр матчей")

        # Основной контейнер с разделением на панель управления и таблицу
        main_container = tk.Frame(frame, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Верхняя панель с фильтрами и поиском
        top_panel = tk.Frame(main_container, bg=self.bg_color)
        top_panel.pack(fill="x", pady=(0, 15))

        # Заголовок
        title_label = tk.Label(top_panel,
                               text="📋 Управление матчами",
                               font=self.title_font,
                               fg=self.nhl_primary,
                               bg=self.bg_color)
        title_label.pack(side="left", padx=(0, 20))

        # Панель поиска
        search_frame = tk.Frame(top_panel, bg=self.bg_color)
        search_frame.pack(side="left", padx=10)

        tk.Label(search_frame,
                 text="Поиск:",
                 font=self.normal_font,
                 fg=self.header_color,
                 bg=self.bg_color).pack(side="left", padx=(0, 5))

        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame,
                                 textvariable=self.search_var,
                                 width=30,
                                 font=self.normal_font)
        search_entry.pack(side="left", padx=(0, 5))
        search_entry.bind('<KeyRelease>', self.filter_matches)

        ttk.Button(search_frame,
                   text="🔍",
                   style="Modern.TButton",
                   command=self.filter_matches,
                   width=3).pack(side="left", padx=2)

        # Фильтры по командам
        filter_frame = tk.Frame(top_panel, bg=self.bg_color)
        filter_frame.pack(side="left", padx=10)

        tk.Label(filter_frame,
                 text="Команда:",
                 font=self.normal_font,
                 fg=self.header_color,
                 bg=self.bg_color).pack(side="left", padx=(0, 5))

        self.team_filter_var = tk.StringVar(value="Все команды")
        team_filter_combo = ttk.Combobox(filter_frame,
                                         textvariable=self.team_filter_var,
                                         values=["Все команды"] + self.teams,
                                         state="readonly",
                                         width=20,
                                         font=self.normal_font)
        team_filter_combo.pack(side="left", padx=(0, 5))
        team_filter_combo.bind('<<ComboboxSelected>>', lambda e: self.filter_matches())

        # Фильтр по дате
        date_frame = tk.Frame(top_panel, bg=self.bg_color)
        date_frame.pack(side="left", padx=10)

        tk.Label(date_frame,
                 text="С:",
                 font=self.normal_font,
                 fg=self.header_color,
                 bg=self.bg_color).pack(side="left", padx=(0, 5))

        self.date_from_var = tk.StringVar()
        date_from_entry = ttk.Entry(date_frame,
                                    textvariable=self.date_from_var,
                                    width=12,
                                    font=self.normal_font)
        date_from_entry.pack(side="left", padx=(0, 5))
        date_from_entry.insert(0, "2024-01-01")

        tk.Label(date_frame,
                 text="По:",
                 font=self.normal_font,
                 fg=self.header_color,
                 bg=self.bg_color).pack(side="left", padx=(0, 5))

        self.date_to_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_to_entry = ttk.Entry(date_frame,
                                  textvariable=self.date_to_var,
                                  width=12,
                                  font=self.normal_font)
        date_to_entry.pack(side="left", padx=(0, 5))

        # Кнопка очистки фильтров
        ttk.Button(top_panel,
                   text="🗑️ Очистить фильтры",
                   style="Modern.TButton",
                   command=self.clear_filters).pack(side="right", padx=5)

        # Создаем Treeview для отображения матчей БЕЗ столбца ID
        columns = ("Дата", "Гости", "Счет", "Хозяева", "Город", "Арена", "Доп.", "Статус")

        tree_frame = tk.Frame(main_container, bg=self.bg_color)
        tree_frame.pack(fill="both", expand=True, pady=(0, 10))

        # Создаем горизонтальный и вертикальный скроллбары
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal")
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")

        # Создаем Treeview
        self.matches_tree = ttk.Treeview(tree_frame,
                                         columns=columns,
                                         show="headings",
                                         xscrollcommand=h_scrollbar.set,
                                         yscrollcommand=v_scrollbar.set,
                                         height=20,
                                         style="Custom.Treeview")

        # Настраиваем скроллбары
        h_scrollbar.config(command=self.matches_tree.xview)
        v_scrollbar.config(command=self.matches_tree.yview)

        # Упаковываем Treeview и скроллбары
        self.matches_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")

        # Настраиваем сетку
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        # Настраиваем ширину столбцов (теперь 8 столбцов вместо 9)
        self.matches_tree.column("#0", width=0, stretch=False)  # Скрытый столбец
        self.matches_tree.column("Дата", width=100, anchor="center")
        self.matches_tree.column("Гости", width=140, anchor="w")
        self.matches_tree.column("Счет", width=70, anchor="center")
        self.matches_tree.column("Хозяева", width=140, anchor="w")
        self.matches_tree.column("Город", width=90, anchor="center")
        self.matches_tree.column("Арена", width=120, anchor="w")
        self.matches_tree.column("Доп.", width=50, anchor="center")
        self.matches_tree.column("Статус", width=100, anchor="center")

        # Устанавливаем заголовки
        self.matches_tree.heading("Дата", text="Дата")
        self.matches_tree.heading("Гости", text="Гости")
        self.matches_tree.heading("Счет", text="Счет")
        self.matches_tree.heading("Хозяева", text="Хозяева")
        self.matches_tree.heading("Город", text="Город")
        self.matches_tree.heading("Арена", text="Арена")
        self.matches_tree.heading("Доп.", text="Доп.")
        self.matches_tree.heading("Статус", text="Статус")

        # Настраиваем сортировку по колонкам
        for col in columns:
            self.matches_tree.heading(col, text=col,
                                      command=lambda c=col: self.sort_matches_tree(c))

        # Панель с кнопками действий
        action_panel = tk.Frame(main_container, bg=self.bg_color)
        action_panel.pack(fill="x", pady=(0, 10))

        # Левая группа кнопок (основные действия)
        left_buttons = tk.Frame(action_panel, bg=self.bg_color)
        left_buttons.pack(side="left")

        ttk.Button(left_buttons,
                   text="✏️ Редактировать матч",
                   style="Accent.TButton",
                   command=self.edit_selected_match).pack(side="left", padx=2)

        ttk.Button(left_buttons,
                   text="📋 Просмотреть детали",
                   style="Modern.TButton",
                   command=self.view_match_details).pack(side="left", padx=2)

        ttk.Button(left_buttons,
                   text="📄 Дублировать матч",
                   style="Modern.TButton",
                   command=self.duplicate_match).pack(side="left", padx=2)

        ttk.Button(left_buttons,
                   text="🗑️ Удалить",
                   style="Accent.TButton",
                   command=self.delete_selected_matches).pack(side="left", padx=2)

        # Правая группа кнопок (экспорт и обновление)
        right_buttons = tk.Frame(action_panel, bg=self.bg_color)
        right_buttons.pack(side="right")

        ttk.Button(right_buttons,
                   text="📊 Экспорт выбранных",
                   style="Success.TButton",
                   command=self.export_selected_matches).pack(side="right", padx=2)

        ttk.Button(right_buttons,
                   text="📥 Экспорт всех",
                   style="Modern.TButton",
                   command=self.export_all_matches).pack(side="right", padx=2)

        ttk.Button(right_buttons,
                   text="🔄 Обновить",
                   style="Success.TButton",
                   command=self.refresh_matches_list).pack(side="right", padx=2)

        # Панель статуса матчей
        status_panel = tk.Frame(main_container, bg=self.bg_color)
        status_panel.pack(fill="x", pady=(5, 0))

        self.matches_stats_label = tk.Label(status_panel,
                                            font=self.small_font,
                                            fg=self.text_color,
                                            bg=self.bg_color)
        self.matches_stats_label.pack(side="left")

        self.selected_stats_label = tk.Label(status_panel,
                                             font=self.small_font,
                                             fg=self.nhl_primary,
                                             bg=self.bg_color)
        self.selected_stats_label.pack(side="right")

        # Обновляем список матчей
        self.refresh_matches_list()

    def sort_matches_tree(self, col):
        """Сортировка дерева матчей по выбранной колонке"""
        data = [(self.matches_tree.set(child, col), child)
                for child in self.matches_tree.get_children('')]

        # Определяем тип данных для сортировки
        if col in ["ID", "Счет"]:
            # Числовая сортировка
            try:
                data.sort(key=lambda x: int(x[0].split()[0]) if x[0] else 0)
            except:
                data.sort()
        elif col == "Дата":
            # Сортировка по дате
            data.sort(key=lambda x: x[0])
        else:
            # Текстовая сортировка
            data.sort()

        # Перестраиваем дерево
        for index, (_, child) in enumerate(data):
            self.matches_tree.move(child, '', index)

        # Переключаем порядок сортировки
        if hasattr(self, '_matches_sort_order') and self._matches_sort_order == 'asc':
            data.reverse()
            self._matches_sort_order = 'desc'
        else:
            self._matches_sort_order = 'asc'

        self.set_status(f"✅ Отсортировано по {col}", "info")

    def filter_matches(self, event=None):
        """Фильтрация матчей по заданным критериям"""
        search_text = self.search_var.get().lower()
        team_filter = self.team_filter_var.get()
        date_from = self.date_from_var.get()
        date_to = self.date_to_var.get()

        # Скрываем все элементы
        for child in self.matches_tree.get_children():
            self.matches_tree.detach(child)

        # Фильтруем и показываем соответствующие элементы
        visible_count = 0
        for child in self.matches_tree.get_children(''):
            values = self.matches_tree.item(child)['values']

            # Проверяем поиск по тексту
            if search_text:
                search_match = any(search_text in str(value).lower() for value in values[1:])  # Пропускаем ID
                if not search_match:
                    continue

            # Проверяем фильтр по команде
            if team_filter != "Все команды":
                team_match = (team_filter in values[1] or team_filter in values[3])
                if not team_match:
                    continue

            # Проверяем фильтр по дате
            if date_from and date_to:
                try:
                    match_date = datetime.strptime(values[0], "%Y-%m-%d")
                    from_date = datetime.strptime(date_from, "%Y-%m-%d")
                    to_date = datetime.strptime(date_to, "%Y-%m-%d")

                    if not (from_date <= match_date <= to_date):
                        continue
                except:
                    pass

            # Показываем элемент
            self.matches_tree.attach(child, '', 'end')
            visible_count += 1

        # Обновляем статистику
        total_count = len(self.matches_tree.get_children(''))
        selected_count = len(self.matches_tree.selection())

        self.matches_stats_label.config(
            text=f"Всего матчей: {total_count} | Показано: {visible_count}"
        )
        self.selected_stats_label.config(
            text=f"Выбрано: {selected_count}" if selected_count > 0 else ""
        )

        if search_text or team_filter != "Все команды" or (date_from and date_to):
            self.set_status(f"🔍 Найдено {visible_count} матчей по фильтрам", "info")

    def clear_filters(self):
        """Очистка всех фильтров"""
        self.search_var.set("")
        self.team_filter_var.set("Все команды")
        self.date_from_var.set("2024-01-01")
        self.date_to_var.set(datetime.now().strftime("%Y-%m-%d"))

        # Показываем все элементы
        for child in self.matches_tree.get_children(''):
            self.matches_tree.attach(child, '', 'end')

        self.refresh_matches_list()
        self.set_status("✅ Фильтры очищены", "success")

    def edit_selected_match(self):
        """Редактирование выбранного матча (без ID в таблице)"""
        selection = self.matches_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите матч для редактирования", "warning")
            return

        if len(selection) > 1:
            response = messagebox.askyesno("Редактирование нескольких матчей",
                                           "Выбрано несколько матчей. Редактировать только первый?")
            if not response:
                return

        # Получаем индекс строки в таблице
        selected_item = selection[0]

        # Получаем данные из выбранной строки
        item_data = self.matches_tree.item(selected_item)['values']

        # Ищем соответствующий матч в списке self.matches
        # Ищем по дате и командам (так как ID убрали)
        selected_date = item_data[0]  # Дата
        selected_team1 = item_data[1]  # Гости
        selected_team2 = item_data[3]  # Хозяева

        match_index = -1
        for i, match in enumerate(self.matches):
            if (match.get('date') == selected_date and
                    match.get('team1') == selected_team1 and
                    match.get('team2') == selected_team2):
                match_index = i
                break

        if match_index == -1:
            self.set_status("⚠️ Не удалось найти матч для редактирования", "error")
            return

        self.edit_match_by_id(match_index)

    def edit_match_by_id(self, match_id):
        """Редактирование матча по ID"""
        if match_id < 0 or match_id >= len(self.matches):
            self.set_status("⚠️ Неверный ID матча", "error")
            return

        self.current_edit_match_index = match_id
        match = self.matches[match_id]

        # Переключаемся на вкладку редактирования
        self.notebook.select(0)  # Первая вкладка - добавление/редактирование

        # Заполняем форму данными
        self.fill_form_with_match_data(match)

        # Показываем сообщение о переходе
        messagebox.showinfo("Редактирование матча",
                            f"Переход в режим редактирования.\n"
                            f"Матч: {match['team1']} vs {match['team2']} ({match['date']})\n\n"
                            f"Внесите изменения и нажмите '✏️ Сохранить изменения'")

        self.set_status(f"✏️ Редактирование матча ID: {match_id}", "info")

    def view_match_details(self):
        """Просмотр детальной информации о матче"""
        selection = self.matches_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите матч для просмотра", "warning")
            return

        # Получаем ID матча (индекс в списке)
        selected_item = selection[0]
        item_index = self.matches_tree.index(selected_item)

        if item_index < 0 or item_index >= len(self.matches):
            self.set_status("⚠️ Неверный ID матча", "error")
            return

        match = self.matches[item_index]

        # Создаем окно с детальной информацией
        details_window = tk.Toplevel(self.root)
        details_window.title(f"Детали матча: {match.get('team1', 'Н/Д')} vs {match.get('team2', 'Н/Д')}")
        details_window.geometry("1000x700")  # Увеличили размер окна
        details_window.configure(bg=self.bg_color)
        details_window.transient(self.root)

        # Центрируем окно
        details_window.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - details_window.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - details_window.winfo_height()) // 2
        details_window.geometry(f"+{x}+{y}")

        # Создаем Notebook для организации информации
        details_notebook = ttk.Notebook(details_window, style="Modern.TNotebook")
        details_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # 1. Вкладка с основной информацией
        basic_info_frame = ttk.Frame(details_notebook, style="Modern.TFrame")
        details_notebook.add(basic_info_frame, text="📋 Основная информация")

        # Отображаем основную информацию
        info_text = f"""
        {'=' * 70}
        ДЕТАЛИ МАТЧА #{item_index + 1}
        {'=' * 70}

        📅 Дата: {match.get('date', 'Н/Д')}
        🏟️ Арена: {match.get('arena', 'Н/Д')} ({match.get('city', 'Н/Д')})
        🕐 Создан: {match.get('created_at', 'Н/Д')}

        {'=' * 70}
        КОМАНДЫ И РЕЗУЛЬТАТ:
        {'=' * 70}

        🏒 ГОСТИ: {match.get('team1', 'Н/Д')}
        👨‍🏫 Тренер: {match.get('coach1', 'Н/Д')}
        📊 Счет: {match.get('score1', 0)}
        ❌ Не в заявке: {self.format_player_list(match.get('not_in_squad1', []))}

        🏒 ХОЗЯЕВА: {match.get('team2', 'Н/Д')}
        👨‍🏫 Тренер: {match.get('coach2', 'Н/Д')}
        📊 Счет: {match.get('score2', 0)}
        ❌ Не в заявке: {self.format_player_list(match.get('not_in_squad2', []))}

        {'=' * 70}
        РЕЗУЛЬТАТ:
        {'=' * 70}

        🏆 Победитель: {'Гости' if match.get('score1', 0) > match.get('score2', 0) else
        'Хозяева' if match.get('score2', 0) > match.get('score1', 0) else 'Ничья'}
        📈 Разница голов: {abs(match.get('score1', 0) - match.get('score2', 0))}

        ⏱️ Овертайм: {'✅ Да' if match.get('overtime', False) else '❌ Нет'}
        🎯 Буллиты: {'✅ Да' if match.get('shootout', False) else '❌ Нет'}

        {'=' * 70}
        СУДЬИ:
        {'=' * 70}

        🧑‍⚖️ Главные судьи: {self.format_player_list(match.get('referees', []))}
        👥 Линейные судьи: {self.format_player_list(match.get('linesmen', []))}

        {'=' * 70}
        ЗАМЕТКИ:
        {'=' * 70}

        {match.get('notes', 'Нет заметок')}
        """

        text_widget = scrolledtext.ScrolledText(basic_info_frame,
                                                wrap=tk.WORD,
                                                font=self.normal_font,
                                                bg="white",
                                                fg=self.text_color,
                                                padx=10,
                                                pady=10)
        text_widget.pack(fill="both", expand=True)
        text_widget.insert("1.0", info_text)
        text_widget.config(state="disabled")

        # 2. Вкладка со статистикой команд
        stats_frame = ttk.Frame(details_notebook, style="Modern.TFrame")
        details_notebook.add(stats_frame, text="📊 Статистика команд")

        # Статистика матча в табличном виде
        stats_text = f"""
        {'=' * 70}
        СТАТИСТИКА МАТЧА
        {'=' * 70}

        {'МЕТРИКА':<25} {'ГОСТИ':<15} {'ХОЗЯЕВА':<15} {'ПРЕИМУЩЕСТВО':<15}
        {'─' * 70}

        {'Броски по воротам':<25} {match.get('shots1', 0):<15} {match.get('shots2', 0):<15} {self.get_advantage(match.get('shots1', 0), match.get('shots2', 0)):<15}
        {'% выигранных вбрасываний':<25} {match.get('faceoff1', 0):<15}% {match.get('faceoff2', 0):<15}% {self.get_advantage(match.get('faceoff1', 0), match.get('faceoff2', 0), '%')}
        {'% реализации большинства':<25} {match.get('powerplay1', 0):<15}% {match.get('powerplay2', 0):<15}% {self.get_advantage(match.get('powerplay1', 0), match.get('powerplay2', 0), '%')}
        {'Силовые приемы':<25} {match.get('hits1', 0):<15} {match.get('hits2', 0):<15} {self.get_advantage(match.get('hits1', 0), match.get('hits2', 0))}
        {'Заблокированные броски':<25} {match.get('blocks1', 0):<15} {match.get('blocks2', 0):<15} {self.get_advantage(match.get('blocks1', 0), match.get('blocks2', 0))}
        {'Штрафные минуты':<25} {match.get('penalty_min1', 0):<15} мин {match.get('penalty_min2', 0):<15} мин {self.get_advantage(match.get('penalty_min2', 0), match.get('penalty_min1', 0), 'мин', reverse=True)}
        {'Потери шайбы':<25} {match.get('giveaways1', 0):<15} {match.get('giveaways2', 0):<15} {self.get_advantage(match.get('giveaways2', 0), match.get('giveaways1', 0), '', reverse=True)}
        {'Перехваты шайбы':<25} {match.get('takeaways1', 0):<15} {match.get('takeaways2', 0):<15} {self.get_advantage(match.get('takeaways1', 0), match.get('takeaways2', 0))}

        {'─' * 70}
        ИТОГОВЫЙ СЧЕТ: {match.get('score1', 0)} - {match.get('score2', 0)}
        {'=' * 70}
        """

        stats_widget = scrolledtext.ScrolledText(stats_frame,
                                                 wrap=tk.WORD,
                                                 font=self.mono_font,
                                                 bg="white",
                                                 fg=self.text_color,
                                                 padx=10,
                                                 pady=10)
        stats_widget.pack(fill="both", expand=True)
        stats_widget.insert("1.0", stats_text)
        stats_widget.config(state="disabled")

        # 3. Вкладка с голами
        if 'goals1' in match or 'goals2' in match:
            goals_frame = ttk.Frame(details_notebook, style="Modern.TFrame")
            details_notebook.add(goals_frame, text="⚽ Голы")

            goals_text = self.format_goals_for_display(match)

            goals_widget = scrolledtext.ScrolledText(goals_frame,
                                                     wrap=tk.WORD,
                                                     font=self.mono_font,
                                                     bg="white",
                                                     fg=self.text_color,
                                                     padx=10,
                                                     pady=10)
            goals_widget.pack(fill="both", expand=True)
            goals_widget.insert("1.0", goals_text)
            goals_widget.config(state="disabled")

        # 4. Вкладка с удалениями
        if 'penalties1' in match or 'penalties2' in match:
            penalties_frame = ttk.Frame(details_notebook, style="Modern.TFrame")
            details_notebook.add(penalties_frame, text="🔴 Удаления")

            penalties_text = self.format_penalties_for_display(match)

            penalties_widget = scrolledtext.ScrolledText(penalties_frame,
                                                         wrap=tk.WORD,
                                                         font=self.mono_font,
                                                         bg="white",
                                                         fg=self.text_color,
                                                         padx=10,
                                                         pady=10)
            penalties_widget.pack(fill="both", expand=True)
            penalties_widget.insert("1.0", penalties_text)
            penalties_widget.config(state="disabled")

        # 5. Вкладка с игроками и вратарями
        players_frame = ttk.Frame(details_notebook, style="Modern.TFrame")
        details_notebook.add(players_frame, text="👥 Игроки и вратари")

        players_text = self.format_players_for_display(match)

        players_widget = scrolledtext.ScrolledText(players_frame,
                                                   wrap=tk.WORD,
                                                   font=self.mono_font,
                                                   bg="white",
                                                   fg=self.text_color,
                                                   padx=10,
                                                   pady=10)
        players_widget.pack(fill="both", expand=True)
        players_widget.insert("1.0", players_text)
        players_widget.config(state="disabled")

        # 6. Вкладка с 3 звездами (если есть)
        if 'three_stars' in match:
            stars_frame = ttk.Frame(details_notebook, style="Modern.TFrame")
            details_notebook.add(stars_frame, text="⭐ 3 звезды матча")

            stars_text = self.format_stars_for_display(match)

            stars_widget = scrolledtext.ScrolledText(stars_frame,
                                                     wrap=tk.WORD,
                                                     font=self.normal_font,
                                                     bg="white",
                                                     fg=self.text_color,
                                                     padx=10,
                                                     pady=10)
            stars_widget.pack(fill="both", expand=True)
            stars_widget.insert("1.0", stars_text)
            stars_widget.config(state="disabled")

        # Кнопки внизу окна
        button_frame = tk.Frame(details_window, bg=self.bg_color)
        button_frame.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(button_frame,
                   text="✏️ Редактировать этот матч",
                   style="Accent.TButton",
                   command=lambda: [details_window.destroy(),
                                    self.edit_match_by_id(item_index)]).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="📄 Копировать информацию",
                   style="Modern.TButton",
                   command=lambda: self.copy_match_info_to_clipboard(match)).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Закрыть",
                   style="Modern.TButton",
                   command=details_window.destroy).pack(side="right", padx=5)

    # Вспомогательные методы для форматирования данных
    def format_player_list(self, players):
        """Форматирование списка игроков для отображения"""
        if isinstance(players, list):
            if players:
                return ', '.join([str(p) for p in players])
            else:
                return 'Нет'
        elif isinstance(players, str):
            return players if players else 'Нет'
        else:
            return 'Нет'

    def get_advantage(self, value1, value2, suffix='', reverse=False):
        """Определение преимущества команды"""
        try:
            val1 = float(value1)
            val2 = float(value2)

            if reverse:
                val1, val2 = val2, val1

            if val1 > val2:
                return f"← Гости +{val1 - val2}{suffix}"
            elif val2 > val1:
                return f"Хозяева +{val2 - val1}{suffix} →"
            else:
                return "Равно"
        except:
            return ""

    def format_goals_for_display(self, match):
        """Форматирование голов для отображения"""
        text = f"{'=' * 70}\n"
        text += "ГОЛЫ В МАТЧЕ\n"
        text += f"{'=' * 70}\n\n"

        # Счет по периодам
        text += f"{'СЧЕТ ПО ПЕРИОДАМ:':<20} {'1':<5} {'2':<5} {'3':<5} {'ОТ':<5} {'ВСЕГО':<5}\n"
        text += f"{'-' * 50}\n"

        # Подсчет голов по периодам
        periods_count1 = {'1': 0, '2': 0, '3': 0, 'ОТ': 0}
        periods_count2 = {'1': 0, '2': 0, '3': 0, 'ОТ': 0}

        for goal in match.get('goals1', []):
            period = goal.get('period', '1')
            periods_count1[period] = periods_count1.get(period, 0) + 1

        for goal in match.get('goals2', []):
            period = goal.get('period', '1')
            periods_count2[period] = periods_count2.get(period, 0) + 1

        total1 = sum(periods_count1.values())
        total2 = sum(periods_count2.values())

        text += f"{'Гости':<20} {periods_count1['1']:<5} {periods_count1['2']:<5} {periods_count1['3']:<5} {periods_count1['ОТ']:<5} {total1:<5}\n"
        text += f"{'Хозяева':<20} {periods_count2['1']:<5} {periods_count2['2']:<5} {periods_count2['3']:<5} {periods_count2['ОТ']:<5} {total2:<5}\n"

        text += f"\n{'ДЕТАЛИ ГОЛОВ:'}\n"
        text += f"{'-' * 70}\n\n"

        # Гости
        if match.get('goals1'):
            text += f"{'ГОСТИ:'}\n"
            for goal in match['goals1']:
                text += f"  {goal.get('period', '?')} период {goal.get('time', '?')} - {goal.get('scorer', '?')}"
                assists = []
                if goal.get('assist1'):
                    assists.append(goal['assist1'])
                if goal.get('assist2'):
                    assists.append(goal['assist2'])
                if assists:
                    text += f" ({', '.join(assists)})"
                text += f" [{goal.get('goal_type', '?')}]\n"
            text += "\n"
        else:
            text += f"{'ГОСТИ: Нет данных о голах'}\n\n"

        # Хозяева
        if match.get('goals2'):
            text += f"{'ХОЗЯЕВА:'}\n"
            for goal in match['goals2']:
                text += f"  {goal.get('period', '?')} период {goal.get('time', '?')} - {goal.get('scorer', '?')}"
                assists = []
                if goal.get('assist1'):
                    assists.append(goal['assist1'])
                if goal.get('assist2'):
                    assists.append(goal['assist2'])
                if assists:
                    text += f" ({', '.join(assists)})"
                text += f" [{goal.get('goal_type', '?')}]\n"
        else:
            text += f"{'ХОЗЯЕВА: Нет данных о голах'}\n"

        text += f"{'=' * 70}\n"

        return text

    def format_penalties_for_display(self, match):
        """Форматирование удалений для отображения"""
        text = f"{'=' * 70}\n"
        text += "УДАЛЕНИЯ В МАТЧЕ\n"
        text += f"{'=' * 70}\n\n"

        # Гости
        text += f"{'ГОСТИ:':<50} {'ХОЗЯЕВА:'}\n"
        text += f"{'-' * 100}\n"

        penalties1 = match.get('penalties1', [])
        penalties2 = match.get('penalties2', [])

        max_penalties = max(len(penalties1), len(penalties2))

        for i in range(max_penalties):
            penalty1 = penalties1[i] if i < len(penalties1) else None
            penalty2 = penalties2[i] if i < len(penalties2) else None

            penalty1_text = ""
            if penalty1:
                penalty1_text = f"{penalty1.get('period', '?')} {penalty1.get('time', '?')} - "
                penalty1_text += f"{penalty1.get('player', '?')} ({penalty1.get('duration', '?')} мин) - "
                penalty1_text += f"{penalty1.get('reason', '?')}"

            penalty2_text = ""
            if penalty2:
                penalty2_text = f"{penalty2.get('player', '?')} ({penalty2.get('duration', '?')} мин) - "
                penalty2_text += f"{penalty2.get('reason', '?')} - "
                penalty2_text += f"{penalty2.get('time', '?')} {penalty2.get('period', '?')}"

            text += f"{penalty1_text:<50} {penalty2_text}\n"

        # Итог
        text += f"\n{'─' * 100}\n"
        text += f"{'ИТОГО:':<50} {len(penalties1):<10} {len(penalties2)}\n"
        text += f"{'Штрафные минуты:':<50} {match.get('penalty_min1', 0):<10} {match.get('penalty_min2', 0)}\n"
        text += f"{'=' * 70}\n"

        return text

    def format_players_for_display(self, match):
        """Форматирование статистики игроков и вратарей"""
        text = f"{'=' * 70}\n"
        text += "СТАТИСТИКА ИГРОКОВ И ВРАТАРЕЙ\n"
        text += f"{'=' * 70}\n\n"

        # Гости - игроки
        text += f"{'ГОСТИ - ПОЛЕВЫЕ ИГРОКИ:'}\n"
        text += f"{'-' * 70}\n"

        if 'player_stats1' in match and match['player_stats1']:
            for player in match['player_stats1']:
                # Безопасное получение значений
                name = player.get('name', '?')
                number = player.get('number', '?')
                goals = player.get('goals', 0)
                assists = player.get('assists', 0)
                points = player.get('points', 0)

                # Безопасное получение plus_minus
                plus_minus_raw = player.get('plus_minus', '0')
                try:
                    # Пробуем преобразовать в число
                    plus_minus_int = int(plus_minus_raw)
                    # Форматируем со знаком только если это число
                    plus_minus_formatted = f"{plus_minus_int:+}"
                except (ValueError, TypeError):
                    # Если не удалось преобразовать, оставляем как есть
                    plus_minus_formatted = str(plus_minus_raw)

                shots = player.get('shots', 0)
                toi = player.get('toi', '0:00')

                text += f"{name} (#{number}) - "
                text += f"Г: {goals} А: {assists} "
                text += f"О: {points} +/-: {plus_minus_formatted} "
                text += f"Бр: {shots} ВНЛ: {toi}\n"
        else:
            text += "Нет данных\n"

        text += f"\n{'ГОСТИ - ВРАТАРИ:'}\n"
        text += f"{'-' * 70}\n"

        if 'goalie_stats1' in match and match['goalie_stats1']:
            for goalie in match['goalie_stats1']:
                name = goalie.get('name', '?')
                number = goalie.get('number', '?')
                games = goalie.get('games', 0)
                wins = goalie.get('wins', 0)
                losses = goalie.get('losses', 0)
                goals_against = goalie.get('goals_against', 0)
                saves = goalie.get('saves', 0)
                save_percentage = goalie.get('save_percentage', '0.0')

                text += f"{name} (#{number}) - "
                text += f"М: {games} В: {wins} П: {losses} "
                text += f"Проп: {goals_against} Сев: {saves} "
                text += f"%ОБ: {save_percentage}%\n"
        else:
            text += "Нет данных\n"

        text += f"\n{'ХОЗЯЕВА - ПОЛЕВЫЕ ИГРОКИ:'}\n"
        text += f"{'-' * 70}\n"

        if 'player_stats2' in match and match['player_stats2']:
            for player in match['player_stats2']:
                # Безопасное получение значений
                name = player.get('name', '?')
                number = player.get('number', '?')
                goals = player.get('goals', 0)
                assists = player.get('assists', 0)
                points = player.get('points', 0)

                # Безопасное получение plus_minus
                plus_minus_raw = player.get('plus_minus', '0')
                try:
                    # Пробуем преобразовать в число
                    plus_minus_int = int(plus_minus_raw)
                    # Форматируем со знаком только если это число
                    plus_minus_formatted = f"{plus_minus_int:+}"
                except (ValueError, TypeError):
                    # Если не удалось преобразовать, оставляем как есть
                    plus_minus_formatted = str(plus_minus_raw)

                shots = player.get('shots', 0)
                toi = player.get('toi', '0:00')

                text += f"{name} (#{number}) - "
                text += f"Г: {goals} А: {assists} "
                text += f"О: {points} +/-: {plus_minus_formatted} "
                text += f"Бр: {shots} ВНЛ: {toi}\n"
        else:
            text += "Нет данных\n"

        text += f"\n{'ХОЗЯЕВА - ВРАТАРИ:'}\n"
        text += f"{'-' * 70}\n"

        if 'goalie_stats2' in match and match['goalie_stats2']:
            for goalie in match['goalie_stats2']:
                name = goalie.get('name', '?')
                number = goalie.get('number', '?')
                games = goalie.get('games', 0)
                wins = goalie.get('wins', 0)
                losses = goalie.get('losses', 0)
                goals_against = goalie.get('goals_against', 0)
                saves = goalie.get('saves', 0)
                save_percentage = goalie.get('save_percentage', '0.0')

                text += f"{name} (#{number}) - "
                text += f"М: {games} В: {wins} П: {losses} "
                text += f"Проп: {goals_against} Сев: {saves} "
                text += f"%ОБ: {save_percentage}%\n"
        else:
            text += "Нет данных\n"

        text += f"{'=' * 70}\n"
        return text

    def format_stars_for_display(self, match):
        """Форматирование 3 звезд матча для отображения"""
        text = f"{'=' * 70}\n"
        text += "⭐ 3 ЗВЕЗДЫ МАТЧА ⭐\n"
        text += f"{'=' * 70}\n\n"

        if 'three_stars' in match and match['three_stars']:
            stars = match['three_stars']
            star_emojis = ["🥇", "🥈", "🥉"]

            for i, star in enumerate(stars):
                if i < 3:  # Всегда показываем только 3 звезды
                    text += f"{star_emojis[i]} {star.get('star', f'{i + 1} звезда')}:\n"
                    text += f"  👤 Игрок: {star.get('name', 'Не указан')}\n"
                    text += f"  📝 Достижение: {star.get('achievement', 'Не указано')}\n"
                    if i < 2:  # Добавляем разделитель между звездами
                        text += f"\n{'-' * 50}\n\n"
        else:
            text += "⭐ 3 звезды матча не выбраны\n\n"

        text += f"{'=' * 70}\n"
        return text

    def copy_match_info_to_clipboard(self, match):
        """Копирование информации о матче в буфер обмена"""
        # Формируем основную информацию
        info_text = f"""Матч: {match.get('team1', 'Н/Д')} vs {match.get('team2', 'Н/Д')}
Дата: {match.get('date', 'Н/Д')}
Арена: {match.get('arena', 'Н/Д')} ({match.get('city', 'Н/Д')})
Счет: {match.get('score1', 0)} - {match.get('score2', 0)}
Овертайм: {'Да' if match.get('overtime', False) else 'Нет'}
Буллиты: {'Да' if match.get('shootout', False) else 'Нет'}
Тренер гостей: {match.get('coach1', 'Н/Д')}
Тренер хозяев: {match.get('coach2', 'Н/Д')}
Заметки: {match.get('notes', 'Нет заметок')}"""

        # Копируем в буфер обмена
        self.root.clipboard_clear()
        self.root.clipboard_append(info_text)

        self.set_status("✅ Информация о матче скопирована в буфер обмена", "success")

    def duplicate_match(self):
        """Дублирование выбранного матча"""
        selection = self.matches_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите матч для дублирования", "warning")
            return

        if len(selection) > 1:
            response = messagebox.askyesno("Дублирование нескольких матчей",
                                           "Выбрано несколько матчей. Дублировать только первый?")
            if not response:
                return

        # Получаем индекс матча
        selected_item = selection[0]
        item_index = self.matches_tree.index(selected_item)

        if item_index < 0 or item_index >= len(self.matches):
            self.set_status("⚠️ Неверный ID матча", "error")
            return

        # Создаем копию матча
        original_match = self.matches[item_index]
        duplicated_match = original_match.copy()

        # Обновляем дату и время создания
        duplicated_match['date'] = datetime.now().strftime("%Y-%m-%d")
        duplicated_match['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Добавляем приписку к названию матча
        duplicated_match['notes'] = f"Дубликат матча от {original_match.get('date', '?')}\n" + \
                                    duplicated_match.get('notes', '')

        # Добавляем дубликат в список матчей
        self.matches.append(duplicated_match)

        # Обновляем список матчей
        self.refresh_matches_list()

        self.set_status(f"✅ Матч дублирован (ID: {item_index})", "success")

    def delete_selected_matches(self):
        """Удаление выбранных матчей"""
        selection = self.matches_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите матчи для удаления", "warning")
            return

        # Подтверждение удаления
        if len(selection) == 1:
            confirm_text = "Вы уверены, что хотите удалить выбранный матч?"
        else:
            confirm_text = f"Вы уверены, что хотите удалить {len(selection)} выбранных матчей?"

        if not messagebox.askyesno("Подтверждение удаления", confirm_text):
            return

        # Получаем индексы матчей для удаления
        match_indices = []
        for selected_item in selection:
            item_index = self.matches_tree.index(selected_item)
            if 0 <= item_index < len(self.matches):
                match_indices.append(item_index)

        # Удаляем матчи в обратном порядке, чтобы индексы не сдвигались
        for index in sorted(match_indices, reverse=True):
            deleted_match = self.matches.pop(index)

        # Обновляем список матчей
        self.refresh_matches_list()

        self.set_status(f"✅ Удалено {len(match_indices)} матчей", "success")

    def export_selected_matches(self):
        """Экспорт выбранных матчей в JSON"""
        selection = self.matches_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите матчи для экспорта", "warning")
            return

        # Получаем индексы выбранных матчей
        selected_indices = []
        for selected_item in selection:
            item_index = self.matches_tree.index(selected_item)
            if 0 <= item_index < len(self.matches):
                selected_indices.append(item_index)

        if not selected_indices:
            self.set_status("⚠️ Не найдены выбранные матчи", "warning")
            return

        filename = filedialog.asksaveasfilename(
            title="Экспорт выбранных матчей",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )

        if filename:
            try:
                # Собираем выбранные матчи
                selected_matches = []
                for index in selected_indices:
                    selected_matches.append(self.matches[index])

                # Сохраняем в файл
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump({
                        "export_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "total_matches": len(selected_matches),
                        "matches": selected_matches
                    }, f, indent=2, ensure_ascii=False)

                self.set_status(f"✅ Экспортировано {len(selected_matches)} матчей", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка экспорта: {str(e)}", "error")

    def export_all_matches(self):
        """Экспорт всех матчей в JSON"""
        if not self.matches:
            self.set_status("⚠️ Нет матчей для экспорта", "warning")
            return

        filename = filedialog.asksaveasfilename(
            title="Экспорт всех матчей",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump({
                        "export_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "total_matches": len(self.matches),
                        "matches": self.matches
                    }, f, indent=2, ensure_ascii=False)

                self.set_status(f"✅ Экспортировано {len(self.matches)} матчей", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка экспорта: {str(e)}", "error")

    def refresh_matches_list(self):
        """Обновление списка матчей в Treeview"""
        # Очищаем дерево
        for item in self.matches_tree.get_children():
            self.matches_tree.delete(item)

        # Добавляем все матчи
        for i, match in enumerate(self.matches):
            # Формируем счет
            score = f"{match.get('score1', 0)} - {match.get('score2', 0)}"

            # Формируем информацию о дополнительном времени
            extra = ""
            if match.get('overtime', False):
                extra += "ОТ"
            if match.get('shootout', False):
                extra += "Б" if not extra else "+Б"

            # Формируем статус
            winner = "Гости" if match.get('score1', 0) > match.get('score2', 0) else \
                "Хозяева" if match.get('score2', 0) > match.get('score1', 0) else "Ничья"

            # Определяем цвет статуса в зависимости от результата
            status_color = ""
            if winner == "Гости":
                status_color = "⚔️ "
            elif winner == "Хозяева":
                status_color = "🏠 "

            status = f"{status_color}{winner}"

            # Формируем строку для таблицы (БЕЗ ID!)
            values = (
                match.get('date', ''),
                match.get('team1', ''),
                score,
                match.get('team2', ''),
                match.get('city', ''),
                match.get('arena', ''),
                extra,
                status
            )

            item_id = self.matches_tree.insert("", "end", values=values)

            # Цветовое оформление строки
            if i % 2 == 0:
                self.matches_tree.item(item_id, tags=('evenrow',))
            else:
                self.matches_tree.item(item_id, tags=('oddrow',))

        # Обновляем статистику
        total_count = len(self.matches)
        visible_count = len(self.matches_tree.get_children())
        selected_count = len(self.matches_tree.selection())

        if hasattr(self, 'matches_stats_label'):
            self.matches_stats_label.config(
                text=f"Всего матчей: {total_count} | Показано: {visible_count}"
            )

        if hasattr(self, 'selected_stats_label'):
            if selected_count > 0:
                self.selected_stats_label.config(text=f"Выбрано: {selected_count}")
            else:
                self.selected_stats_label.config(text="")

        # Настраиваем теги для цветового оформления
        self.matches_tree.tag_configure('evenrow', background='#f8f9fa')
        self.matches_tree.tag_configure('oddrow', background='white')

    def create_modern_treeview(self, parent, columns, col_widths, height=10):
        """Создание современного Treeview с прокруткой"""
        tree_frame = tk.Frame(parent, bg=self.bg_color)
        tree_frame.pack(fill="both", expand=True)

        # Создаем скроллбары
        v_scrollbar = ttk.Scrollbar(tree_frame, style="Modern.Vertical.TScrollbar")
        h_scrollbar = ttk.Scrollbar(tree_frame, style="Modern.Horizontal.TScrollbar")

        # Создаем Treeview
        tree = ttk.Treeview(tree_frame,
                            columns=columns,
                            show="headings",
                            yscrollcommand=v_scrollbar.set,
                            xscrollcommand=h_scrollbar.set,
                            height=height)

        # Настраиваем скроллбары
        v_scrollbar.config(command=tree.yview)
        h_scrollbar.config(command=tree.xview)

        # Настраиваем столбцы
        for col in columns:
            tree.heading(col, text=col, anchor="center")
            tree.column(col, width=col_widths.get(col, 100), anchor="center")

        # Размещаем виджеты
        tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")

        # Настраиваем веса для правильного растягивания
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        # Настраиваем стиль для Treeview
        style = ttk.Style()
        style.configure("Custom.Treeview",
                        background="white",
                        foreground=self.text_color,
                        rowheight=25,
                        fieldbackground="white")

        style.map("Custom.Treeview",
                  background=[('selected', self.nhl_primary)])

        return tree_frame, tree

    def create_team_stats_tab(self):
        """Вкладка для отображения турнирных таблиц"""
        frame = ttk.Frame(self.notebook, style="Modern.TFrame")
        self.notebook.add(frame, text="🏆 Турнирная таблица")

        # Основной контейнер
        main_container = tk.Frame(frame, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Заголовок
        title_label = tk.Label(main_container,
                               text="🏆 ТУРНИРНАЯ ТАБЛИЦА NHL",
                               font=("Segoe UI", 18, "bold"),
                               fg=self.nhl_primary,
                               bg=self.bg_color)
        title_label.pack(pady=(0, 20))

        # Кнопки обновления и экспорта
        button_frame = tk.Frame(main_container, bg=self.bg_color)
        button_frame.pack(fill="x", pady=(0, 15))

        ttk.Button(button_frame,
                   text="🔄 Обновить таблицы",
                   style="Success.TButton",
                   command=self.update_standings_tables).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="📥 Экспорт в CSV",
                   style="Modern.TButton",
                   command=self.export_standings_csv).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="📊 Общая статистика",
                   style="Accent.TButton",
                   command=self.show_league_stats).pack(side="right", padx=5)

        # Notebook для таблиц
        standings_notebook = ttk.Notebook(main_container, style="Modern.TNotebook")
        standings_notebook.pack(fill="both", expand=True)

        # 1. Таблица лиги (общий рейтинг)
        self.create_league_standings_tab(standings_notebook)

        # 2. Таблицы конференций
        self.create_conference_standings_tabs(standings_notebook)

        # 3. Таблицы дивизионов
        self.create_division_standings_tabs(standings_notebook)  # <-- ПЕРЕДАЕМ standings_notebook

        # Обновляем таблицы при загрузке
        self.update_standings_tables()

    def create_league_standings_tab(self, parent_notebook):
        """Создание вкладки с общей таблицей лиги"""
        league_frame = ttk.Frame(parent_notebook, style="Modern.TFrame")
        parent_notebook.add(league_frame, text="🏆 Общий рейтинг")

        # Заголовок
        header_frame = tk.Frame(league_frame, bg=self.nhl_primary, height=40)
        header_frame.pack(fill="x", pady=(0, 10))
        header_frame.pack_propagate(False)

        tk.Label(header_frame,
                 text="ОБЩАЯ ТАБЛИЦА НАЦИОНАЛЬНОЙ ХОККЕЙНОЙ ЛИГИ",
                 font=("Segoe UI", 14, "bold"),
                 fg="white",
                 bg=self.nhl_primary).pack(expand=True)

        # Статистика лиги
        stats_frame = tk.Frame(league_frame, bg=self.bg_color)
        stats_frame.pack(fill="x", pady=(0, 10), padx=10)

        self.league_stats_label = tk.Label(stats_frame,
                                           font=self.normal_font,
                                           fg=self.nhl_primary,
                                           bg=self.bg_color,
                                           justify="left")
        self.league_stats_label.pack(anchor="w")

        # Treeview для таблицы лиги
        columns = ["#", "Команда", "Конф", "Д", "И", "В", "П", "ПО", "О", "ЗШ", "ПШ", "+/-", "Посл.5", "Дома",
                   "В гостях"]
        col_widths = {"#": 40, "Команда": 180, "Конф": 80, "Д": 40, "И": 40, "В": 40, "П": 40,
                      "ПО": 40, "О": 40, "ЗШ": 50, "ПШ": 50, "+/-": 50, "Посл.5": 70, "Дома": 70, "В гостях": 70}

        tree_frame, self.league_standings_tree = self.create_modern_treeview(league_frame, columns, col_widths,
                                                                             height=20)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Настраиваем колонки
        for col in columns:
            self.league_standings_tree.column(col, anchor="center")

        # Цветовое оформление для зон плей-офф
        self.league_standings_tree.tag_configure('playoff', background='#d4edda')  # Зеленый для плей-офф
        self.league_standings_tree.tag_configure('wildcard', background='#fff3cd')  # Желтый для wildcard
        self.league_standings_tree.tag_configure('out', background='#f8d7da')  # Красный для не прошедших

    def create_conference_standings_tabs(self, parent_notebook):
        """Создание вкладок с таблицами конференций"""
        # Eastern Conference
        east_frame = ttk.Frame(parent_notebook, style="Modern.TFrame")
        parent_notebook.add(east_frame, text="📈 Восточная конференция")

        # Заголовок
        east_header = tk.Frame(east_frame, bg="#0066b3", height=40)  # Синий для Востока
        east_header.pack(fill="x", pady=(0, 10))
        east_header.pack_propagate(False)

        tk.Label(east_header,
                 text="ВОСТОЧНАЯ КОНФЕРЕНЦИЯ",
                 font=("Segoe UI", 14, "bold"),
                 fg="white",
                 bg="#0066b3").pack(expand=True)

        # Treeview для Восточной конференции
        columns = ["#", "Команда", "Д", "И", "В", "П", "ПО", "О", "ЗШ", "ПШ", "+/-", "Посл.5", "Дома", "В гостях"]
        col_widths = {"#": 40, "Команда": 180, "Д": 40, "И": 40, "В": 40, "П": 40,
                      "ПО": 40, "О": 40, "ЗШ": 50, "ПШ": 50, "+/-": 50, "Посл.5": 70, "Дома": 70, "В гостях": 70}

        tree_frame, self.east_standings_tree = self.create_modern_treeview(east_frame, columns, col_widths, height=16)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Western Conference
        west_frame = ttk.Frame(parent_notebook, style="Modern.TFrame")
        parent_notebook.add(west_frame, text="📉 Западная конференция")

        # Заголовок
        west_header = tk.Frame(west_frame, bg="#c8102e", height=40)  # Красный для Запада
        west_header.pack(fill="x", pady=(0, 10))
        west_header.pack_propagate(False)

        tk.Label(west_header,
                 text="ЗАПАДНАЯ КОНФЕРЕНЦИЯ",
                 font=("Segoe UI", 14, "bold"),
                 fg="white",
                 bg="#c8102e").pack(expand=True)

        # Treeview для Западной конференции
        tree_frame, self.west_standings_tree = self.create_modern_treeview(west_frame, columns, col_widths, height=16)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Настраиваем колонки для обеих конференций
        for tree in [self.east_standings_tree, self.west_standings_tree]:
            for col in columns:
                tree.column(col, anchor="center")

            # Теги для плей-офф
            tree.tag_configure('division_leader', background='#cce5ff')  # Лидер дивизиона
            tree.tag_configure('playoff', background='#d4edda')  # Плей-офф
            tree.tag_configure('wildcard', background='#fff3cd')  # Wildcard
            tree.tag_configure('out', background='#f8d7da')  # Не прошедшие

    def create_division_standings_tabs(self, parent_notebook):
        """Создание вкладок с таблицами дивизионов"""
        # Создаем еще один Notebook для дивизионов
        divisions_notebook = ttk.Notebook(parent_notebook, style="Modern.TNotebook")
        parent_notebook.add(divisions_notebook, text="📊 Дивизионы")

        # Дивизионы Восточной конференции
        east_divisions = {
            "Atlantic Division": self.conferences["Eastern Conference"]["Atlantic Division"],
            "Metropolitan Division": self.conferences["Eastern Conference"]["Metropolitan Division"]
        }

        # Дивизионы Западной конференции
        west_divisions = {
            "Central Division": self.conferences["Western Conference"]["Central Division"],
            "Pacific Division": self.conferences["Western Conference"]["Pacific Division"]
        }

        # Цвета для дивизионов
        division_colors = {
            "Atlantic Division": "#1e90ff",
            "Metropolitan Division": "#4682b4",
            "Central Division": "#dc143c",
            "Pacific Division": "#ff6347"
        }

        # Объединяем все дивизионы
        all_divisions = {}
        all_divisions.update(east_divisions)
        all_divisions.update(west_divisions)

        # Создаем вкладки для всех дивизионов
        for division_name, teams_list in all_divisions.items():
            div_frame = ttk.Frame(divisions_notebook, style="Modern.TFrame")

            # Используем короткое название для вкладки
            short_name = self.get_division_short_name(division_name)
            divisions_notebook.add(div_frame, text=short_name)

            # Заголовок
            div_header = tk.Frame(div_frame, bg=division_colors.get(division_name, self.nhl_primary), height=40)
            div_header.pack(fill="x", pady=(0, 10))
            div_header.pack_propagate(False)

            tk.Label(div_header,
                     text=f"ДИВИЗИОН {division_name.upper()}",
                     font=("Segoe UI", 12, "bold"),
                     fg="white",
                     bg=division_colors.get(division_name, self.nhl_primary)).pack(expand=True)

            # Treeview для дивизиона
            columns = ["#", "Команда", "И", "В", "П", "ПО", "О", "ЗШ", "ПШ", "+/-", "Посл.5", "В дивизионе"]
            col_widths = {"#": 40, "Команда": 180, "И": 40, "В": 40, "П": 40,
                          "ПО": 40, "О": 40, "ЗШ": 50, "ПШ": 50, "+/-": 50,
                          "Посл.5": 70, "В дивизионе": 100}

            tree_frame, div_tree = self.create_modern_treeview(div_frame, columns, col_widths, height=8)
            tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

            # Настраиваем колонки
            for col in columns:
                div_tree.column(col, anchor="center")

            # Сохраняем ссылку на дерево с правильным именем
            # Убираем "Division" и создаем имя атрибута
            attr_name = division_name.replace(" Division", "").lower().replace(" ", "_") + "_tree"
            setattr(self, attr_name, div_tree)

    def update_standings_tables(self):
        """Обновление всех турнирных таблиц"""
        # Рассчитываем статистику команд
        team_stats = self.calculate_team_statistics()

        # Обновляем общую таблицу лиги
        self.update_league_standings(team_stats)

        # Обновляем таблицы конференций
        self.update_conference_standings(team_stats)

        # Обновляем таблицы дивизионов
        self.update_division_standings(team_stats)

        # Обновляем статистику лиги
        self.update_league_statistics(team_stats)

        self.set_status("✅ Турнирные таблицы обновлены", "success")

    def calculate_team_statistics(self):
        """Расчет статистики команд на основе сыгранных матчей"""
        team_stats = {}

        # Инициализация статистики для всех команд
        for team in self.teams:
            team_stats[team] = {
                'games': 0, 'wins': 0, 'losses': 0, 'ot_losses': 0,
                'points': 0, 'goals_for': 0, 'goals_against': 0,
                'home_games': 0, 'home_wins': 0, 'home_losses': 0, 'home_ot_losses': 0,
                'away_games': 0, 'away_wins': 0, 'away_losses': 0, 'away_ot_losses': 0,
                'division_games': 0, 'division_wins': 0, 'division_losses': 0, 'division_ot_losses': 0,
                'division_points': 0,  # Добавляем очки в дивизионе
                'last_5': [],  # Результаты последних 5 игр
                'streak': {'type': '', 'count': 0},  # Серия
                'conference': '',
                'division': ''
            }

        # Заполняем конференции и дивизионы
        for conference_name, divisions in self.conferences.items():
            for division_name, teams in divisions.items():
                for team in teams:
                    if team in team_stats:
                        team_stats[team]['conference'] = conference_name
                        team_stats[team]['division'] = division_name

        # Обрабатываем все матчи
        for match in self.matches:
            team1 = match.get('team1', '')
            team2 = match.get('team2', '')
            score1 = match.get('score1', 0)
            score2 = match.get('score2', 0)
            overtime = match.get('overtime', False)
            shootout = match.get('shootout', False)

            if not team1 or not team2:
                continue

            if team1 not in team_stats or team2 not in team_stats:
                continue

            # Определяем, какой это результат
            is_ot = overtime or shootout

            # Обновляем общую статистику
            team_stats[team1]['games'] += 1
            team_stats[team2]['games'] += 1

            team_stats[team1]['goals_for'] += score1
            team_stats[team1]['goals_against'] += score2
            team_stats[team2]['goals_for'] += score2
            team_stats[team2]['goals_against'] += score1

            # Статистика дома/в гостях
            # Предполагаем, что team2 - хозяева
            team_stats[team1]['away_games'] += 1
            team_stats[team2]['home_games'] += 1

            # Определяем результат матча
            if score1 > score2:
                # Победа гостей
                team_stats[team1]['wins'] += 1
                team_stats[team1]['away_wins'] += 1
                team_stats[team1]['points'] += 2

                if is_ot:
                    team_stats[team2]['ot_losses'] += 1
                    team_stats[team2]['home_ot_losses'] += 1
                    team_stats[team2]['points'] += 1
                    result1 = 'W'
                    result2 = 'O'  # Поражение в овертайме
                else:
                    team_stats[team2]['losses'] += 1
                    team_stats[team2]['home_losses'] += 1
                    result1 = 'W'
                    result2 = 'L'

            else:
                # Победа хозяев
                team_stats[team2]['wins'] += 1
                team_stats[team2]['home_wins'] += 1
                team_stats[team2]['points'] += 2

                if is_ot:
                    team_stats[team1]['ot_losses'] += 1
                    team_stats[team1]['away_ot_losses'] += 1
                    team_stats[team1]['points'] += 1
                    result1 = 'O'  # Поражение в овертайме
                    result2 = 'W'
                else:
                    team_stats[team1]['losses'] += 1
                    team_stats[team1]['away_losses'] += 1
                    result1 = 'L'
                    result2 = 'W'

            # Добавляем результат в последние игры
            team_stats[team1]['last_5'].append(result1)
            team_stats[team2]['last_5'].append(result2)

            # Статистика в дивизионе (если команды из одного дивизиона)
            if team_stats[team1]['division'] == team_stats[team2]['division']:
                team_stats[team1]['division_games'] += 1
                team_stats[team2]['division_games'] += 1

                if score1 > score2:
                    team_stats[team1]['division_wins'] += 1
                    team_stats[team1]['division_points'] += 2
                    if is_ot:
                        team_stats[team2]['division_ot_losses'] += 1
                        team_stats[team2]['division_points'] += 1
                    else:
                        team_stats[team2]['division_losses'] += 1
                else:
                    team_stats[team2]['division_wins'] += 1
                    team_stats[team2]['division_points'] += 2
                    if is_ot:
                        team_stats[team1]['division_ot_losses'] += 1
                        team_stats[team1]['division_points'] += 1
                    else:
                        team_stats[team1]['division_losses'] += 1

        # Ограничиваем последние 5 игр
        for team in team_stats:
            team_stats[team]['last_5'] = team_stats[team]['last_5'][-5:]

        return team_stats

    def update_division_table(self, tree, teams, division_name):
        """Обновление таблицы конкретного дивизиона"""
        # Очищаем дерево
        for item in tree.get_children():
            tree.delete(item)

        # Сортируем команды в дивизионе
        sorted_teams = sorted(teams.items(),
                              key=lambda x: (-x[1]['division_points'],  # Сначала по очкам в дивизионе
                                             -x[1]['division_wins'],  # Затем по победам в дивизионе
                                             -x[1]['points'],  # Затем по общим очкам
                                             -x[1]['wins'],  # Затем по общим победам
                                             -(x[1]['goals_for'] - x[1]['goals_against'])))  # Затем по разнице шайб

        # Заполняем таблицу
        for i, (team_name, stats) in enumerate(sorted_teams):
            # Форматируем последние 5 игр
            last_5 = ''.join(stats['last_5'])
            if len(last_5) < 5:
                last_5 = '-' * (5 - len(last_5)) + last_5

            # Расчет разницы шайб
            goal_diff = stats['goals_for'] - stats['goals_against']

            # Статистика в дивизионе
            division_losses = stats.get('division_losses', 0)
            division_ot_losses = stats.get('division_ot_losses', 0)
            div_record = f"{stats['division_wins']}-{division_losses}-{division_ot_losses}"

            values = [
                i + 1,  # Место в дивизионе
                team_name[:25],  # Команда
                stats['games'],  # Игры
                stats['wins'],  # Победы
                stats['losses'],  # Поражения
                stats['ot_losses'],  # Поражения в овертайме
                stats['points'],  # Очки
                stats['goals_for'],  # Забито
                stats['goals_against'],  # Пропущено
                f"{goal_diff:+}",  # Разница шайб
                last_5,  # Последние 5 игр
                div_record  # В дивизионе (W-L-OT)
            ]

            tree.insert("", "end", values=values)

    def get_division_short_name(self, division_name):
        """Получение короткого названия дивизиона"""
        short_names = {
            "Atlantic Division": "ATL",
            "Metropolitan Division": "METRO",
            "Central Division": "CEN",
            "Pacific Division": "PAC"
        }
        return short_names.get(division_name, division_name[:4])

    def update_league_standings(self, team_stats):
        """Обновление общей таблицы лиги"""
        # Очищаем дерево
        for item in self.league_standings_tree.get_children():
            self.league_standings_tree.delete(item)

        # Сортируем команды по очкам
        sorted_teams = sorted(team_stats.items(),
                              key=lambda x: (-x[1]['points'],
                                             -x[1]['wins'],
                                             -(x[1]['goals_for'] - x[1]['goals_against'])))

        # Определяем зоны плей-офф (первые 16 команд в лиге)
        playoff_cutoff = 16

        # Заполняем таблицу
        for i, (team_name, stats) in enumerate(sorted_teams):
            # Определяем тэг в зависимости от позиции
            tags = []
            if i < playoff_cutoff:
                tags.append('playoff')
            else:
                tags.append('out')

            # Форматируем последние 5 игр
            last_5 = ''.join(stats['last_5'])
            if len(last_5) < 5:
                last_5 = '-' * (5 - len(last_5)) + last_5

            # Расчет разницы шайб
            goal_diff = stats['goals_for'] - stats['goals_against']

            # Статистика дома/в гостях
            home_record = f"{stats['home_wins']}-{stats['home_losses']}-{stats['home_ot_losses']}"
            away_record = f"{stats['away_wins']}-{stats['away_losses']}-{stats['away_ot_losses']}"

            # Сокращаем названия конференций и дивизионов
            conference_short = "Вост" if "Eastern" in stats['conference'] else "Зап"
            division_short = self.get_division_short_name(stats['division'])

            values = [
                i + 1,  # Место
                team_name[:25],  # Команда
                conference_short,  # Конференция
                division_short,  # Дивизион
                stats['games'],  # Игры
                stats['wins'],  # Победы
                stats['losses'],  # Поражения
                stats['ot_losses'],  # Поражения в овертайме
                stats['points'],  # Очки
                stats['goals_for'],  # Забито
                stats['goals_against'],  # Пропущено
                f"{goal_diff:+}",  # Разница шайб
                last_5,  # Последние 5 игр
                home_record,  # Дома
                away_record  # В гостях
            ]

            self.league_standings_tree.insert("", "end", values=values, tags=tags)

    def update_conference_standings(self, team_stats):
        """Обновление таблиц конференций"""
        # Разделяем команды по конференциям
        east_teams = {}
        west_teams = {}

        for team, stats in team_stats.items():
            if "Eastern" in stats['conference']:
                east_teams[team] = stats
            elif "Western" in stats['conference']:
                west_teams[team] = stats

        # Обновляем Восточную конференцию
        self.update_conference_table(self.east_standings_tree, east_teams, "Eastern")

        # Обновляем Западную конференцию
        self.update_conference_table(self.west_standings_tree, west_teams, "Western")

    def update_conference_table(self, tree, teams, conference):
        """Обновление таблицы конкретной конференции"""
        # Очищаем дерево
        for item in tree.get_children():
            tree.delete(item)

        # Сортируем команды (в конференциях свои правила сортировки)
        sorted_teams = sorted(teams.items(),
                              key=lambda x: (-x[1]['points'],
                                             -x[1]['wins'],
                                             -(x[1]['goals_for'] - x[1]['goals_against'])))

        # В каждой конференции 8 команд проходят в плей-офф
        playoff_cutoff = 8

        # Заполняем таблицу
        for i, (team_name, stats) in enumerate(sorted_teams):
            # Определяем тэги
            tags = []

            # Первые 3 команды в каждом дивизионе проходят напрямую
            # Остальные 2 места - wildcard
            if i < 3:
                tags.append('division_leader')
            elif i < playoff_cutoff:
                tags.append('playoff')
            else:
                tags.append('out')

            # Форматируем данные
            last_5 = ''.join(stats['last_5'])
            if len(last_5) < 5:
                last_5 = '-' * (5 - len(last_5)) + last_5

            goal_diff = stats['goals_for'] - stats['goals_against']
            home_record = f"{stats['home_wins']}-{stats['home_losses']}-{stats['home_ot_losses']}"
            away_record = f"{stats['away_wins']}-{stats['away_losses']}-{stats['away_ot_losses']}"

            values = [
                i + 1,  # Место в конференции
                team_name[:25],  # Команда
                self.get_division_short_name(stats['division']),  # Дивизион
                stats['games'],  # Игры
                stats['wins'],  # Победы
                stats['losses'],  # Поражения
                stats['ot_losses'],  # Поражения в овертайме
                stats['points'],  # Очки
                stats['goals_for'],  # Забито
                stats['goals_against'],  # Пропущено
                f"{goal_diff:+}",  # Разница шайб
                last_5,  # Последние 5 игр
                home_record,  # Дома
                away_record  # В гостях
            ]

            tree.insert("", "end", values=values, tags=tags)

    def update_division_standings(self, team_stats):
        """Обновление таблиц дивизионов"""
        # Группируем команды по дивизионам
        divisions = {}

        for team, stats in team_stats.items():
            division = stats['division']
            if division:
                if division not in divisions:
                    divisions[division] = {}
                divisions[division][team] = stats

        # Обновляем каждый дивизион
        for division_name, teams in divisions.items():
            # Создаем имя атрибута для дерева
            tree_name = division_name.lower().replace(" ", "_").replace("-", "_").replace("division", "").strip(
                '_') + "_tree"

            if hasattr(self, tree_name):
                tree = getattr(self, tree_name)
                self.update_division_table(tree, teams, division_name)
            else:
                # Если дерево не найдено, выводим отладочную информацию
                print(f"Дерево не найдено: {tree_name}")
                print(f"Доступные атрибуты: {[attr for attr in dir(self) if 'tree' in attr]}")

    def update_division_table(self, tree, teams, division_name):
        """Обновление таблицы конкретного дивизиона"""
        # Очищаем дерево
        for item in tree.get_children():
            tree.delete(item)

        # Сортируем команды в дивизионе
        sorted_teams = sorted(teams.items(),
                              key=lambda x: (-x[1]['points'],
                                             -x[1]['division_wins'],
                                             -x[1]['wins'],
                                             -(x[1]['goals_for'] - x[1]['goals_against'])))

        # Заполняем таблицу
        for i, (team_name, stats) in enumerate(sorted_teams):
            # Форматируем данные
            last_5 = ''.join(stats['last_5'])
            if len(last_5) < 5:
                last_5 = '-' * (5 - len(last_5)) + last_5

            goal_diff = stats['goals_for'] - stats['goals_against']

            # Статистика в дивизионе
            div_record = f"{stats['division_wins']}-{stats['division_games'] - stats['division_wins']}"

            values = [
                i + 1,  # Место в дивизионе
                team_name[:25],  # Команда
                stats['games'],  # Игры
                stats['wins'],  # Победы
                stats['losses'],  # Поражения
                stats['ot_losses'],  # Поражения в овертайме
                stats['points'],  # Очки
                stats['goals_for'],  # Забито
                stats['goals_against'],  # Пропущено
                f"{goal_diff:+}",  # Разница шайб
                last_5,  # Последние 5 игр
                div_record  # В дивизионе
            ]

            tree.insert("", "end", values=values)

    def get_division_short_name(self, division_name):
        """Получение короткого названия дивизиона"""
        short_names = {
            "Atlantic Division": "АТЛ",
            "Metropolitan Division": "СТОЛ",
            "Central Division": "ЦЕНТР",
            "Pacific Division": "ТИХ"
        }
        return short_names.get(division_name, division_name[:3])

    def update_league_statistics(self, team_stats):
        """Обновление статистики лиги"""
        if not team_stats:
            return

        total_games = sum(stats['games'] for stats in team_stats.values()) // 2
        total_goals = sum(stats['goals_for'] for stats in team_stats.values())

        if total_games > 0:
            avg_goals_per_game = total_goals / total_games / 2
        else:
            avg_goals_per_game = 0

        # Находим лидеров
        points_leaders = sorted(team_stats.items(), key=lambda x: -x[1]['points'])[:3]
        goal_leaders = sorted(team_stats.items(), key=lambda x: -(x[1]['goals_for'] - x[1]['goals_against']))[:3]

        stats_text = f"""
        📊 СТАТИСТИКА ЛИГИ:
        • Всего матчей: {total_games}
        • Всего голов: {total_goals}
        • Среднее голов за матч: {avg_goals_per_game:.2f}

        🥇 ЛИДЕРЫ:
        • По очкам: {', '.join([f"{team[0]} ({team[1]['points']})" for team in points_leaders])}
        • По разнице шайб: {', '.join([f"{team[0]} ({team[1]['goals_for'] - team[1]['goals_against']:+})" for team in goal_leaders])}
        """

        self.league_stats_label.config(text=stats_text)

    def show_league_stats(self):
        """Показать подробную статистику лиги"""
        team_stats = self.calculate_team_statistics()

        if not team_stats:
            messagebox.showinfo("Статистика лиги", "Нет данных для отображения статистики.")
            return

        # Создаем окно с подробной статистикой
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Подробная статистика NHL")
        stats_window.geometry("800x600")
        stats_window.configure(bg=self.bg_color)
        stats_window.transient(self.root)

        # Создаем Notebook для разных видов статистики
        stats_notebook = ttk.Notebook(stats_window, style="Modern.TNotebook")
        stats_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # 1. Общая статистика
        general_frame = ttk.Frame(stats_notebook, style="Modern.TFrame")
        stats_notebook.add(general_frame, text="📈 Общая")

        general_text = self.get_general_stats_text(team_stats)
        general_widget = scrolledtext.ScrolledText(general_frame,
                                                   wrap=tk.WORD,
                                                   font=self.normal_font,
                                                   bg="white",
                                                   fg=self.text_color)
        general_widget.pack(fill="both", expand=True)
        general_widget.insert("1.0", general_text)
        general_widget.config(state="disabled")

        # 2. Статистика команд
        teams_frame = ttk.Frame(stats_notebook, style="Modern.TFrame")
        stats_notebook.add(teams_frame, text="🏒 Команды")

        teams_text = self.get_teams_stats_text(team_stats)
        teams_widget = scrolledtext.ScrolledText(teams_frame,
                                                 wrap=tk.WORD,
                                                 font=self.mono_font,
                                                 bg="white",
                                                 fg=self.text_color)
        teams_widget.pack(fill="both", expand=True)
        teams_widget.insert("1.0", teams_text)
        teams_widget.config(state="disabled")

        # 3. Рекорды
        records_frame = ttk.Frame(stats_notebook, style="Modern.TFrame")
        stats_notebook.add(records_frame, text="🏆 Рекорды")

        records_text = self.get_records_text(team_stats)
        records_widget = scrolledtext.ScrolledText(records_frame,
                                                   wrap=tk.WORD,
                                                   font=self.normal_font,
                                                   bg="white",
                                                   fg=self.text_color)
        records_widget.pack(fill="both", expand=True)
        records_widget.insert("1.0", records_text)
        records_widget.config(state="disabled")

    def get_general_stats_text(self, team_stats):
        """Получение текста общей статистики"""
        total_games = sum(stats['games'] for stats in team_stats.values()) // 2
        total_goals = sum(stats['goals_for'] for stats in team_stats.values())
        total_overtime = sum(stats['ot_losses'] for stats in team_stats.values())

        if total_games > 0:
            avg_goals_per_game = total_goals / total_games / 2
            overtime_percentage = (total_overtime / total_games) * 100
        else:
            avg_goals_per_game = 0
            overtime_percentage = 0

        text = f"""
        {'=' * 70}
        ОБЩАЯ СТАТИСТИКА NHL СЕЗОНА
        {'=' * 70}

        📊 ОСНОВНЫЕ ПОКАЗАТЕЛИ:
        • Всего сыграно матчей: {total_games}
        • Всего забито голов: {total_goals}
        • Среднее голов за матч: {avg_goals_per_game:.2f}
        • Матчей в овертайме: {total_overtime} ({overtime_percentage:.1f}%)
        • Всего команд: {len(team_stats)}

        {'=' * 70}
        РАСПРЕДЕЛЕНИЕ ПО КОНФЕРЕНЦИЯМ:
        {'=' * 70}
        """

        # Статистика по конференциям
        east_stats = {team: stats for team, stats in team_stats.items() if "Eastern" in stats['conference']}
        west_stats = {team: stats for team, stats in team_stats.items() if "Western" in stats['conference']}

        if east_stats:
            east_points = sum(stats['points'] for stats in east_stats.values())
            east_games = sum(stats['games'] for stats in east_stats.values()) // 2
            text += f"\nВОСТОЧНАЯ КОНФЕРЕНЦИЯ:"
            text += f"\n• Команд: {len(east_stats)}"
            text += f"\n• Всего очков: {east_points}"
            text += f"\n• Матчей: {east_games}"
            text += f"\n• Среднее очков за игру: {east_points / east_games:.2f}" if east_games > 0 else ""

        if west_stats:
            west_points = sum(stats['points'] for stats in west_stats.values())
            west_games = sum(stats['games'] for stats in west_stats.values()) // 2
            text += f"\n\nЗАПАДНАЯ КОНФЕРЕНЦИЯ:"
            text += f"\n• Команд: {len(west_stats)}"
            text += f"\n• Всего очков: {west_points}"
            text += f"\n• Матчей: {west_games}"
            text += f"\n• Среднее очков за игру: {west_points / west_games:.2f}" if west_games > 0 else ""

        text += f"\n\n{'=' * 70}"
        text += f"\nОБНОВЛЕНО: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        text += f"\n{'=' * 70}"

        return text

    def get_teams_stats_text(self, team_stats):
        """Получение текста статистики команд"""
        text = f"""
        {'=' * 90}
        ПОДРОБНАЯ СТАТИСТИКА КОМАНД
        {'=' * 90}
        """

        # Сортируем команды по очкам
        sorted_teams = sorted(team_stats.items(), key=lambda x: -x[1]['points'])

        for i, (team, stats) in enumerate(sorted_teams):
            win_percentage = (stats['wins'] / stats['games'] * 100) if stats['games'] > 0 else 0
            goal_diff = stats['goals_for'] - stats['goals_against']

            text += f"\n{i + 1:2d}. {team:25} | И:{stats['games']:3d} В:{stats['wins']:3d} П:{stats['losses']:3d} "
            text += f"ПО:{stats['ot_losses']:3d} О:{stats['points']:3d} | "
            text += f"ЗШ:{stats['goals_for']:3d} ПШ:{stats['goals_against']:3d} "
            text += f"РШ:{goal_diff:+3d} | "
            text += f"Д:{stats['home_wins']}-{stats['home_losses']}-{stats['home_ot_losses']} "
            text += f"Г:{stats['away_wins']}-{stats['away_losses']}-{stats['away_ot_losses']} "
            text += f"%В:{win_percentage:5.1f}"

        text += f"\n\n{'=' * 90}"
        text += f"\nВСЕГО КОМАНД: {len(team_stats)}"
        text += f"\n{'=' * 90}"

        return text

    def get_records_text(self, team_stats):
        """Получение текста с рекордами"""
        if not team_stats:
            return "Нет данных для отображения рекордов."

        text = f"""
        {'=' * 70}
        РЕКОРДЫ СЕЗОНА
        {'=' * 70}
        """

        # Находим рекордсменов
        # Самые результативные
        max_points = max(stats['points'] for stats in team_stats.values())
        points_leaders = [team for team, stats in team_stats.items() if stats['points'] == max_points]

        # Лучшая разница шайб
        max_goal_diff = max(stats['goals_for'] - stats['goals_against'] for stats in team_stats.values())
        goal_diff_leaders = [team for team, stats in team_stats.items() if
                             stats['goals_for'] - stats['goals_against'] == max_goal_diff]

        # Лучший процент побед
        win_percentages = {}
        for team, stats in team_stats.items():
            if stats['games'] > 0:
                win_percentages[team] = (stats['wins'] / stats['games']) * 100

        if win_percentages:
            max_win_pct = max(win_percentages.values())
            win_pct_leaders = [team for team, pct in win_percentages.items() if pct == max_win_pct]
        else:
            max_win_pct = 0
            win_pct_leaders = []

        # Лучшая домашняя команда
        home_records = {}
        for team, stats in team_stats.items():
            if stats['home_games'] > 0:
                home_records[team] = (stats['home_wins'] / stats['home_games']) * 100

        if home_records:
            max_home_pct = max(home_records.values())
            home_leaders = [team for team, pct in home_records.items() if pct == max_home_pct]
        else:
            max_home_pct = 0
            home_leaders = []

        # Лучшая выездная команда
        away_records = {}
        for team, stats in team_stats.items():
            if stats['away_games'] > 0:
                away_records[team] = (stats['away_wins'] / stats['away_games']) * 100

        if away_records:
            max_away_pct = max(away_records.values())
            away_leaders = [team for team, pct in away_records.items() if pct == max_away_pct]
        else:
            max_away_pct = 0
            away_leaders = []

        text += f"\n🏆 САМЫЕ РЕЗУЛЬТАТИВНЫЕ КОМАНДЫ:"
        text += f"\n• {' '.join(points_leaders)} - {max_points} очков"

        text += f"\n\n🥅 ЛУЧШАЯ РАЗНИЦА ШАЙБ:"
        text += f"\n• {' '.join(goal_diff_leaders)} - {max_goal_diff:+}"

        text += f"\n\n📈 ЛУЧШИЙ ПРОЦЕНТ ПОБЕД:"
        text += f"\n• {' '.join(win_pct_leaders)} - {max_win_pct:.1f}%"

        text += f"\n\n🏠 ЛУЧШАЯ ДОМАШНЯЯ КОМАНДА:"
        text += f"\n• {' '.join(home_leaders)} - {max_home_pct:.1f}% побед дома"

        text += f"\n\n✈️ ЛУЧШАЯ ВЫЕЗДНАЯ КОМАНДА:"
        text += f"\n• {' '.join(away_leaders)} - {max_away_pct:.1f}% побед в гостях"

        text += f"\n\n{'=' * 70}"

        return text

    def create_division_table(self, parent_frame, conference_name, division_name):
        """Создание таблицы для дивизиона"""
        # Рамка для дивизиона
        division_frame = tk.LabelFrame(parent_frame,
                                       text=f" {division_name} ",
                                       font=("Segoe UI", 12, "bold"),
                                       fg=self.nhl_primary,
                                       bg=self.bg_color,
                                       relief="solid",
                                       bd=1)
        division_frame.pack(fill="x", padx=10, pady=10)

        # Создаем Treeview для дивизиона
        columns = ["#", "Команда", "М", "В", "П", "ПО", "О", "ШЗ", "ШП", "+/-"]
        col_widths = {"#": 40, "Команда": 180, "М": 40, "В": 40, "П": 40,
                      "ПО": 50, "О": 50, "ШЗ": 60, "ШП": 60, "+/-": 50}

        tree_frame, tree = self.create_modern_treeview(division_frame, columns, col_widths, height=10)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Сохраняем ссылку на дерево
        tree_id = f"{conference_name}_{division_name}".replace(" ", "_").lower()
        setattr(self, f'division_tree_{tree_id}', tree)

    def refresh_team_stats(self):
        """Обновление турнирной таблицы"""
        # Рассчитываем статистику команд
        team_stats = self.calculate_team_stats()

        # Обновляем таблицы для каждого дивизиона
        for conference_name, divisions in self.conferences.items():
            for division_name, teams in divisions.items():
                tree_id = f"{conference_name}_{division_name}".replace(" ", "_").lower()
                tree_attr = f'division_tree_{tree_id}'

                if hasattr(self, tree_attr):
                    tree = getattr(self, tree_attr)

                    # Очищаем дерево
                    for item in tree.get_children():
                        tree.delete(item)

                    # Собираем статистику команд этого дивизиона
                    division_stats = []
                    for team_name in teams:
                        if team_name in team_stats:
                            stats = team_stats[team_name]
                            division_stats.append((team_name, stats))

                    # Сортируем команды по очкам
                    division_stats.sort(key=lambda x: (-x[1]['points'],
                                                       -(x[1]['goals_for'] - x[1]['goals_against']),
                                                       -x[1]['goals_for']))

                    # Заполняем таблицу
                    for i, (team_name, stats) in enumerate(division_stats):
                        goal_difference = stats['goals_for'] - stats['goals_against']

                        values = [
                            i + 1,  # Место
                            team_name,  # Команда
                            stats['games'],  # Матчи
                            stats['wins'],  # Победы
                            stats['losses'],  # Поражения
                            stats['ot_losses'],  # Поражения в ОТ
                            stats['points'],  # Очки
                            stats['goals_for'],  # Забито
                            stats['goals_against'],  # Пропущено
                            f"{goal_difference:+}"  # Разница
                        ]

                        tree.insert("", "end", values=values)

        self.set_status("✅ Турнирная таблица обновлена", "success")

    def calculate_team_stats(self):
        """Расчет статистики команд по всем матчам"""
        team_stats = {}

        for match in self.matches:
            team1 = match.get('team1', '')
            team2 = match.get('team2', '')
            score1 = match.get('score1', 0)
            score2 = match.get('score2', 0)
            overtime = match.get('overtime', False)
            shootout = match.get('shootout', False)

            # Инициализируем статистику команд
            for team in [team1, team2]:
                if team not in team_stats:
                    team_stats[team] = {
                        'games': 0, 'wins': 0, 'losses': 0, 'ot_losses': 0,
                        'points': 0, 'goals_for': 0, 'goals_against': 0
                    }

            # Обновляем статистику
            team_stats[team1]['games'] += 1
            team_stats[team2]['games'] += 1

            team_stats[team1]['goals_for'] += score1
            team_stats[team1]['goals_against'] += score2
            team_stats[team2]['goals_for'] += score2
            team_stats[team2]['goals_against'] += score1

            if score1 > score2:
                team_stats[team1]['wins'] += 1
                team_stats[team1]['points'] += 2
                if overtime or shootout:
                    team_stats[team2]['ot_losses'] += 1
                    team_stats[team2]['points'] += 1
                else:
                    team_stats[team2]['losses'] += 1
            else:
                team_stats[team2]['wins'] += 1
                team_stats[team2]['points'] += 2
                if overtime or shootout:
                    team_stats[team1]['ot_losses'] += 1
                    team_stats[team1]['points'] += 1
                else:
                    team_stats[team1]['losses'] += 1

        return team_stats

    def create_roster_management_tab(self):
        """Создание вкладки для управления ростером команды"""
        frame = ttk.Frame(self.notebook, style="Modern.TFrame")
        self.notebook.add(frame, text="👥 Управление ростером")

        # Основной контейнер
        main_container = tk.Frame(frame, bg=self.bg_color)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Верхняя панель выбора команды
        top_panel = tk.Frame(main_container, bg=self.bg_color)
        top_panel.pack(fill="x", pady=(0, 20))

        tk.Label(top_panel,
                 text="Управление ростером команды:",
                 font=self.header_font,
                 fg=self.nhl_primary,
                 bg=self.bg_color).pack(side="left", padx=(0, 10))

        self.roster_team_var = tk.StringVar()
        team_combo = ttk.Combobox(top_panel,
                                  textvariable=self.roster_team_var,
                                  values=self.teams,
                                  state="readonly",
                                  width=30,
                                  font=self.normal_font)
        team_combo.pack(side="left", padx=(0, 20))
        team_combo.current(0)

        ttk.Button(top_panel,
                   text="📋 Загрузить ростер",
                   style="Modern.TButton",
                   command=lambda: self.load_roster_data(self.roster_team_var.get())).pack(side="left", padx=5)

        # Основное содержимое
        content_frame = tk.Frame(main_container, bg=self.bg_color)
        content_frame.pack(fill="both", expand=True)

        # Левая панель - полевые игроки
        players_frame = tk.LabelFrame(content_frame,
                                      text=" Полевые игроки ",
                                      font=("Segoe UI", 12, "bold"),
                                      fg=self.nhl_primary,
                                      bg=self.bg_color,
                                      relief="solid",
                                      bd=1)
        players_frame.pack(side="left", fill="both", expand=True, padx=(0, 5), pady=5)

        # Создаем таблицу для полевых игроков
        player_columns = ["#", "Имя", "Позиция", "Рост", "Вес", "Возраст", "Дата рождения", "Место рождения"]
        col_widths = {"#": 50, "Имя": 150, "Позиция": 70, "Рост": 70, "Вес": 60, "Возраст": 60,
                      "Дата рождения": 100, "Место рождения": 120}

        self.roster_players_frame, self.roster_players_tree = self.create_modern_treeview(
            players_frame, player_columns, col_widths, height=12
        )
        self.roster_players_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Кнопки управления полевыми игроками
        player_buttons_frame = tk.Frame(players_frame, bg=self.bg_color)
        player_buttons_frame.pack(fill="x", padx=5, pady=(0, 5))

        ttk.Button(player_buttons_frame,
                   text="➕ Добавить игрока",
                   style="Success.TButton",
                   command=self.add_player_to_roster).pack(side="left", padx=2)

        ttk.Button(player_buttons_frame,
                   text="✏️ Редактировать",
                   style="Modern.TButton",
                   command=self.edit_player_in_roster).pack(side="left", padx=2)

        ttk.Button(player_buttons_frame,
                   text="🗑️ Удалить",
                   style="Accent.TButton",
                   command=self.delete_player_from_roster).pack(side="left", padx=2)

        # Правая панель - вратари
        goalies_frame = tk.LabelFrame(content_frame,
                                      text=" Вратари ",
                                      font=("Segoe UI", 12, "bold"),
                                      fg=self.nhl_accent,
                                      bg=self.bg_color,
                                      relief="solid",
                                      bd=1)
        goalies_frame.pack(side="right", fill="both", expand=True, padx=(5, 0), pady=5)

        # Создаем таблицу для вратарей
        goalie_columns = ["#", "Имя", "Стиль", "Рост", "Вес", "Возраст", "Дата рождения", "Место рождения"]
        col_widths = {"#": 50, "Имя": 150, "Стиль": 80, "Рост": 70, "Вес": 60, "Возраст": 60,
                      "Дата рождения": 100, "Место рождения": 120}

        self.roster_goalies_frame, self.roster_goalies_tree = self.create_modern_treeview(
            goalies_frame, goalie_columns, col_widths, height=12
        )
        self.roster_goalies_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Кнопки управления вратарями
        goalie_buttons_frame = tk.Frame(goalies_frame, bg=self.bg_color)
        goalie_buttons_frame.pack(fill="x", padx=5, pady=(0, 5))

        ttk.Button(goalie_buttons_frame,
                   text="➕ Добавить вратаря",
                   style="Success.TButton",
                   command=self.add_goalie_to_roster).pack(side="left", padx=2)

        ttk.Button(goalie_buttons_frame,
                   text="✏️ Редактировать",
                   style="Modern.TButton",
                   command=self.edit_goalie_in_roster).pack(side="left", padx=2)

        ttk.Button(goalie_buttons_frame,
                   text="🗑️ Удалить",
                   style="Accent.TButton",
                   command=self.delete_goalie_from_roster).pack(side="left", padx=2)

        # Нижняя панель с кнопками сохранения
        bottom_panel = tk.Frame(main_container, bg=self.bg_color)
        bottom_panel.pack(fill="x", pady=(20, 0))

        ttk.Button(bottom_panel,
                   text="💾 Сохранить ростер",
                   style="Success.TButton",
                   command=self.save_current_roster).pack(side="left", padx=5)

        ttk.Button(bottom_panel,
                   text="📤 Экспорт ростра",
                   style="Modern.TButton",
                   command=self.save_roster_to_file).pack(side="left", padx=5)

        ttk.Button(bottom_panel,
                   text="🔄 Создать стандартный ростер",
                   style="Modern.TButton",
                   command=self.create_default_rosters).pack(side="right", padx=5)

        # Загружаем данные первой команды
        self.load_roster_data(self.teams[0])

    def load_roster_data(self, team_name):
        """Загрузка роста команды"""
        self.current_roster_team = team_name

        # Очищаем таблицы
        for item in self.roster_players_tree.get_children():
            self.roster_players_tree.delete(item)

        for item in self.roster_goalies_tree.get_children():
            self.roster_goalies_tree.delete(item)

        # Загружаем полевых игроков
        players = self.team_rosters.get(team_name, [])
        for i, player in enumerate(players):
            values = [
                player.get('number', ''),
                player.get('name', ''),
                player.get('position', ''),
                player.get('height', ''),
                player.get('weight', ''),
                player.get('age', ''),
                player.get('birth_date', ''),
                player.get('birth_place', '')
            ]
            self.roster_players_tree.insert("", "end", values=values)

        # Загружаем вратарей
        goalies = self.team_goalies.get(team_name, [])
        for i, goalie in enumerate(goalies):
            values = [
                goalie.get('number', ''),
                goalie.get('name', ''),
                goalie.get('style', ''),
                goalie.get('height', ''),
                goalie.get('weight', ''),
                goalie.get('age', ''),
                goalie.get('birth_date', ''),
                goalie.get('birth_place', '')
            ]
            self.roster_goalies_tree.insert("", "end", values=values)

        self.set_status(f"✅ Загружен ростер команды {team_name}: {len(players)} игроков, {len(goalies)} вратарей",
                        "success")

    def add_player_to_roster(self):
        """Добавление полевого игрока в ростер"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление полевого игрока")
        dialog.geometry("500x500")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Заголовок
        tk.Label(dialog,
                 text="Добавление полевого игрока",
                 font=self.header_font,
                 fg=self.nhl_primary,
                 bg=self.bg_color).pack(pady=(10, 20))

        # Поля для ввода
        fields_frame = tk.Frame(dialog, bg=self.bg_color)
        fields_frame.pack(fill="x", padx=20)

        entries = {}
        field_configs = [
            ("Номер:", "number", tk.Entry, {"width": 10}),
            ("Имя:", "name", tk.Entry, {"width": 30}),
            ("Позиция:", "position", ttk.Combobox,
             {"values": ["C", "LW", "RW", "D"], "state": "readonly", "width": 28}),
            ("Рост:", "height", tk.Entry, {"width": 10}),
            ("Вес:", "weight", tk.Entry, {"width": 10}),
            ("Возраст:", "age", tk.Entry, {"width": 10}),
            ("Дата рождения:", "birth_date", tk.Entry, {"width": 20}),
            ("Место рождения:", "birth_place", tk.Entry, {"width": 30})
        ]

        for i, (label, field_name, widget_class, widget_args) in enumerate(field_configs):
            tk.Label(fields_frame,
                     text=label,
                     font=self.normal_font,
                     fg=self.text_color,
                     bg=self.bg_color,
                     anchor="w").grid(row=i, column=0, sticky="w", pady=5, padx=(0, 10))

            if widget_class == ttk.Combobox:
                var = tk.StringVar()
                widget = widget_class(fields_frame, textvariable=var, **widget_args)
                entries[field_name] = var
            else:
                var = tk.StringVar()
                widget = widget_class(fields_frame, textvariable=var, **widget_args)
                entries[field_name] = var

            widget.grid(row=i, column=1, sticky="w", pady=5)

        def save_player():
            """Сохранение игрока"""
            player_data = {}
            for field_name, var in entries.items():
                player_data[field_name] = var.get().strip()

            # Проверка обязательных полей
            if not player_data.get('name') or not player_data.get('number'):
                messagebox.showwarning("Внимание", "Заполните обязательные поля: Имя и Номер")
                return

            # Добавляем игрока в ростер
            team = self.current_roster_team
            if team in self.team_rosters:
                self.team_rosters[team].append(player_data)
            else:
                self.team_rosters[team] = [player_data]

            # Обновляем таблицу
            self.load_roster_data(team)

            dialog.destroy()
            self.set_status(f"✅ Игрок {player_data['name']} добавлен в ростер {team}", "success")

        # Кнопки
        button_frame = tk.Frame(dialog, bg=self.bg_color)
        button_frame.pack(fill="x", padx=20, pady=(20, 10))

        ttk.Button(button_frame,
                   text="💾 Сохранить",
                   style="Success.TButton",
                   command=save_player).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def edit_player_in_roster(self):
        """Редактирование полевого игрока в ростере"""
        selection = self.roster_players_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите игрока для редактирования", "warning")
            return

        # Получаем данные выбранного игрока
        selected_item = selection[0]
        item_index = self.roster_players_tree.index(selected_item)
        values = self.roster_players_tree.item(selected_item)['values']

        # Загружаем ростер команды
        team = self.current_roster_team
        players = self.team_rosters.get(team, [])

        if item_index >= len(players):
            self.set_status("⚠️ Неверный индекс игрока", "error")
            return

        player_data = players[item_index]

        # Создаем диалог редактирования
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование полевого игрока")
        dialog.geometry("500x500")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Заголовок
        tk.Label(dialog,
                 text="Редактирование полевого игрока",
                 font=self.header_font,
                 fg=self.nhl_primary,
                 bg=self.bg_color).pack(pady=(10, 20))

        # Поля для ввода
        fields_frame = tk.Frame(dialog, bg=self.bg_color)
        fields_frame.pack(fill="x", padx=20)

        entries = {}
        field_configs = [
            ("Номер:", "number", tk.Entry, {"width": 10}),
            ("Имя:", "name", tk.Entry, {"width": 30}),
            ("Позиция:", "position", ttk.Combobox,
             {"values": ["C", "LW", "RW", "D"], "state": "readonly", "width": 28}),
            ("Рост:", "height", tk.Entry, {"width": 10}),
            ("Вес:", "weight", tk.Entry, {"width": 10}),
            ("Возраст:", "age", tk.Entry, {"width": 10}),
            ("Дата рождения:", "birth_date", tk.Entry, {"width": 20}),
            ("Место рождения:", "birth_place", tk.Entry, {"width": 30})
        ]

        for i, (label, field_name, widget_class, widget_args) in enumerate(field_configs):
            tk.Label(fields_frame,
                     text=label,
                     font=self.normal_font,
                     fg=self.text_color,
                     bg=self.bg_color,
                     anchor="w").grid(row=i, column=0, sticky="w", pady=5, padx=(0, 10))

            current_value = player_data.get(field_name, '')

            if widget_class == ttk.Combobox:
                var = tk.StringVar(value=current_value)
                widget = widget_class(fields_frame, textvariable=var, **widget_args)
                entries[field_name] = var
            else:
                var = tk.StringVar(value=current_value)
                widget = widget_class(fields_frame, textvariable=var, **widget_args)
                entries[field_name] = var

            widget.grid(row=i, column=1, sticky="w", pady=5)

        def save_changes():
            """Сохранение изменений"""
            updated_data = {}
            for field_name, var in entries.items():
                updated_data[field_name] = var.get().strip()

            # Проверка обязательных полей
            if not updated_data.get('name') or not updated_data.get('number'):
                messagebox.showwarning("Внимание", "Заполните обязательные поля: Имя и Номер")
                return

            # Обновляем данные игрока
            players[item_index] = updated_data

            # Обновляем таблицу
            self.load_roster_data(team)

            dialog.destroy()
            self.set_status(f"✅ Игрок {updated_data['name']} обновлен", "success")

        # Кнопки
        button_frame = tk.Frame(dialog, bg=self.bg_color)
        button_frame.pack(fill="x", padx=20, pady=(20, 10))

        ttk.Button(button_frame,
                   text="💾 Сохранить",
                   style="Success.TButton",
                   command=save_changes).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def delete_player_from_roster(self):
        """Удаление полевого игрока из роста"""
        selection = self.roster_players_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите игрока для удаления", "warning")
            return

        # Получаем данные выбранного игрока
        selected_item = selection[0]
        item_index = self.roster_players_tree.index(selected_item)
        values = self.roster_players_tree.item(selected_item)['values']
        player_name = values[1] if len(values) > 1 else "Неизвестный игрок"

        # Подтверждение удаления
        if not messagebox.askyesno("Подтверждение удаления",
                                   f"Вы уверены, что хотите удалить игрока {player_name}?"):
            return

        # Удаляем игрока
        team = self.current_roster_team
        players = self.team_rosters.get(team, [])

        if 0 <= item_index < len(players):
            del players[item_index]

            # Обновляем таблицу
            self.load_roster_data(team)

            self.set_status(f"✅ Игрок {player_name} удален из роста", "success")
        else:
            self.set_status("⚠️ Неверный индекс игрока", "error")

    def add_goalie_to_roster(self):
        """Добавление вратаря в ростер"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление вратаря")
        dialog.geometry("500x500")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Заголовок
        tk.Label(dialog,
                 text="Добавление вратаря",
                 font=self.header_font,
                 fg=self.nhl_accent,
                 bg=self.bg_color).pack(pady=(10, 20))

        # Поля для ввода
        fields_frame = tk.Frame(dialog, bg=self.bg_color)
        fields_frame.pack(fill="x", padx=20)

        entries = {}
        field_configs = [
            ("Номер:", "number", tk.Entry, {"width": 10}),
            ("Имя:", "name", tk.Entry, {"width": 30}),
            ("Стиль игры:", "style", ttk.Combobox,
             {"values": ["Butterfly", "Hybrid", "Stand-up", "Modern"], "state": "readonly", "width": 27}),
            ("Рост:", "height", tk.Entry, {"width": 10}),
            ("Вес:", "weight", tk.Entry, {"width": 10}),
            ("Возраст:", "age", tk.Entry, {"width": 10}),
            ("Дата рождения:", "birth_date", tk.Entry, {"width": 20}),
            ("Место рождения:", "birth_place", tk.Entry, {"width": 30})
        ]

        for i, (label, field_name, widget_class, widget_args) in enumerate(field_configs):
            tk.Label(fields_frame,
                     text=label,
                     font=self.normal_font,
                     fg=self.text_color,
                     bg=self.bg_color,
                     anchor="w").grid(row=i, column=0, sticky="w", pady=5, padx=(0, 10))

            if widget_class == ttk.Combobox:
                var = tk.StringVar()
                widget = widget_class(fields_frame, textvariable=var, **widget_args)
                entries[field_name] = var
            else:
                var = tk.StringVar()
                widget = widget_class(fields_frame, textvariable=var, **widget_args)
                entries[field_name] = var

            widget.grid(row=i, column=1, sticky="w", pady=5)

        def save_goalie():
            """Сохранение вратаря"""
            goalie_data = {}
            for field_name, var in entries.items():
                goalie_data[field_name] = var.get().strip()

            # Проверка обязательных полей
            if not goalie_data.get('name') or not goalie_data.get('number'):
                messagebox.showwarning("Внимание", "Заполните обязательные поля: Имя и Номер")
                return

            # Добавляем вратаря в ростер
            team = self.current_roster_team
            if team in self.team_goalies:
                self.team_goalies[team].append(goalie_data)
            else:
                self.team_goalies[team] = [goalie_data]

            # Обновляем таблицу
            self.load_roster_data(team)

            dialog.destroy()
            self.set_status(f"✅ Вратарь {goalie_data['name']} добавлен в ростер {team}", "success")

        # Кнопки
        button_frame = tk.Frame(dialog, bg=self.bg_color)
        button_frame.pack(fill="x", padx=20, pady=(20, 10))

        ttk.Button(button_frame,
                   text="💾 Сохранить",
                   style="Success.TButton",
                   command=save_goalie).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def edit_goalie_in_roster(self):
        """Редактирование вратаря в ростере"""
        selection = self.roster_goalies_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите вратаря для редактирования", "warning")
            return

        # Получаем данные выбранного вратаря
        selected_item = selection[0]
        item_index = self.roster_goalies_tree.index(selected_item)
        values = self.roster_goalies_tree.item(selected_item)['values']

        # Загружаем ростер вратарей команды
        team = self.current_roster_team
        goalies = self.team_goalies.get(team, [])

        if item_index >= len(goalies):
            self.set_status("⚠️ Неверный индекс вратаря", "error")
            return

        goalie_data = goalies[item_index]

        # Создаем диалог редактирования
        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование вратаря")
        dialog.geometry("500x500")
        dialog.configure(bg=self.bg_color)
        dialog.transient(self.root)
        dialog.grab_set()

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")

        # Заголовок
        tk.Label(dialog,
                 text="Редактирование вратаря",
                 font=self.header_font,
                 fg=self.nhl_accent,
                 bg=self.bg_color).pack(pady=(10, 20))

        # Поля для ввода
        fields_frame = tk.Frame(dialog, bg=self.bg_color)
        fields_frame.pack(fill="x", padx=20)

        entries = {}
        field_configs = [
            ("Номер:", "number", tk.Entry, {"width": 10}),
            ("Имя:", "name", tk.Entry, {"width": 30}),
            ("Стиль игры:", "style", ttk.Combobox,
             {"values": ["Butterfly", "Hybrid", "Stand-up", "Modern"], "state": "readonly", "width": 27}),
            ("Рост:", "height", tk.Entry, {"width": 10}),
            ("Вес:", "weight", tk.Entry, {"width": 10}),
            ("Возраст:", "age", tk.Entry, {"width": 10}),
            ("Дата рождения:", "birth_date", tk.Entry, {"width": 20}),
            ("Место рождения:", "birth_place", tk.Entry, {"width": 30})
        ]

        for i, (label, field_name, widget_class, widget_args) in enumerate(field_configs):
            tk.Label(fields_frame,
                     text=label,
                     font=self.normal_font,
                     fg=self.text_color,
                     bg=self.bg_color,
                     anchor="w").grid(row=i, column=0, sticky="w", pady=5, padx=(0, 10))

            current_value = goalie_data.get(field_name, '')

            if widget_class == ttk.Combobox:
                var = tk.StringVar(value=current_value)
                widget = widget_class(fields_frame, textvariable=var, **widget_args)
                entries[field_name] = var
            else:
                var = tk.StringVar(value=current_value)
                widget = widget_class(fields_frame, textvariable=var, **widget_args)
                entries[field_name] = var

            widget.grid(row=i, column=1, sticky="w", pady=5)

        def save_changes():
            """Сохранение изменений"""
            updated_data = {}
            for field_name, var in entries.items():
                updated_data[field_name] = var.get().strip()

            # Проверка обязательных полей
            if not updated_data.get('name') or not updated_data.get('number'):
                messagebox.showwarning("Внимание", "Заполните обязательные поля: Имя и Номер")
                return

            # Обновляем данные вратаря
            goalies[item_index] = updated_data

            # Обновляем таблицу
            self.load_roster_data(team)

            dialog.destroy()
            self.set_status(f"✅ Вратарь {updated_data['name']} обновлен", "success")

        # Кнопки
        button_frame = tk.Frame(dialog, bg=self.bg_color)
        button_frame.pack(fill="x", padx=20, pady=(20, 10))

        ttk.Button(button_frame,
                   text="💾 Сохранить",
                   style="Success.TButton",
                   command=save_changes).pack(side="left", padx=5)

        ttk.Button(button_frame,
                   text="❌ Отмена",
                   style="Modern.TButton",
                   command=dialog.destroy).pack(side="right", padx=5)

    def delete_goalie_from_roster(self):
        """Удаление вратаря из роста"""
        selection = self.roster_goalies_tree.selection()
        if not selection:
            self.set_status("⚠️ Выберите вратаря для удаления", "warning")
            return

        # Получаем данные выбранного вратаря
        selected_item = selection[0]
        item_index = self.roster_goalies_tree.index(selected_item)
        values = self.roster_goalies_tree.item(selected_item)['values']
        goalie_name = values[1] if len(values) > 1 else "Неизвестный вратарь"

        # Подтверждение удаления
        if not messagebox.askyesno("Подтверждение удаления",
                                   f"Вы уверены, что хотите удалить вратаря {goalie_name}?"):
            return

        # Удаляем вратаря
        team = self.current_roster_team
        goalies = self.team_goalies.get(team, [])

        if 0 <= item_index < len(goalies):
            del goalies[item_index]

            # Обновляем таблицу
            self.load_roster_data(team)

            self.set_status(f"✅ Вратарь {goalie_name} удален из роста", "success")
        else:
            self.set_status("⚠️ Неверный индекс вратаря", "error")

    def load_from_json(self):
        """Загрузка данных из JSON файла"""
        filename = filedialog.askopenfilename(
            title="Загрузить данные из JSON",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Проверяем структуру файла
                if "matches" in data:
                    self.matches = data["matches"]
                    self.set_status(f"✅ Загружено {len(self.matches)} матчей из {filename}", "success")

                    # Обновляем списки
                    self.refresh_matches_list()

                    # Обновляем статистику игроков
                    self.refresh_top_players_stats()
                    self.refresh_field_players_stats()

                    # Обновляем турнирную таблицу
                    self.refresh_team_stats()

                else:
                    self.set_status("⚠️ Неверный формат файла", "warning")

            except Exception as e:
                self.set_status(f"❌ Ошибка загрузки: {str(e)}", "error")

    def save_to_json(self):
        """Сохранение данных в JSON файл"""
        filename = filedialog.asksaveasfilename(
            title="Сохранить данные в JSON",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )

        if filename:
            try:
                data = {
                    'matches': self.matches,
                    'player_transfers': self.player_transfers,
                    'team_rosters': self.team_rosters,
                    'team_goalies': self.team_goalies,
                    'export_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'version': '2.0'
                }

                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)

                self.set_status(f"✅ Данные сохранены в {filename}", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка сохранения: {str(e)}", "error")

    def load_from_json(self):
        """Загрузка данных из JSON файла"""
        filename = filedialog.askopenfilename(
            title="Загрузить данные из JSON",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Загружаем матчи
                if 'matches' in data:
                    self.matches = data['matches']
                    self.refresh_matches_list()

                # Загружаем переходы игроков (если есть)
                if 'player_transfers' in data:
                    self.player_transfers = data['player_transfers']
                    self.refresh_transfers_tree()

                # Загружаем ростеры (если есть)
                if 'team_rosters' in data:
                    self.team_rosters = data['team_rosters']

                if 'team_goalies' in data:
                    self.team_goalies = data['team_goalies']

                # Обновляем статистику
                self.refresh_top_players_stats()
                self.refresh_field_players_stats()

                self.set_status(f"✅ Данные загружены из {filename}", "success")

            except Exception as e:
                self.set_status(f"❌ Ошибка загрузки: {str(e)}", "error")

    def load_sample_data(self):
        """Загрузка тестовых данных"""
        # Создаем несколько тестовых матчей
        sample_matches = [
            {
                "date": "2024-01-15",
                "team1": "Boston Bruins",
                "team2": "Toronto Maple Leafs",
                "coach1": "Jim Montgomery",
                "coach2": "Sheldon Keefe",
                "city": "Boston",
                "arena": "TD Garden",
                "score1": 4,
                "score2": 3,
                "overtime": True,
                "shootout": False,
                "referees": ["Steve Kozari", "Chris Lee"],
                "linesmen": ["Derek Nansen", "Ryan Galloway"],
                "not_in_squad1": ["Jakub Zboril", "Parker Wotherspoon"],
                "not_in_squad2": ["Max Domi", "TJ Brodie"],
                "notes": "Отличный матч с драматичным финалом в овертайме.",
                "created_at": "2024-01-15 21:30:00",
                "shots1": 32,
                "shots2": 28,
                "faceoff1": 52,
                "faceoff2": 48,
                "powerplay1": 25,
                "powerplay2": 33,
                "hits1": 24,
                "hits2": 31,
                "blocks1": 18,
                "blocks2": 22,
                "penalty_min1": 8,
                "penalty_min2": 10,
                "giveaways1": 7,
                "giveaways2": 9,
                "takeaways1": 11,
                "takeaways2": 8,
                "goals1": [
                    {"period": "1", "time": "12:34", "scorer": "David Pastrnak", "assist1": "Brad Marchand",
                     "assist2": "Charlie McAvoy", "goal_type": "Power-play goal"},
                    {"period": "2", "time": "05:21", "scorer": "Jake DeBrusk", "assist1": "Pavel Zacha",
                     "assist2": "", "goal_type": "Even-strength goal"},
                    {"period": "3", "time": "18:42", "scorer": "Charlie Coyle", "assist1": "James van Riemsdyk",
                     "assist2": "", "goal_type": "Even-strength goal"},
                    {"period": "ОТ", "time": "03:15", "scorer": "Brad Marchand", "assist1": "David Pastrnak",
                     "assist2": "Hampus Lindholm", "goal_type": "Even-strength goal"}
                ],
                "goals2": [
                    {"period": "1", "time": "19:11", "scorer": "Auston Matthews", "assist1": "Mitch Marner",
                     "assist2": "Morgan Rielly", "goal_type": "Power-play goal"},
                    {"period": "2", "time": "11:05", "scorer": "William Nylander", "assist1": "John Tavares",
                     "assist2": "", "goal_type": "Even-strength goal"},
                    {"period": "3", "time": "14:22", "scorer": "Morgan Rielly", "assist1": "Auston Matthews",
                     "assist2": "Mitch Marner", "goal_type": "Even-strength goal"}
                ],
                "penalties1": [
                    {"period": "1", "time": "11:20", "player": "Charlie McAvoy", "duration": "2",
                     "reason": "Holding"},
                    {"period": "2", "time": "16:45", "player": "Hampus Lindholm", "duration": "2",
                     "reason": "Tripping"},
                    {"period": "3", "time": "07:30", "player": "Trent Frederic", "duration": "5",
                     "reason": "Fighting"}
                ],
                "penalties2": [
                    {"period": "1", "time": "12:00", "player": "Morgan Rielly", "duration": "2",
                     "reason": "Interference"},
                    {"period": "2", "time": "04:10", "player": "Tyler Bertuzzi", "duration": "2",
                     "reason": "High-sticking"},
                    {"period": "3", "time": "07:30", "player": "Max Domi", "duration": "5", "reason": "Fighting"}
                ],
                "player_stats1": [
                    {"number": "88", "name": "David Pastrnak", "pos": "RW", "goals": "1", "assists": "1",
                     "points": "2", "shots": "5", "toi": "21:15", "shift": "24", "plus_minus": "+1", "pim": "0",
                     "blocks": "1", "hits": "2", "giveaways": "1", "takeaways": "2", "faceoff_percent": "0"},
                    {"number": "63", "name": "Brad Marchand", "pos": "LW", "goals": "1", "assists": "1",
                     "points": "2", "shots": "3", "toi": "20:45", "shift": "22", "plus_minus": "+1", "pim": "0",
                     "blocks": "0", "hits": "3", "giveaways": "2", "takeaways": "1", "faceoff_percent": "0"},
                    {"number": "73", "name": "Charlie McAvoy", "pos": "D", "goals": "0", "assists": "1",
                     "points": "1", "shots": "2", "toi": "25:30", "shift": "28", "plus_minus": "+2", "pim": "2",
                     "blocks": "3", "hits": "4", "giveaways": "0", "takeaways": "1", "faceoff_percent": "0"}
                ],
                "player_stats2": [
                    {"number": "34", "name": "Auston Matthews", "pos": "C", "goals": "1", "assists": "1",
                     "points": "2", "shots": "6", "toi": "22:10", "shift": "25", "plus_minus": "0", "pim": "0",
                     "blocks": "0", "hits": "1", "giveaways": "2", "takeaways": "3", "faceoff_percent": "58"},
                    {"number": "16", "name": "Mitch Marner", "pos": "RW", "goals": "0", "assists": "2",
                     "points": "2", "shots": "2", "toi": "21:45", "shift": "23", "plus_minus": "0", "pim": "0",
                     "blocks": "1", "hits": "0", "giveaways": "1", "takeaways": "2", "faceoff_percent": "0"},
                    {"number": "44", "name": "Morgan Rielly", "pos": "D", "goals": "1", "assists": "1",
                     "points": "2", "shots": "3", "toi": "24:20", "shift": "27", "plus_minus": "-1", "pim": "2",
                     "blocks": "2", "hits": "3", "giveaways": "1", "takeaways": "0", "faceoff_percent": "0"}
                ],
                "goalie_stats1": [
                    {"number": "35", "name": "Linus Ullmark", "games": "1", "wins": "1", "losses": "0",
                     "overtime_losses": "0", "shots_against": "28", "saves": "25", "goals_against": "3",
                     "powerplay_goals": "1", "shorthanded_goals": "0", "time_on_ice": "63:15", "shutouts": "0",
                     "goals": "0", "assists": "0", "points": "0"}
                ],
                "goalie_stats2": [
                    {"number": "35", "name": "Ilya Samsonov", "games": "1", "wins": "0", "losses": "0",
                     "overtime_losses": "1", "shots_against": "32", "saves": "28", "goals_against": "4",
                     "powerplay_goals": "1", "shorthanded_goals": "0", "time_on_ice": "63:15", "shutouts": "0",
                     "goals": "0", "assists": "0", "points": "0"}
                ],
                "three_stars": [
                    {"star": "⭐ Первая звезда", "name": "David Pastrnak",
                     "achievement": "Победный гол в овертайме, 1 гол + 1 передача"},
                    {"star": "⭐⭐ Вторая звезда", "name": "Auston Matthews",
                     "achievement": "1 гол + 1 передача, 6 бросков по воротам"},
                    {"star": "⭐⭐⭐ Третья звезда", "name": "Brad Marchand",
                     "achievement": "1 гол + 1 передача, результативная игра в атаке"}
                ]
            },
            {
                "date": "2024-01-16",
                "team1": "New York Rangers",
                "team2": "New Jersey Devils",
                "coach1": "Peter Laviolette",
                "coach2": "Lindy Ruff",
                "city": "New York",
                "arena": "Madison Square Garden",
                "score1": 5,
                "score2": 2,
                "overtime": False,
                "shootout": False,
                "referees": ["Gord Dwyer", "Kyle Rehman"],
                "linesmen": ["Andrew Smith", "David Brisebois"],
                "not_in_squad1": ["Adam Edstrom", "Matthew Robertson"],
                "not_in_squad2": ["Brendan Smith", "Chris Tierney"],
                "notes": "Уверенная победа Рейнджерс в дерби.",
                "created_at": "2024-01-16 20:15:00",
                "shots1": 35,
                "shots2": 29,
                "faceoff1": 48,
                "faceoff2": 52,
                "powerplay1": 20,
                "powerplay2": 0,
                "hits1": 28,
                "hits2": 32,
                "blocks1": 21,
                "blocks2": 19,
                "penalty_min1": 6,
                "penalty_min2": 12,
                "giveaways1": 6,
                "giveaways2": 11,
                "takeaways1": 10,
                "takeaways2": 7,
                "goals1": [
                    {"period": "1", "time": "08:12", "scorer": "Artemi Panarin", "assist1": "Vincent Trocheck",
                     "assist2": "Alexis Lafreniere", "goal_type": "Even-strength goal"},
                    {"period": "2", "time": "03:45", "scorer": "Chris Kreider", "assist1": "Mika Zibanejad",
                     "assist2": "Adam Fox", "goal_type": "Power-play goal"},
                    {"period": "2", "time": "15:20", "scorer": "Vincent Trocheck", "assist1": "Artemi Panarin",
                     "assist2": "", "goal_type": "Even-strength goal"},
                    {"period": "3", "time": "07:55", "scorer": "Mika Zibanejad", "assist1": "Chris Kreider",
                     "assist2": "Adam Fox", "goal_type": "Power-play goal"},
                    {"period": "3", "time": "18:30", "scorer": "Alexis Lafreniere", "assist1": "Kaapo Kakko",
                     "assist2": "", "goal_type": "Even-strength goal"}
                ],
                "goals2": [
                    {"period": "1", "time": "16:08", "scorer": "Jesper Bratt", "assist1": "Jack Hughes",
                     "assist2": "Timo Meier", "goal_type": "Even-strength goal"},
                    {"period": "3", "time": "12:45", "scorer": "Jack Hughes", "assist1": "Jesper Bratt",
                     "assist2": "", "goal_type": "Even-strength goal"}
                ],
                "three_stars": [
                    {"star": "⭐ Первая звезда", "name": "Artemi Panarin",
                     "achievement": "1 гол + 1 передача, 5 бросков, решающая игра"},
                    {"star": "⭐⭐ Вторая звезда", "name": "Vincent Trocheck",
                     "achievement": "1 гол + 1 передача, 60% выигранных вбрасываний"},
                    {"star": "⭐⭐⭐ Третья звезда", "name": "Jack Hughes",
                     "achievement": "1 гол + 1 передача за Девилз"}
                ]
            }
        ]

        # Добавляем тестовые матчи
        self.matches.extend(sample_matches)

        # Обновляем списки
        self.refresh_matches_list()
        self.refresh_top_players_stats()
        self.refresh_field_players_stats()
        self.refresh_team_stats()

        self.set_status(f"✅ Загружено {len(sample_matches)} тестовых матчей", "success")

    def clear_all_matches(self):
        """Очистка всех матчей"""
        if not self.matches:
            self.set_status("⚠️ Нет матчей для очистки", "warning")
            return

        if messagebox.askyesno("Очистка всех матчей",
                               f"Вы уверены, что хотите удалить все {len(self.matches)} матчей?\nЭто действие нельзя отменить."):
            self.matches.clear()
            self.refresh_matches_list()
            self.set_status("✅ Все матчи удалены", "success")

    def clear_form(self):
        """Очистка формы"""
        # Основная информация
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        self.team1_combo.set(self.teams[0] if self.teams else "")
        self.team2_combo.set(self.teams[1] if len(self.teams) > 1 else "")

        self.coach1_entry.delete(0, tk.END)
        self.coach2_entry.delete(0, tk.END)

        self.city_combo.set(self.cities[0] if self.cities else "")
        self.arena_combo.set(self.arenas[0] if self.arenas else "")

        self.score1_var.set("0")
        self.score2_var.set("0")

        self.overtime_var.set(False)
        self.shootout_var.set(False)

        self.referees_entry.delete(0, tk.END)
        self.linesmen_entry.delete(0, tk.END)

        self.not_in_squad1_entry.delete(0, tk.END)
        self.not_in_squad2_entry.delete(0, tk.END)

        self.notes_text.delete('1.0', tk.END)

        # Статистика команд
        stats_fields = ['shots', 'faceoff', 'powerplay', 'hits', 'blocks',
                        'penalty_min', 'giveaways', 'takeaways']

        for stat in stats_fields:
            var1 = getattr(self, f'{stat}1', None)
            var2 = getattr(self, f'{stat}2', None)
            if var1 and var2:
                var1.set("0")
                var2.set("0")

        # Очищаем статистику игроков
        for team_suffix in ['1', '2']:
            entries_key = f'player_stats_entries_{team_suffix}'
            if hasattr(self, entries_key):
                for row_entries in getattr(self, entries_key):
                    for key, var in row_entries.items():
                        if key not in ['name_btn']:
                            var.set("")

        # Очищаем статистику вратарей
        for team_suffix in ['1', '2']:
            entries_key = f'goalie_stats_entries_{team_suffix}'
            if hasattr(self, entries_key):
                for row_entries in getattr(self, entries_key):
                    for key, var in row_entries.items():
                        if key not in ['name_btn']:
                            var.set("")

        # Очищаем голы
        self.clear_goals()

        # Очищаем удаления
        self.clear_penalties()

        # Очищаем 3 звезды
        self.clear_stars_table()

        # Сбрасываем индекс редактирования
        self.current_edit_match_index = None

        # Переключаем на первую вкладку (Основная информация)
        if hasattr(self, 'inner_notebook'):
            self.inner_notebook.select(0)

        self.set_status("✅ Форма очищена", "success")

    def clear_goals(self):
        """Очистка всех полей для голов"""
        periods = ['period1', 'period2', 'period3', 'overtime']
        for team_suffix in ['1', '2']:
            for period in periods:
                entries_key = f'goals_entries_{team_suffix}_{period}'
                if hasattr(self, entries_key):
                    entries_list = getattr(self, entries_key)
                    for row_entries in entries_list:
                        for key, var in row_entries.items():
                            if key in ['time', 'scorer', 'assist1', 'assist2']:
                                var.set("")
                            elif key == 'goal_type':
                                var.set("Even-strength goal")

    def clear_penalties(self):
        """Очистка всех полей для удалений"""
        periods = ['period1', 'period2', 'period3', 'overtime']
        for team_suffix in ['1', '2']:
            for period in periods:
                entries_key = f'penalties_entries_{team_suffix}_{period}'
                if hasattr(self, entries_key):
                    entries_list = getattr(self, entries_key)
                    for row_entries in entries_list:
                        for key, var in row_entries.items():
                            if key in ['time', 'player']:
                                var.set("")
                            elif key == 'duration':
                                var.set("2")
                            elif key == 'reason':
                                var.set("Tripping")

    def fill_form_with_match_data(self, match):
        """Заполнение формы данными матча при редактировании"""
        try:
            # Основная информация
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, match.get('date', ''))

            self.team1_combo.set(match.get('team1', ''))
            self.team2_combo.set(match.get('team2', ''))

            self.coach1_entry.delete(0, tk.END)
            self.coach1_entry.insert(0, match.get('coach1', ''))

            self.coach2_entry.delete(0, tk.END)
            self.coach2_entry.insert(0, match.get('coach2', ''))

            self.city_combo.set(match.get('city', ''))
            self.arena_combo.set(match.get('arena', ''))

            self.score1_var.set(str(match.get('score1', 0)))
            self.score2_var.set(str(match.get('score2', 0)))

            self.overtime_var.set(match.get('overtime', False))
            self.shootout_var.set(match.get('shootout', False))

            self.referees_entry.delete(0, tk.END)
            self.referees_entry.insert(0, match.get('referees', ''))

            self.linesmen_entry.delete(0, tk.END)
            self.linesmen_entry.insert(0, match.get('linesmen', ''))

            self.not_in_squad1_entry.delete(0, tk.END)
            self.not_in_squad1_entry.insert(0, match.get('not_in_squad1', ''))

            self.not_in_squad2_entry.delete(0, tk.END)
            self.not_in_squad2_entry.insert(0, match.get('not_in_squad2', ''))

            self.notes_text.delete('1.0', tk.END)
            self.notes_text.insert('1.0', match.get('notes', ''))

            # Статистика команд
            stats_fields = ['shots', 'faceoff', 'powerplay', 'hits', 'blocks',
                            'penalty_min', 'giveaways', 'takeaways']

            for stat in stats_fields:
                var1 = getattr(self, f'{stat}1', None)
                var2 = getattr(self, f'{stat}2', None)
                if var1 and var2:
                    var1.set(str(match.get(f'{stat}1', 0)))
                    var2.set(str(match.get(f'{stat}2', 0)))

            # Заполняем статистику игроков гостей
            if 'player_stats1' in match:
                player_entries = getattr(self, 'player_stats_entries_1', [])
                for i, player_data in enumerate(match['player_stats1'][:len(player_entries)]):
                    if i < len(player_entries):
                        entries = player_entries[i]
                        for key in entries.keys():
                            if key in player_data and key not in ['name_btn']:
                                entries[key].set(str(player_data[key]))

            # Заполняем статистику вратарей гостей
            if 'goalie_stats1' in match:
                goalie_entries = getattr(self, 'goalie_stats_entries_1', [])
                for i, goalie_data in enumerate(match['goalie_stats1'][:len(goalie_entries)]):
                    if i < len(goalie_entries):
                        entries = goalie_entries[i]
                        for key in entries.keys():
                            if key in goalie_data and key not in ['name_btn']:
                                entries[key].set(str(goalie_data[key]))

            # Заполняем статистику игроков хозяев
            if 'player_stats2' in match:
                player_entries = getattr(self, 'player_stats_entries_2', [])
                for i, player_data in enumerate(match['player_stats2'][:len(player_entries)]):
                    if i < len(player_entries):
                        entries = player_entries[i]
                        for key in entries.keys():
                            if key in player_data and key not in ['name_btn']:
                                entries[key].set(str(player_data[key]))

            # Заполняем статистику вратарей хозяев
            if 'goalie_stats2' in match:
                goalie_entries = getattr(self, 'goalie_stats_entries_2', [])
                for i, goalie_data in enumerate(match['goalie_stats2'][:len(goalie_entries)]):
                    if i < len(goalie_entries):
                        entries = goalie_entries[i]
                        for key in entries.keys():
                            if key in goalie_data and key not in ['name_btn']:
                                entries[key].set(str(goalie_data[key]))

            # ВАЖНО: Заполняем голы (исправленный метод)
            self.fill_goals_data(match)

            # ВАЖНО: Заполняем удаления (исправленный метод)
            self.fill_penalties_data(match)

            # Заполняем 3 звезды
            if 'three_stars' in match:
                for i, star_data in enumerate(match['three_stars'][:3]):
                    if i < len(self.stars_entries):
                        self.stars_entries[i]['name'].set(star_data.get('name', ''))
                        self.stars_entries[i]['achievement'].set(star_data.get('achievement', ''))

            # Убедимся, что переключились на правильные вкладки для визуализации
            if hasattr(self, 'inner_notebook'):
                # Переключаем на вкладку "Голы" чтобы увидеть заполненные данные
                self.inner_notebook.select(4)  # 4-я вкладка - "Голы"

            self.set_status(f"✅ Форма заполнена данными матча: {match.get('team1', '')} vs {match.get('team2', '')}",
                            "success")

        except Exception as e:
            print(f"Ошибка при заполнении формы: {e}")
            self.set_status(f"⚠️ Ошибка при заполнении формы: {str(e)}", "error")

    def fill_goals_data(self, match):
        """Заполнение данных о голах при редактировании"""
        try:
            # Заполняем голы гостей (team1)
            if 'goals1' in match:
                # Группируем голы по периодам
                goals_by_period = {}
                for goal in match['goals1']:
                    period = goal.get('period', '1')
                    if period not in goals_by_period:
                        goals_by_period[period] = []
                    goals_by_period[period].append(goal)

                # Сопоставляем периоды с ключами в форме
                period_mapping = {
                    '1': 'period1',
                    '2': 'period2',
                    '3': 'period3',
                    'Овертайм': 'overtime',
                    'overtime': 'overtime'
                }

                # Заполняем каждую вкладку периодов
                for period_key, period_goals in goals_by_period.items():
                    form_period_key = period_mapping.get(period_key, 'period1')
                    entries_key = f'goals_entries_1_{form_period_key}'

                    if hasattr(self, entries_key):
                        entries_list = getattr(self, entries_key)
                        # Заполняем только существующие строки
                        for i in range(min(len(period_goals), len(entries_list))):
                            goal_data = period_goals[i]
                            entries = entries_list[i]

                            # Устанавливаем значения
                            entries.get('time', tk.StringVar()).set(goal_data.get('time', ''))
                            entries.get('scorer', tk.StringVar()).set(goal_data.get('scorer', ''))
                            entries.get('assist1', tk.StringVar()).set(goal_data.get('assist1', ''))
                            entries.get('assist2', tk.StringVar()).set(goal_data.get('assist2', ''))

                            goal_type = goal_data.get('goal_type', 'Even-strength goal')
                            entries.get('goal_type', tk.StringVar()).set(goal_type)

            # Заполняем голы хозяев (team2)
            if 'goals2' in match:
                # Группируем голы по периодам
                goals_by_period = {}
                for goal in match['goals2']:
                    period = goal.get('period', '1')
                    if period not in goals_by_period:
                        goals_by_period[period] = []
                    goals_by_period[period].append(goal)

                # Сопоставляем периоды с ключами в форме
                period_mapping = {
                    '1': 'period1',
                    '2': 'period2',
                    '3': 'period3',
                    'Овертайм': 'overtime',
                    'overtime': 'overtime'
                }

                # Заполняем каждую вкладку периодов
                for period_key, period_goals in goals_by_period.items():
                    form_period_key = period_mapping.get(period_key, 'period1')
                    entries_key = f'goals_entries_2_{form_period_key}'

                    if hasattr(self, entries_key):
                        entries_list = getattr(self, entries_key)
                        # Заполняем только существующие строки
                        for i in range(min(len(period_goals), len(entries_list))):
                            goal_data = period_goals[i]
                            entries = entries_list[i]

                            # Устанавливаем значения
                            entries.get('time', tk.StringVar()).set(goal_data.get('time', ''))
                            entries.get('scorer', tk.StringVar()).set(goal_data.get('scorer', ''))
                            entries.get('assist1', tk.StringVar()).set(goal_data.get('assist1', ''))
                            entries.get('assist2', tk.StringVar()).set(goal_data.get('assist2', ''))

                            goal_type = goal_data.get('goal_type', 'Even-strength goal')
                            entries.get('goal_type', tk.StringVar()).set(goal_type)

        except Exception as e:
            print(f"Ошибка при заполнении голов: {e}")

    def collect_form_data(self):
        """Сбор данных из формы для сохранения"""
        # Основная информация
        match_data = {
            'date': self.date_entry.get(),
            'team1': self.team1_combo.get(),
            'team2': self.team2_combo.get(),
            'coach1': self.coach1_entry.get(),
            'coach2': self.coach2_entry.get(),
            'city': self.city_combo.get(),
            'arena': self.arena_combo.get(),
            'score1': int(self.score1_var.get() or 0),
            'score2': int(self.score2_var.get() or 0),
            'overtime': self.overtime_var.get(),
            'shootout': self.shootout_var.get(),
            'referees': self.referees_entry.get(),
            'linesmen': self.linesmen_entry.get(),
            'not_in_squad1': self.not_in_squad1_entry.get(),
            'not_in_squad2': self.not_in_squad2_entry.get(),
            'notes': self.notes_text.get('1.0', tk.END).strip(),
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Статистика команд
        stats_fields = ['shots', 'faceoff', 'powerplay', 'hits', 'blocks',
                        'penalty_min', 'giveaways', 'takeaways']

        for stat in stats_fields:
            var1 = getattr(self, f'{stat}1', None)
            var2 = getattr(self, f'{stat}2', None)
            if var1 and var2:
                match_data[f'{stat}1'] = int(var1.get() or 0)
                match_data[f'{stat}2'] = int(var2.get() or 0)

        # Собираем статистику игроков гостей
        player_stats1 = []
        if hasattr(self, 'player_stats_entries_1'):
            for row_entries in self.player_stats_entries_1:
                player_data = {}
                for key, var in row_entries.items():
                    if key not in ['name_btn']:  # Пропускаем кнопки
                        player_data[key] = var.get()
                # Добавляем только если есть имя
                if player_data.get('name') and player_data['name'].strip():
                    player_stats1.append(player_data)

        if player_stats1:
            match_data['player_stats1'] = player_stats1

        # Собираем статистику вратарей гостей
        goalie_stats1 = []
        if hasattr(self, 'goalie_stats_entries_1'):
            for row_entries in self.goalie_stats_entries_1:
                goalie_data = {}
                for key, var in row_entries.items():
                    if key not in ['name_btn']:  # Пропускаем кнопки
                        goalie_data[key] = var.get()
                # Добавляем только если есть имя
                if goalie_data.get('name') and goalie_data['name'].strip():
                    goalie_stats1.append(goalie_data)

        if goalie_stats1:
            match_data['goalie_stats1'] = goalie_stats1

        # Собираем статистику игроков хозяев
        player_stats2 = []
        if hasattr(self, 'player_stats_entries_2'):
            for row_entries in self.player_stats_entries_2:
                player_data = {}
                for key, var in row_entries.items():
                    if key not in ['name_btn']:  # Пропускаем кнопки
                        player_data[key] = var.get()
                # Добавляем только если есть имя
                if player_data.get('name') and player_data['name'].strip():
                    player_stats2.append(player_data)

        if player_stats2:
            match_data['player_stats2'] = player_stats2

        # Собираем статистику вратарей хозяев
        goalie_stats2 = []
        if hasattr(self, 'goalie_stats_entries_2'):
            for row_entries in self.goalie_stats_entries_2:
                goalie_data = {}
                for key, var in row_entries.items():
                    if key not in ['name_btn']:  # Пропускаем кнопки
                        goalie_data[key] = var.get()
                # Добавляем только если есть имя
                if goalie_data.get('name') and goalie_data['name'].strip():
                    goalie_stats2.append(goalie_data)

        if goalie_stats2:
            match_data['goalie_stats2'] = goalie_stats2

        # Собираем голы
        goals1 = self.collect_goals_for_team('1')
        if goals1:
            match_data['goals1'] = goals1

        goals2 = self.collect_goals_for_team('2')
        if goals2:
            match_data['goals2'] = goals2

        # Собираем удаления
        penalties1 = self.collect_penalties_for_team('1')
        if penalties1:
            match_data['penalties1'] = penalties1

        penalties2 = self.collect_penalties_for_team('2')
        if penalties2:
            match_data['penalties2'] = penalties2

        # Собираем 3 звезды
        three_stars = self.collect_three_stars()
        if three_stars:
            match_data['three_stars'] = three_stars

        return match_data

    def collect_goals_for_team(self, team_suffix):
        """Сбор голов для команды"""
        goals = []
        periods = ['period1', 'period2', 'period3', 'overtime']

        for period in periods:
            entries_key = f'goals_entries_{team_suffix}_{period}'
            if hasattr(self, entries_key):
                entries_list = getattr(self, entries_key)
                for row_entries in entries_list:
                    goal_data = {
                        'period': period.replace('period', '').replace('overtime', 'Овертайм'),
                        'time': row_entries.get('time', tk.StringVar()).get(),
                        'scorer': row_entries.get('scorer', tk.StringVar()).get(),
                        'assist1': row_entries.get('assist1', tk.StringVar()).get(),
                        'assist2': row_entries.get('assist2', tk.StringVar()).get(),
                        'goal_type': row_entries.get('goal_type', tk.StringVar()).get()
                    }
                    # Добавляем только если есть время и бомбардир
                    if goal_data['time'] and goal_data['scorer'] and goal_data['time'].strip():
                        goals.append(goal_data)

        return goals

    def collect_penalties_for_team(self, team_suffix):
        """Сбор удалений для команды"""
        penalties = []
        periods = ['period1', 'period2', 'period3', 'overtime']

        for period in periods:
            entries_key = f'penalties_entries_{team_suffix}_{period}'
            if hasattr(self, entries_key):
                entries_list = getattr(self, entries_key)
                for row_entries in entries_list:
                    penalty_data = {
                        'period': period.replace('period', '').replace('overtime', 'Овертайм'),
                        'time': row_entries.get('time', tk.StringVar()).get(),
                        'player': row_entries.get('player', tk.StringVar()).get(),
                        'duration': int(row_entries.get('duration', tk.StringVar()).get() or 2),
                        'reason': row_entries.get('reason', tk.StringVar()).get()
                    }
                    # Добавляем только если есть время и игрок
                    if penalty_data['time'] and penalty_data['player'] and penalty_data['time'].strip():
                        penalties.append(penalty_data)

        return penalties

    def collect_three_stars(self):
        """Сбор данных о 3 звездах"""
        stars = []
        for i, row_entries in enumerate(self.stars_entries):
            star_data = {
                'star': row_entries.get('star', tk.StringVar()).get(),
                'name': row_entries.get('name', tk.StringVar()).get(),
                'achievement': row_entries.get('achievement', tk.StringVar()).get()
            }
            # Добавляем только если есть имя
            if star_data['name'] and star_data['name'].strip():
                stars.append(star_data)

        return stars

    def fill_penalties_data(self, match):
        """Заполнение данных об удалениях при редактировании"""
        try:
            # Заполняем удаления гостей (team1)
            if 'penalties1' in match:
                # Группируем удаления по периодам
                penalties_by_period = {}
                for penalty in match['penalties1']:
                    period = penalty.get('period', '1')
                    if period not in penalties_by_period:
                        penalties_by_period[period] = []
                    penalties_by_period[period].append(penalty)

                # Сопоставляем периоды с ключами в форме
                period_mapping = {
                    '1': 'period1',
                    '2': 'period2',
                    '3': 'period3',
                    'Овертайм': 'overtime',
                    'overtime': 'overtime'
                }

                # Заполняем каждую вкладку периодов
                for period_key, period_penalties in penalties_by_period.items():
                    form_period_key = period_mapping.get(period_key, 'period1')
                    entries_key = f'penalties_entries_1_{form_period_key}'

                    if hasattr(self, entries_key):
                        entries_list = getattr(self, entries_key)
                        # Заполняем только существующие строки
                        for i in range(min(len(period_penalties), len(entries_list))):
                            penalty_data = period_penalties[i]
                            entries = entries_list[i]

                            # Устанавливаем значения
                            entries.get('time', tk.StringVar()).set(penalty_data.get('time', ''))
                            entries.get('player', tk.StringVar()).set(penalty_data.get('player', ''))
                            entries.get('duration', tk.StringVar()).set(str(penalty_data.get('duration', '2')))
                            entries.get('reason', tk.StringVar()).set(penalty_data.get('reason', 'Tripping'))

            # Заполняем удаления хозяев (team2)
            if 'penalties2' in match:
                # Группируем удаления по периодам
                penalties_by_period = {}
                for penalty in match['penalties2']:
                    period = penalty.get('period', '1')
                    if period not in penalties_by_period:
                        penalties_by_period[period] = []
                    penalties_by_period[period].append(penalty)

                # Сопоставляем периоды с ключами в форме
                period_mapping = {
                    '1': 'period1',
                    '2': 'period2',
                    '3': 'period3',
                    'Овертайм': 'overtime',
                    'overtime': 'overtime'
                }

                # Заполняем каждую вкладку периодов
                for period_key, period_penalties in penalties_by_period.items():
                    form_period_key = period_mapping.get(period_key, 'period1')
                    entries_key = f'penalties_entries_2_{form_period_key}'

                    if hasattr(self, entries_key):
                        entries_list = getattr(self, entries_key)
                        # Заполняем только существующие строки
                        for i in range(min(len(period_penalties), len(entries_list))):
                            penalty_data = period_penalties[i]
                            entries = entries_list[i]

                            # Устанавливаем значения
                            entries.get('time', tk.StringVar()).set(penalty_data.get('time', ''))
                            entries.get('player', tk.StringVar()).set(penalty_data.get('player', ''))
                            entries.get('duration', tk.StringVar()).set(str(penalty_data.get('duration', '2')))
                            entries.get('reason', tk.StringVar()).set(penalty_data.get('reason', 'Tripping'))

        except Exception as e:
            print(f"Ошибка при заполнении удалений: {e}")

    def add_match(self):
        """Добавление нового матча"""
        try:
            match_data = self.collect_form_data()

            # Проверяем обязательные поля
            if not match_data['team1'] or not match_data['team2']:
                self.set_status("⚠️ Выберите обе команды", "warning")
                return

            if match_data['team1'] == match_data['team2']:
                self.set_status("⚠️ Команды не могут совпадать", "warning")
                return

            # Добавляем матч в список
            self.matches.append(match_data)

            # Обновляем счетчик в заголовке
            self.update_matches_count()

            # Обновляем список матчей
            self.refresh_matches_list()

            # Очищаем форму
            self.clear_form()

            # Показываем сообщение об успехе
            messagebox.showinfo("Успех",
                                f"Матч добавлен успешно!\n"
                                f"{match_data['team1']} {match_data['score1']} - {match_data['score2']} {match_data['team2']}")

            self.set_status(f"✅ Матч добавлен: {len(self.matches)} матчей в базе", "success")

        except Exception as e:
            self.set_status(f"❌ Ошибка при добавлении матча: {str(e)}", "error")
            print(f"Ошибка в add_match: {str(e)}")

    def update_match(self):
        """Обновление существующего матча"""
        if self.current_edit_match_index is None:
            self.set_status("⚠️ Сначала выберите матч для редактирования", "warning")
            return

        try:
            # Собираем обновленные данные
            updated_match_data = self.collect_form_data()

            # Сохраняем оригинальное время создания
            if self.current_edit_match_index < len(self.matches):
                original_created_at = self.matches[self.current_edit_match_index].get('created_at', '')
                if original_created_at:
                    updated_match_data['created_at'] = original_created_at
                else:
                    updated_match_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Добавляем время обновления
            updated_match_data['updated_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Обновляем матч в списке
            self.matches[self.current_edit_match_index] = updated_match_data

            # Обновляем список матчей
            self.refresh_matches_list()

            # Очищаем форму
            self.clear_form()

            # Сбрасываем индекс редактирования
            self.current_edit_match_index = None

            # Показываем сообщение об успехе
            messagebox.showinfo("Успех",
                                f"Матч обновлен успешно!\n"
                                f"{updated_match_data['team1']} {updated_match_data['score1']} - {updated_match_data['score2']} {updated_match_data['team2']}")

            self.set_status(f"✅ Матч обновлен", "success")

        except Exception as e:
            self.set_status(f"❌ Ошибка при обновлении матча: {str(e)}", "error")
            print(f"Ошибка в update_match: {str(e)}")

    def manage_team_roster(self):
        """Переключение на вкладку управления ростером"""
        # Переключаемся на вкладку управления ростером (5-я вкладка, индекс 4)
        roster_tab_index = 4
        if roster_tab_index < len(self.notebook.tabs()):
            self.notebook.select(roster_tab_index)
            self.set_status("📋 Управление ростером команды", "info")

# Главная функция
def main():
    root = tk.Tk()
    app = NHLStatsApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

