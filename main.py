import atexit
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from audio_player import AudioPlayer
from file_manager import (
    SUPPORTED_EXTENSIONS,
    extract_cover_image,
    load_session,
    save_session,
    scan_folder_for_audio,
    transfer_files,
)

TRANSLATIONS = {
    "ru": {
        "window_title": "Быстрый отбор музыки в плейлист (PRO)",
        "btn_add_files": "➕ Добавить аудио",
        "btn_add_folder": "📁 Добавить папку",
        "btn_clear": "🗑 Очистить список",
        "stats": "Загружено: {loaded} | Выбрано: {selected}",
        "player_frame": "Управление воспроизведением",
        "nothing_playing": "Ничего не играет",
        "now_playing": "Играет: {name}",
        "hotkeys_hint": "Клавиши: [Пробел] Пауза | [→] +20 сек | [Enter] В плейлист | [↑/↓] След./Пред. трек",
        "cover_frame": "Обложка трека",
        "no_cover": "🎵\n\nНет обложки",
        "cover_not_found": "🎵\n\nОбложка\nне найдена",
        "cover_select_prompt": "Выберите трек для\nвоспроизведения",
        "btn_prev": "⬅ Назад",
        "btn_next": "Вперед ➡",
        "page_label": "Страница {curr} из {total}",
        "row_pause": "⏸ Пауза",
        "row_resume": "▶ Продолж.",
        "row_start": "▶ Старт",
        "row_skip": "+20 сек",
        "row_in_playlist": "✔ В плейлисте",
        "row_add_playlist": "+ Плейлист",
        "transfer_idle": "Ожидание переноса файлов",
        "transfer_stopping": "Остановка после завершения текущего файла...",
        "btn_cancel": "✖ Отмена",
        "btn_copy": "📋 Сохранить (Копировать)",
        "btn_move": "✂ Переместить",
        "chk_playlist": "Копировать в playlist",
        "exit_title": "Идёт перенос файлов",
        "exit_msg": "Сейчас выполняется копирование/перемещение треков.\nПрервать процесс и закрыть программу?",
        "confirm_title": "Подтверждение",
        "confirm_clear": "Очистить весь загруженный список и сбросить выбор?",
        "dlg_add_files": "Выберите аудиофайлы",
        "ft_all_audio": "Все поддерживаемые аудио",
        "ft_tracker": "Трекерная музыка",
        "dlg_add_folder": "Выберите папку (включая подпапки)",
        "err_title": "Ошибка",
        "err_play": "Не удалось воспроизвести файл:\n{err}",
        "warn_title": "Внимание",
        "warn_no_selected": "Вы не выбрали ни одной песни!",
        "dlg_target_playlist": "Выберите папку, в которой создать папку 'playlist'",
        "dlg_target_direct": "Выберите папку назначения для файлов",
        "verb_move": "Перемещение",
        "verb_copy": "Копирование",
        "transfer_progress": "{verb}: {curr} из {total} ({pct}%) — {name}",
        "action_moved": "перемещено",
        "action_copied": "скопировано",
        "cancelled_title": "Прервано",
        "msg_cancelled": "Операция остановлена пользователем.\nУспешно {action} файлов до отмены: {count}\nПапка: {path}",
        "done_title": "Готово",
        "msg_done": "Успешно {action} файлов: {count}\nПапка: {path}",
    },
    "en": {
        "window_title": "Music Sorter Pro — Quick Playlist Selector",
        "btn_add_files": "➕ Add Audio",
        "btn_add_folder": "📁 Add Folder",
        "btn_clear": "🗑 Clear List",
        "stats": "Loaded: {loaded} | Selected: {selected}",
        "player_frame": "Playback Controls",
        "nothing_playing": "Nothing playing",
        "now_playing": "Playing: {name}",
        "hotkeys_hint": "Hotkeys: [Space] Pause | [→] +20 sec | [Enter] Toggle Playlist | [↑/↓] Prev/Next Track",
        "cover_frame": "Track Cover",
        "no_cover": "🎵\n\nNo cover",
        "cover_not_found": "🎵\n\nCover\nnot found",
        "cover_select_prompt": "Select a track\nto play",
        "btn_prev": "⬅ Prev",
        "btn_next": "Next ➡",
        "page_label": "Page {curr} of {total}",
        "row_pause": "⏸ Pause",
        "row_resume": "▶ Resume",
        "row_start": "▶ Start",
        "row_skip": "+20 sec",
        "row_in_playlist": "✔ In Playlist",
        "row_add_playlist": "+ Playlist",
        "transfer_idle": "Ready to transfer files",
        "transfer_stopping": "Stopping after current file finishes...",
        "btn_cancel": "✖ Cancel",
        "btn_copy": "📋 Save (Copy)",
        "btn_move": "✂ Move",
        "chk_playlist": "Copy to 'playlist' folder",
        "exit_title": "Transfer in Progress",
        "exit_msg": "Files are currently being copied or moved.\nAbort transfer and close the application?",
        "confirm_title": "Confirmation",
        "confirm_clear": "Clear the entire loaded list and reset selection?",
        "dlg_add_files": "Select audio files",
        "ft_all_audio": "All supported audio",
        "ft_tracker": "Tracker music",
        "dlg_add_folder": "Select folder (including subfolders)",
        "err_title": "Error",
        "err_play": "Failed to play file:\n{err}",
        "warn_title": "Warning",
        "warn_no_selected": "You haven't selected any tracks!",
        "dlg_target_playlist": "Select folder where 'playlist' subfolder will be created",
        "dlg_target_direct": "Select destination folder for files",
        "verb_move": "Moving",
        "verb_copy": "Copying",
        "transfer_progress": "{verb}: {curr} of {total} ({pct}%) — {name}",
        "action_moved": "moved",
        "action_copied": "copied",
        "cancelled_title": "Cancelled",
        "msg_cancelled": "Operation stopped by user.\nSuccessfully {action} before cancel: {count}\nFolder: {path}",
        "done_title": "Done",
        "msg_done": "Successfully {action} files: {count}\nFolder: {path}",
    },
}


class MusicSorterProApp:
    def __init__(self, root):
        self.root = root
        self.root.resizable(True, True)

        self.player = AudioPlayer()
        self.items_per_page = 12
        self.row_widgets = {}
        self.unsaved_select_changes = 0
        self.cover_photo = None
        self.is_transferring = False
        self.cancel_transfer_event = threading.Event()

        (
            self.files,
            self.selected_files,
            self.current_page,
            self.saved_volume,
            saved_use_playlist,
            self.lang,
        ) = load_session()

        self.use_playlist_var = tk.BooleanVar(value=saved_use_playlist)

        total_pages = max(1, (len(self.files) + self.items_per_page - 1) // self.items_per_page)
        if self.current_page >= total_pages:
            self.current_page = 0

        self.setup_ui()
        self.bind_hotkeys()
        self.apply_language()
        self.update_progress_loop()

        self.root.update_idletasks()
        self.root.geometry("")
        self.root.minsize(self.root.winfo_reqwidth(), self.root.winfo_reqheight())

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        atexit.register(self.save_state)

    def tr(self, key, **kwargs):
        text = TRANSLATIONS.get(self.lang, TRANSLATIONS["en"]).get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text

    def set_language(self, lang_code):
        if self.is_transferring or lang_code == self.lang or lang_code not in TRANSLATIONS:
            return
        self.lang = lang_code
        self.save_state()
        self.apply_language()

    def setup_ui(self):
        top_frame = tk.Frame(self.root, pady=8, padx=10)
        top_frame.pack(fill=tk.X)

        self.btn_add_files = tk.Button(
            top_frame, command=self.add_files,
            bg="#e1f5fe", font=("Arial", 10, "bold")
        )
        self.btn_add_files.pack(side=tk.LEFT)

        self.btn_add_folder = tk.Button(
            top_frame, command=self.add_folder,
            font=("Arial", 10)
        )
        self.btn_add_folder.pack(side=tk.LEFT, padx=5)

        self.btn_clear = tk.Button(
            top_frame, command=self.clear_list,
            bg="#ffcdd2", font=("Arial", 10)
        )
        self.btn_clear.pack(side=tk.LEFT, padx=5)

        # Переключатель языка справа в верхней панели
        lang_box = tk.Frame(top_frame)
        lang_box.pack(side=tk.RIGHT, padx=(10, 0))

        self.btn_lang_ru = tk.Button(
            lang_box, text="RU", width=3, font=("Arial", 8, "bold"),
            command=lambda: self.set_language("ru")
        )
        self.btn_lang_ru.pack(side=tk.LEFT, padx=1)

        self.btn_lang_en = tk.Button(
            lang_box, text="EN", width=3, font=("Arial", 8, "bold"),
            command=lambda: self.set_language("en")
        )
        self.btn_lang_en.pack(side=tk.LEFT, padx=1)

        self.lbl_stats = tk.Label(
            top_frame, font=("Arial", 10, "bold")
        )
        self.lbl_stats.pack(side=tk.RIGHT)

        self.player_frame = tk.LabelFrame(
            self.root, padx=10, pady=5
        )
        self.player_frame.pack(fill=tk.X, padx=10, pady=2)

        self.lbl_now_playing = tk.Label(
            self.player_frame,
            font=("Arial", 9, "italic"), fg="#333", anchor="w"
        )
        self.lbl_now_playing.pack(fill=tk.X)

        controls_subframe = tk.Frame(self.player_frame)
        controls_subframe.pack(fill=tk.X, pady=3)

        self.lbl_time = tk.Label(controls_subframe, text="00:00 / 00:00", width=13)
        self.lbl_time.pack(side=tk.LEFT)

        self.progress_canvas = tk.Canvas(
            controls_subframe, height=14, bg="#e0e0e0", highlightthickness=0, cursor="hand2"
        )
        self.progress_canvas.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.progress_canvas.bind("<Button-1>", self.seek_by_click)
        self.progress_bar = self.progress_canvas.create_rectangle(
            0, 0, 0, 14, fill="#4caf50", width=0
        )

        tk.Label(controls_subframe, text="🔊").pack(side=tk.LEFT)
        self.vol_scale = tk.Scale(
            controls_subframe, from_=0, to=100, orient=tk.HORIZONTAL,
            length=100, showvalue=0, command=self.on_volume_change
        )
        self.vol_scale.set(self.saved_volume)
        self.player.set_volume(self.saved_volume)
        self.vol_scale.pack(side=tk.LEFT)

        self.lbl_hotkeys = tk.Label(
            self.player_frame,
            font=("Arial", 8), fg="#666"
        )
        self.lbl_hotkeys.pack(anchor="w")

        content_frame = tk.Frame(self.root, padx=10, pady=5)
        content_frame.pack(fill=tk.BOTH, expand=True)

        self.list_frame = tk.Frame(content_frame, width=600, height=365)
        self.list_frame.pack(side=tk.LEFT, fill=tk.Y)
        self.list_frame.pack_propagate(False)

        self.cover_frame = tk.LabelFrame(
            content_frame, padx=8, pady=8, width=260
        )
        self.cover_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(12, 0))
        self.cover_frame.pack_propagate(False)

        self.cover_box = tk.Frame(
            self.cover_frame, width=240, height=240, bg="#eeeeee", relief=tk.SUNKEN, bd=1
        )
        self.cover_box.pack(pady=5)
        self.cover_box.pack_propagate(False)

        self.lbl_cover = tk.Label(
            self.cover_box,
            bg="#eeeeee",
            fg="#777777",
            font=("Arial", 11),
            justify=tk.CENTER,
        )
        self.lbl_cover.pack(fill=tk.BOTH, expand=True)

        self.lbl_cover_title = tk.Label(
            self.cover_frame,
            font=("Arial", 9),
            fg="#444444",
            wraplength=235,
            justify=tk.CENTER,
        )
        self.lbl_cover_title.pack(pady=(8, 0))

        page_frame = tk.Frame(self.root, pady=5)
        page_frame.pack(fill=tk.X)

        self.btn_prev = tk.Button(
            page_frame, command=self.prev_page, state=tk.DISABLED
        )
        self.btn_prev.pack(side=tk.LEFT, padx=20)

        self.lbl_page = tk.Label(page_frame)
        self.lbl_page.pack(side=tk.LEFT, expand=True)

        self.btn_next = tk.Button(
            page_frame, command=self.next_page, state=tk.DISABLED
        )
        self.btn_next.pack(side=tk.RIGHT, padx=20)

        bottom_frame = tk.Frame(self.root, pady=10, padx=10, bg="#f5f5f5")
        bottom_frame.pack(fill=tk.X)

        transfer_status_frame = tk.Frame(bottom_frame, bg="#f5f5f5")
        transfer_status_frame.pack(fill=tk.X, pady=(0, 8))

        status_header = tk.Frame(transfer_status_frame, bg="#f5f5f5")
        status_header.pack(fill=tk.X)

        self.lbl_transfer_status = tk.Label(
            status_header,
            font=("Arial", 9),
            fg="#555555",
            bg="#f5f5f5",
            anchor="w"
        )
        self.lbl_transfer_status.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.btn_cancel_transfer = tk.Button(
            status_header,
            command=self.cancel_transfer,
            bg="#ef9a9a",
            font=("Arial", 8, "bold"),
            state=tk.DISABLED,
            padx=8
        )
        self.btn_cancel_transfer.pack(side=tk.RIGHT)

        self.transfer_progress = ttk.Progressbar(
            transfer_status_frame, mode="determinate"
        )
        self.transfer_progress.pack(fill=tk.X, pady=(4, 0))

        buttons_row = tk.Frame(bottom_frame, bg="#f5f5f5")
        buttons_row.pack(fill=tk.X)

        self.btn_copy = tk.Button(
            buttons_row,
            command=lambda: self.process_files(move=False),
            bg="#c8e6c9", font=("Arial", 10, "bold"), padx=12, pady=6
        )
        self.btn_copy.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_move = tk.Button(
            buttons_row,
            command=lambda: self.process_files(move=True),
            bg="#ffe0b2", font=("Arial", 10, "bold"), padx=12, pady=6
        )
        self.btn_move.pack(side=tk.LEFT, padx=(0, 12))

        self.chk_playlist = tk.Checkbutton(
            buttons_row,
            variable=self.use_playlist_var,
            bg="#f5f5f5",
            activebackground="#f5f5f5",
            font=("Arial", 10),
        )
        self.chk_playlist.pack(side=tk.LEFT)

    def apply_language(self):
        self.root.title(self.tr("window_title"))

        if self.lang == "ru":
            self.btn_lang_ru.config(relief=tk.SUNKEN, bg="#bbdefb")
            self.btn_lang_en.config(relief=tk.RAISED, bg="#f0f0f0")
        else:
            self.btn_lang_en.config(relief=tk.SUNKEN, bg="#bbdefb")
            self.btn_lang_ru.config(relief=tk.RAISED, bg="#f0f0f0")

        self.btn_add_files.config(text=self.tr("btn_add_files"))
        self.btn_add_folder.config(text=self.tr("btn_add_folder"))
        self.btn_clear.config(text=self.tr("btn_clear"))

        self.player_frame.config(text=self.tr("player_frame"))
        if self.player.current_file:
            self.lbl_now_playing.config(text=self.tr("now_playing", name=os.path.basename(self.player.current_file)))
        else:
            self.lbl_now_playing.config(text=self.tr("nothing_playing"))

        self.lbl_hotkeys.config(text=self.tr("hotkeys_hint"))
        self.cover_frame.config(text=self.tr("cover_frame"))

        if not self.player.current_file:
            self.lbl_cover.config(text=self.tr("no_cover"))
            self.lbl_cover_title.config(text=self.tr("cover_select_prompt"))
        elif not self.cover_photo:
            self.lbl_cover.config(text=self.tr("cover_not_found"))

        self.btn_prev.config(text=self.tr("btn_prev"))
        self.btn_next.config(text=self.tr("btn_next"))

        if not self.is_transferring:
            self.lbl_transfer_status.config(text=self.tr("transfer_idle"))
        self.btn_cancel_transfer.config(text=self.tr("btn_cancel"))
        self.btn_copy.config(text=self.tr("btn_copy"))
        self.btn_move.config(text=self.tr("btn_move"))
        self.chk_playlist.config(text=self.tr("chk_playlist"))

        self.render_list()

    def update_cover(self, file_path=None):
        if not file_path:
            self.cover_photo = None
            self.lbl_cover.config(image="", text=self.tr("no_cover"))
            self.lbl_cover_title.config(text=self.tr("cover_select_prompt"))
            return

        photo = extract_cover_image(file_path, size=(240, 240))
        self.cover_photo = photo
        if photo:
            self.lbl_cover.config(image=photo, text="")
        else:
            self.lbl_cover.config(image="", text=self.tr("cover_not_found"))

        self.lbl_cover_title.config(text=os.path.basename(file_path))

    def bind_hotkeys(self):
        self.root.bind("<space>", self.hotkey_play_pause)
        self.root.bind("<Right>", self.hotkey_skip_20)
        self.root.bind("<Return>", self.hotkey_toggle_playlist)
        self.root.bind("<Up>", lambda e: self.hotkey_switch_track(-1))
        self.root.bind("<Down>", lambda e: self.hotkey_switch_track(1))

    def on_volume_change(self, val):
        self.saved_volume = int(float(val))
        self.player.set_volume(self.saved_volume)

    def save_state(self):
        save_session(
            self.files,
            self.selected_files,
            self.current_page,
            self.saved_volume,
            self.use_playlist_var.get(),
            self.lang,
        )
        self.unsaved_select_changes = 0

    def on_close(self):
        if self.is_transferring:
            if not messagebox.askyesno(self.tr("exit_title"), self.tr("exit_msg")):
                return
            self.cancel_transfer_event.set()
            return
        self.save_state()
        self.player.stop()
        self.root.destroy()

    def cancel_transfer(self):
        if self.is_transferring and not self.cancel_transfer_event.is_set():
            self.cancel_transfer_event.set()
            self.btn_cancel_transfer.config(state=tk.DISABLED)
            self.lbl_transfer_status.config(
                text=self.tr("transfer_stopping"),
                fg="#c62828"
            )

    def clear_list(self):
        if self.is_transferring or not self.files:
            return
        if not messagebox.askyesno(self.tr("confirm_title"), self.tr("confirm_clear")):
            return
        self.player.stop()
        self.reset_player_ui()
        self.files.clear()
        self.selected_files.clear()
        self.current_page = 0
        self.save_state()
        self.render_list()

    def hotkey_play_pause(self, event=None):
        if self.is_transferring or not self.files:
            return
        if not self.player.current_file:
            start_idx = self.current_page * self.items_per_page
            self.start_track(self.files[start_idx])
        else:
            self.toggle_play(self.player.current_file)

    def hotkey_skip_20(self, event=None):
        if not self.is_transferring and self.player.current_file:
            self.skip_20(self.player.current_file)

    def hotkey_toggle_playlist(self, event=None):
        if not self.is_transferring and self.player.current_file:
            self.toggle_select(self.player.current_file)

    def hotkey_switch_track(self, direction):
        if self.is_transferring or not self.files:
            return
        if not self.player.current_file:
            idx = self.current_page * self.items_per_page
        else:
            curr_idx = self.files.index(self.player.current_file)
            idx = max(0, min(len(self.files) - 1, curr_idx + direction))

        target_page = idx // self.items_per_page
        if target_page != self.current_page:
            self.current_page = target_page
        self.start_track(self.files[idx])

    def add_files(self):
        if self.is_transferring:
            return
        patterns = " ".join(f"*{ext}" for ext in SUPPORTED_EXTENSIONS)
        paths = filedialog.askopenfilenames(
            title=self.tr("dlg_add_files"),
            filetypes=[
                (self.tr("ft_all_audio"), patterns),
                ("MP3", "*.mp3"),
                ("FLAC", "*.flac"),
                ("OGG / OPUS", "*.ogg *.opus"),
                ("WAV", "*.wav"),
                (self.tr("ft_tracker"), "*.mod *.xm *.it *.s3m"),
            ],
        )
        if paths:
            for p in paths:
                if p not in self.files:
                    self.files.append(p)
            self.current_page = 0
            self.save_state()
            self.render_list()

    def add_folder(self):
        if self.is_transferring:
            return
        folder = filedialog.askdirectory(title=self.tr("dlg_add_folder"))
        if folder:
            for full_path in scan_folder_for_audio(folder):
                if full_path not in self.files:
                    self.files.append(full_path)
            self.current_page = 0
            self.save_state()
            self.render_list()

    def render_list(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        self.row_widgets.clear()

        total_files = len(self.files)
        total_pages = max(1, (total_files + self.items_per_page - 1) // self.items_per_page)

        self.update_stats_label()
        self.lbl_page.config(text=self.tr("page_label", curr=self.current_page + 1, total=total_pages))
        self.btn_prev.config(state=tk.NORMAL if self.current_page > 0 else tk.DISABLED)
        self.btn_next.config(state=tk.NORMAL if self.current_page < total_pages - 1 else tk.DISABLED)

        start_idx = self.current_page * self.items_per_page
        page_files = self.files[start_idx : start_idx + self.items_per_page]

        for idx, file_path in enumerate(page_files):
            is_current = self.player.current_file == file_path
            row_bg = "#e8f5e9" if is_current else self.root.cget("bg")

            row = tk.Frame(self.list_frame, pady=2, bg=row_bg)
            row.pack(fill=tk.X)

            filename = os.path.basename(file_path)
            display_name = filename if len(filename) <= 48 else filename[:45] + "..."

            tk.Label(
                row, text=f"{start_idx + idx + 1}. {display_name}",
                anchor="w", width=46, bg=row_bg,
                font=("Arial", 9, "bold" if is_current else "normal")
            ).pack(side=tk.LEFT)

            if is_current and not self.player.is_paused:
                play_text = self.tr("row_pause")
            elif is_current and self.player.is_paused:
                play_text = self.tr("row_resume")
            else:
                play_text = self.tr("row_start")

            tk.Button(
                row, text=play_text, width=10,
                command=lambda p=file_path: self.toggle_play(p)
            ).pack(side=tk.LEFT, padx=2)

            tk.Button(
                row, text=self.tr("row_skip"), width=8,
                command=lambda p=file_path: self.skip_20(p)
            ).pack(side=tk.LEFT, padx=2)

            is_selected = file_path in self.selected_files
            btn_select = tk.Button(
                row, text=self.tr("row_in_playlist") if is_selected else self.tr("row_add_playlist"),
                width=12, relief=tk.SUNKEN if is_selected else tk.RAISED,
                bg="#81c784" if is_selected else "#e0e0e0",
                command=lambda p=file_path: self.toggle_select(p)
            )
            btn_select.pack(side=tk.LEFT, padx=6)
            self.row_widgets[file_path] = {"select_btn": btn_select}

    def update_stats_label(self):
        self.lbl_stats.config(text=self.tr("stats", loaded=len(self.files), selected=len(self.selected_files)))

    def start_track(self, file_path, start_pos=0.0):
        try:
            self.player.play(file_path, start_pos)
            self.lbl_now_playing.config(text=self.tr("now_playing", name=os.path.basename(file_path)))
            self.update_cover(file_path)
            self.render_list()
        except Exception as e:
            messagebox.showerror(self.tr("err_title"), self.tr("err_play", err=e))

    def toggle_play(self, file_path):
        if self.player.current_file == file_path:
            self.player.toggle_pause()
            self.render_list()
        else:
            self.start_track(file_path, 0.0)

    def skip_20(self, file_path):
        if self.player.current_file != file_path:
            self.start_track(file_path, 20.0)
        else:
            new_pos = self.player.get_position() + 20.0
            if not self.player.seek(new_pos):
                self.reset_player_ui()
            self.render_list()

    def seek_by_click(self, event):
        if not self.player.current_file or self.player.track_length <= 0:
            return
        w = self.progress_canvas.winfo_width()
        ratio = max(0.0, min(1.0, event.x / w))
        self.player.seek(ratio * self.player.track_length)
        self.render_list()

    def reset_player_ui(self):
        self.lbl_now_playing.config(text=self.tr("nothing_playing"))
        self.lbl_time.config(text="00:00 / 00:00")
        self.progress_canvas.coords(self.progress_bar, 0, 0, 0, 14)
        self.update_cover(None)

    def update_progress_loop(self):
        if self.player.is_finished():
            self.player.stop()
            self.reset_player_ui()
            self.render_list()
        elif self.player.current_file and not self.player.is_paused:
            curr = self.player.get_position()
            total = self.player.track_length
            if total > 0:
                self.lbl_time.config(
                    text=f"{int(curr // 60):02d}:{int(curr % 60):02d} / {int(total // 60):02d}:{int(total % 60):02d}"
                )
                w = self.progress_canvas.winfo_width()
                fill_w = min(w, (curr / total) * w)
                self.progress_canvas.coords(self.progress_bar, 0, 0, fill_w, 14)
            else:
                self.lbl_time.config(text=f"{int(curr // 60):02d}:{int(curr % 60):02d} / --:--")
        self.root.after(200, self.update_progress_loop)

    def toggle_select(self, file_path):
        if self.is_transferring:
            return
        if file_path in self.selected_files:
            self.selected_files.remove(file_path)
            is_sel = False
        else:
            self.selected_files.add(file_path)
            is_sel = True

        if file_path in self.row_widgets:
            btn = self.row_widgets[file_path]["select_btn"]
            btn.config(
                text=self.tr("row_in_playlist") if is_sel else self.tr("row_add_playlist"),
                relief=tk.SUNKEN if is_sel else tk.RAISED,
                bg="#81c784" if is_sel else "#e0e0e0"
            )
        self.update_stats_label()

        self.unsaved_select_changes += 1
        if self.unsaved_select_changes >= 10:
            self.save_state()

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.render_list()

    def next_page(self):
        total_pages = (len(self.files) + self.items_per_page - 1) // self.items_per_page
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.render_list()

    def _set_controls_state(self, state):
        for btn in (
            self.btn_copy,
            self.btn_move,
            self.btn_add_files,
            self.btn_add_folder,
            self.btn_clear,
            self.chk_playlist,
            self.btn_lang_ru,
            self.btn_lang_en,
        ):
            btn.config(state=state)

    def process_files(self, move=False):
        if self.is_transferring:
            return
        if not self.selected_files:
            messagebox.showwarning(self.tr("warn_title"), self.tr("warn_no_selected"))
            return

        first_file = next(iter(self.selected_files))
        default_dir = os.path.dirname(first_file)
        use_playlist = self.use_playlist_var.get()

        dialog_title = (
            self.tr("dlg_target_playlist")
            if use_playlist
            else self.tr("dlg_target_direct")
        )

        target_base_dir = filedialog.askdirectory(
            title=dialog_title,
            initialdir=default_dir
        )
        if not target_base_dir:
            return

        self.is_transferring = True
        self.cancel_transfer_event.clear()
        self._set_controls_state(tk.DISABLED)
        self.btn_cancel_transfer.config(state=tk.NORMAL)
        self.player.stop()
        self.reset_player_ui()

        files_snapshot = list(self.selected_files)
        total_selected = len(files_snapshot)
        self.transfer_progress["maximum"] = total_selected
        self.transfer_progress["value"] = 0
        verb = self.tr("verb_move") if move else self.tr("verb_copy")

        def on_progress(current, total, filename):
            self.root.after(0, self._update_transfer_ui, current, total, filename, verb)

        def worker():
            count, target_dir, processed, cancelled = transfer_files(
                files_snapshot,
                target_base_dir,
                move=move,
                use_playlist_subfolder=use_playlist,
                progress_callback=on_progress,
                cancel_event=self.cancel_transfer_event
            )
            self.root.after(0, self._on_transfer_finished, count, target_dir, processed, cancelled, move)

        threading.Thread(target=worker, daemon=True).start()

    def _update_transfer_ui(self, current, total, filename, verb):
        if not self.is_transferring:
            return
        self.transfer_progress["value"] = current
        percent = int((current / total) * 100) if total > 0 else 100
        short_name = filename if len(filename) <= 45 else filename[:42] + "..."
        if not self.cancel_transfer_event.is_set():
            self.lbl_transfer_status.config(
                text=self.tr("transfer_progress", verb=verb, curr=current, total=total, pct=percent, name=short_name),
                fg="#1b5e20"
            )

    def _on_transfer_finished(self, count, target_dir, processed, cancelled, move):
        for path in processed:
            self.selected_files.discard(path)
            if move and path in self.files:
                self.files.remove(path)

        total_pages = max(1, (len(self.files) + self.items_per_page - 1) // self.items_per_page)
        if self.current_page >= total_pages:
            self.current_page = total_pages - 1

        self.save_state()
        self.render_list()

        self.is_transferring = False
        self._set_controls_state(tk.NORMAL)
        self.btn_cancel_transfer.config(state=tk.DISABLED)
        self.transfer_progress["value"] = 0
        self.lbl_transfer_status.config(text=self.tr("transfer_idle"), fg="#555555")

        action_word = self.tr("action_moved") if move else self.tr("action_copied")
        if cancelled:
            messagebox.showinfo(
                self.tr("cancelled_title"),
                self.tr("msg_cancelled", action=action_word, count=count, path=target_dir)
            )
        else:
            messagebox.showinfo(
                self.tr("done_title"),
                self.tr("msg_done", action=action_word, count=count, path=target_dir)
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = MusicSorterProApp(root)
    root.mainloop()
