import json
import locale
import os
import random
import re
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

SUPPORTED_EXTENSIONS = (".mp3", ".flac", ".ogg", ".opus", ".wav", ".wma", ".m4a", ".aac", ".mod", ".xm", ".it", ".s3m")
CONFIG_FILE = "shuffler_config.json"

TRANSLATIONS = {
    "ru": {
        "window_title": "FlashShuffler — Случайная запись на MP3-плеер / флешку",
        "lang_label": "Язык:",
        "mode_frame": "Режим работы",
        "mode_copy": "Скопировать в случайном порядке на флешку / в папку",
        "mode_inplace": "Перемешать на месте (переименовать и обновить даты в исходной папке)",
        "dirs_frame": "Папки",
        "btn_src": "📁 Исходная папка...",
        "btn_dst": "💾 Папка назначения...",
        "not_selected": "Не выбрана",
        "not_required": "(не требуется — работа в исходной папке)",
        "opts_frame": "Обход сортировки капризных MP3-плееров",
        "chk_prefix": "Добавлять случайный номер в начало имени (001_, 002_...)",
        "chk_clean": "Удалять старые числовые префиксы перед перемешиванием",
        "chk_time": "Менять дату/время изменения файлов по порядку записи (шаг 1 мин)",
        "chk_rec": "Искать треки также во вложенных подпапках",
        "chk_split": "Раскладывать по подпапкам (01, 02...) по",
        "split_suffix": "треков в каждой",
        "prog_frame": "Прогресс выполнения",
        "status_ready": "Готово к работе",
        "status_stopping": "Остановка операции...",
        "btn_cancel": "✖ Отмена",
        "btn_start": "🔀 Перемешать и записать",
        "dlg_select_src": "Выберите папку с исходной музыкой",
        "dlg_select_dst": "Выберите папку на флешке / плеере",
        "warn_title": "Внимание",
        "warn_no_src": "Выберите исходную папку с музыкой!",
        "warn_bad_split": "Укажите корректное количество треков в папке (целое число от 1)!",
        "warn_no_dst": "Выберите папку назначения (флешку)!",
        "warn_same_dir": "Исходная папка и папка назначения совпадают.\nДля перемешивания в той же папке выберите режим «Перемешать на месте».",
        "warn_no_tracks": "В выбранной папке не найдено аудиофайлов!",
        "exit_title": "Идёт запись на носитель",
        "exit_msg": "Сейчас идёт копирование или перемешивание файлов.\nПрервать процесс и закрыть окно?",
        "prog_writing": "Запись {idx} из {total}: {name}",
        "prog_written": "Записано {idx} из {total}: {name}",
        "prog_prep": "Подготовка {idx} из {total}: {name}",
        "prog_renamed": "Переименовано {idx} из {total}: {name}",
        "done_title": "Готово",
        "cancelled_title": "Прервано",
        "msg_cancelled": "Операция остановлена.\nОбработано треков: {processed} из {total}{err}",
        "msg_done": "Успешно обработано треков: {processed} из {total}{dest}{err}",
        "dest_info": "\nПапка назначения: {path}",
        "errors_header": "\n\nОшибок: {count}\n{preview}",
    },
    "en": {
        "window_title": "FlashShuffler — Random Audio Writer for MP3 Players / USB",
        "lang_label": "Language:",
        "mode_frame": "Operation Mode",
        "mode_copy": "Copy in random order to USB drive / target folder",
        "mode_inplace": "Shuffle in place (rename and update timestamps in source folder)",
        "dirs_frame": "Folders",
        "btn_src": "📁 Source folder...",
        "btn_dst": "💾 Target folder...",
        "not_selected": "Not selected",
        "not_required": "(not required — working in source folder)",
        "opts_frame": "MP3 Player Sorting Workarounds",
        "chk_prefix": "Add random number prefix to filename (001_, 002_...)",
        "chk_clean": "Strip existing numeric prefixes before shuffling",
        "chk_time": "Update file modification time in write order (1 min step)",
        "chk_rec": "Include audio files from subfolders",
        "chk_split": "Split into subfolders (01, 02...) with",
        "split_suffix": "tracks each",
        "prog_frame": "Progress",
        "status_ready": "Ready",
        "status_stopping": "Stopping operation...",
        "btn_cancel": "✖ Cancel",
        "btn_start": "🔀 Shuffle & Write",
        "dlg_select_src": "Select source music folder",
        "dlg_select_dst": "Select target folder on USB / MP3 player",
        "warn_title": "Warning",
        "warn_no_src": "Please select a source music folder!",
        "warn_bad_split": "Please enter a valid number of tracks per folder (integer >= 1)!",
        "warn_no_dst": "Please select a target folder (USB drive)!",
        "warn_same_dir": "Source and target folders are the same.\nSelect 'Shuffle in place' mode to shuffle within the same folder.",
        "warn_no_tracks": "No supported audio files found in the selected folder!",
        "exit_title": "Transfer in Progress",
        "exit_msg": "Files are currently being copied or shuffled.\nAbort operation and close the window?",
        "prog_writing": "Writing {idx} of {total}: {name}",
        "prog_written": "Written {idx} of {total}: {name}",
        "prog_prep": "Preparing {idx} of {total}: {name}",
        "prog_renamed": "Renamed {idx} of {total}: {name}",
        "done_title": "Done",
        "cancelled_title": "Cancelled",
        "msg_cancelled": "Operation stopped by user.\nProcessed tracks: {processed} of {total}{err}",
        "msg_done": "Successfully processed tracks: {processed} of {total}{dest}{err}",
        "dest_info": "\nTarget folder: {path}",
        "errors_header": "\n\nErrors: {count}\n{preview}",
    },
}


def detect_default_language():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f).get("lang")
                if saved in TRANSLATIONS:
                    return saved
        except Exception:
            pass
    try:
        sys_lang = locale.getdefaultlocale()[0] or ""
        if sys_lang.lower().startswith("ru"):
            return "ru"
    except Exception:
        pass
    return "en"


def save_language_config(lang):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump({"lang": lang}, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def is_audio_file(filename):
    return filename.lower().endswith(SUPPORTED_EXTENSIONS)


def strip_numeric_prefix(filename):
    base, ext = os.path.splitext(filename)
    cleaned = re.sub(r"^\d{1,5}[\s._-]+", "", base).strip()
    if not cleaned:
        cleaned = base
    return cleaned + ext


def sanitize_fat_filename(filename):
    base, ext = os.path.splitext(filename)
    base = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", base).rstrip(" .")
    if not base:
        base = "track"
    return base + ext


def copy_file_chunked(src_path, dst_path, cancel_event=None, chunk_size=256 * 1024):
    with open(src_path, "rb") as fsrc:
        with open(dst_path, "wb") as fdst:
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    break
                buf = fsrc.read(chunk_size)
                if not buf:
                    break
                fdst.write(buf)
            fdst.flush()
            try:
                os.fsync(fdst.fileno())
            except OSError:
                pass


class FlashShufflerApp:
    def __init__(self, root):
        self.root = root
        self.lang = detect_default_language()
        self.root.resizable(False, False)

        self.source_dir = ""
        self.target_dir = ""
        self.is_running = False
        self.cancel_event = threading.Event()

        self.var_mode = tk.StringVar(value="copy")
        self.var_prefix = tk.BooleanVar(value=True)
        self.var_clean_prefix = tk.BooleanVar(value=True)
        self.var_touch_time = tk.BooleanVar(value=True)
        self.var_recursive = tk.BooleanVar(value=False)
        self.var_split_folders = tk.BooleanVar(value=False)
        self.var_tracks_per_folder = tk.StringVar(value="100")

        self.setup_ui()
        self.apply_language()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def tr(self, key, **kwargs):
        text = TRANSLATIONS.get(self.lang, TRANSLATIONS["en"]).get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text

    def set_language(self, lang_code):
        if self.is_running or lang_code == self.lang or lang_code not in TRANSLATIONS:
            return
        self.lang = lang_code
        save_language_config(lang_code)
        self.apply_language()

    def setup_ui(self):
        main_frame = tk.Frame(self.root, padx=14, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель переключения языка
        top_bar = tk.Frame(main_frame)
        top_bar.pack(fill=tk.X, pady=(0, 6))

        lang_box = tk.Frame(top_bar)
        lang_box.pack(side=tk.RIGHT)

        self.lbl_lang = tk.Label(lang_box, font=("Arial", 8), fg="#555555")
        self.lbl_lang.pack(side=tk.LEFT, padx=(0, 4))

        self.btn_lang_ru = tk.Button(
            lang_box, text="RU", width=4, font=("Arial", 8, "bold"),
            command=lambda: self.set_language("ru"),
        )
        self.btn_lang_ru.pack(side=tk.LEFT, padx=1)

        self.btn_lang_en = tk.Button(
            lang_box, text="EN", width=4, font=("Arial", 8, "bold"),
            command=lambda: self.set_language("en"),
        )
        self.btn_lang_en.pack(side=tk.LEFT, padx=1)

        # Режим работы
        self.mode_frame = tk.LabelFrame(main_frame, padx=10, pady=8)
        self.mode_frame.pack(fill=tk.X, pady=(0, 8))

        self.rb_copy = tk.Radiobutton(
            self.mode_frame,
            variable=self.var_mode,
            value="copy",
            command=self.update_mode_ui,
            font=("Arial", 9, "bold"),
        )
        self.rb_copy.pack(anchor="w")

        self.rb_inplace = tk.Radiobutton(
            self.mode_frame,
            variable=self.var_mode,
            value="inplace",
            command=self.update_mode_ui,
            font=("Arial", 9),
        )
        self.rb_inplace.pack(anchor="w", pady=(2, 0))

        # Выбор папок
        self.dirs_frame = tk.LabelFrame(main_frame, padx=10, pady=8)
        self.dirs_frame.pack(fill=tk.X, pady=(0, 8))

        src_row = tk.Frame(self.dirs_frame)
        src_row.pack(fill=tk.X, pady=2)
        self.btn_src = tk.Button(src_row, width=21, command=self.select_source)
        self.btn_src.pack(side=tk.LEFT)
        self.lbl_src = tk.Label(src_row, fg="#666666", anchor="w", width=44)
        self.lbl_src.pack(side=tk.LEFT, padx=(8, 0))

        dst_row = tk.Frame(self.dirs_frame)
        dst_row.pack(fill=tk.X, pady=(4, 2))
        self.btn_dst = tk.Button(dst_row, width=21, command=self.select_target)
        self.btn_dst.pack(side=tk.LEFT)
        self.lbl_dst = tk.Label(dst_row, fg="#666666", anchor="w", width=44)
        self.lbl_dst.pack(side=tk.LEFT, padx=(8, 0))

        # Опции обхода сортировки плеера
        self.opts_frame = tk.LabelFrame(main_frame, padx=10, pady=8)
        self.opts_frame.pack(fill=tk.X, pady=(0, 8))

        self.chk_prefix = tk.Checkbutton(self.opts_frame, variable=self.var_prefix)
        self.chk_prefix.pack(anchor="w")

        self.chk_clean = tk.Checkbutton(self.opts_frame, variable=self.var_clean_prefix)
        self.chk_clean.pack(anchor="w")

        self.chk_time = tk.Checkbutton(self.opts_frame, variable=self.var_touch_time)
        self.chk_time.pack(anchor="w")

        self.chk_rec = tk.Checkbutton(self.opts_frame, variable=self.var_recursive)
        self.chk_rec.pack(anchor="w")

        # Разбивка на подпапки
        split_row = tk.Frame(self.opts_frame)
        split_row.pack(fill=tk.X, pady=(2, 0))

        self.chk_split = tk.Checkbutton(
            split_row,
            variable=self.var_split_folders,
            command=self.update_split_ui,
        )
        self.chk_split.pack(side=tk.LEFT)

        self.spin_per_folder = tk.Spinbox(
            split_row,
            from_=1,
            to=9999,
            width=6,
            textvariable=self.var_tracks_per_folder,
            justify=tk.CENTER,
        )
        self.spin_per_folder.pack(side=tk.LEFT, padx=4)

        self.lbl_split_suffix = tk.Label(split_row)
        self.lbl_split_suffix.pack(side=tk.LEFT)

        # Прогресс
        self.prog_frame = tk.LabelFrame(main_frame, padx=10, pady=8)
        self.prog_frame.pack(fill=tk.X, pady=(0, 10))

        status_row = tk.Frame(self.prog_frame)
        status_row.pack(fill=tk.X)

        self.lbl_status = tk.Label(status_row, anchor="w", fg="#333333")
        self.lbl_status.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.btn_cancel = tk.Button(
            status_row,
            command=self.cancel_operation,
            bg="#ef9a9a",
            font=("Arial", 8, "bold"),
            state=tk.DISABLED,
            padx=8,
        )
        self.btn_cancel.pack(side=tk.RIGHT)

        self.progress = ttk.Progressbar(self.prog_frame, mode="determinate")
        self.progress.pack(fill=tk.X, pady=(6, 0))

        # Кнопка запуска
        self.btn_start = tk.Button(
            main_frame,
            command=self.start_process,
            bg="#c8e6c9",
            font=("Arial", 10, "bold"),
            pady=8,
        )
        self.btn_start.pack(fill=tk.X)

    def apply_language(self):
        self.root.title(self.tr("window_title"))
        self.lbl_lang.config(text=self.tr("lang_label"))

        # Подсветка активной кнопки языка
        if self.lang == "ru":
            self.btn_lang_ru.config(relief=tk.SUNKEN, bg="#bbdefb")
            self.btn_lang_en.config(relief=tk.RAISED, bg="#f0f0f0")
        else:
            self.btn_lang_en.config(relief=tk.SUNKEN, bg="#bbdefb")
            self.btn_lang_ru.config(relief=tk.RAISED, bg="#f0f0f0")

        self.mode_frame.config(text=self.tr("mode_frame"))
        self.rb_copy.config(text=self.tr("mode_copy"))
        self.rb_inplace.config(text=self.tr("mode_inplace"))

        self.dirs_frame.config(text=self.tr("dirs_frame"))
        self.btn_src.config(text=self.tr("btn_src"))
        self.btn_dst.config(text=self.tr("btn_dst"))

        if self.source_dir:
            short = self.source_dir if len(self.source_dir) <= 44 else "..." + self.source_dir[-41:]
            self.lbl_src.config(text=short, fg="#000000")
        else:
            self.lbl_src.config(text=self.tr("not_selected"), fg="#666666")

        self.opts_frame.config(text=self.tr("opts_frame"))
        self.chk_prefix.config(text=self.tr("chk_prefix"))
        self.chk_clean.config(text=self.tr("chk_clean"))
        self.chk_time.config(text=self.tr("chk_time"))
        self.chk_rec.config(text=self.tr("chk_rec"))
        self.chk_split.config(text=self.tr("chk_split"))
        self.lbl_split_suffix.config(text=self.tr("split_suffix"))

        self.prog_frame.config(text=self.tr("prog_frame"))
        if not self.is_running:
            self.lbl_status.config(text=self.tr("status_ready"))
        self.btn_cancel.config(text=self.tr("btn_cancel"))
        self.btn_start.config(text=self.tr("btn_start"))

        self.update_mode_ui()

        self.root.update_idletasks()
        self.root.geometry("")

    def update_split_ui(self):
        if self.is_running:
            return
        state = tk.NORMAL if self.var_split_folders.get() else tk.DISABLED
        self.spin_per_folder.config(state=state)
        self.lbl_split_suffix.config(fg="#000000" if state == tk.NORMAL else "#777777")

    def update_mode_ui(self):
        if self.var_mode.get() == "inplace":
            self.btn_dst.config(state=tk.DISABLED)
            self.lbl_dst.config(text=self.tr("not_required"), fg="#666666")
            self.chk_rec.config(state=tk.DISABLED)
            self.var_recursive.set(False)
        else:
            self.btn_dst.config(state=tk.NORMAL)
            if self.target_dir:
                short = self.target_dir if len(self.target_dir) <= 44 else "..." + self.target_dir[-41:]
                self.lbl_dst.config(text=short, fg="#000000")
            else:
                self.lbl_dst.config(text=self.tr("not_selected"), fg="#666666")
            self.chk_rec.config(state=tk.NORMAL)
        self.update_split_ui()

    def select_source(self):
        if self.is_running:
            return
        folder = filedialog.askdirectory(title=self.tr("dlg_select_src"))
        if folder:
            self.source_dir = folder
            short = folder if len(folder) <= 44 else "..." + folder[-41:]
            self.lbl_src.config(text=short, fg="#000000")

    def select_target(self):
        if self.is_running:
            return
        folder = filedialog.askdirectory(title=self.tr("dlg_select_dst"))
        if folder:
            self.target_dir = folder
            short = folder if len(folder) <= 44 else "..." + folder[-41:]
            self.lbl_dst.config(text=short, fg="#000000")

    def collect_tracks(self):
        tracks = []
        if self.var_recursive.get() and self.var_mode.get() == "copy":
            for root_dir, dirs, files in os.walk(self.source_dir):
                dirs.sort()
                for f in sorted(files):
                    if is_audio_file(f):
                        tracks.append(os.path.join(root_dir, f))
        else:
            for f in sorted(os.listdir(self.source_dir)):
                full = os.path.join(self.source_dir, f)
                if os.path.isfile(full) and is_audio_file(f):
                    tracks.append(full)
        return tracks

    def _set_controls_state(self, state):
        for w in (
            self.btn_src,
            self.btn_dst,
            self.btn_start,
            self.rb_copy,
            self.rb_inplace,
            self.chk_prefix,
            self.chk_clean,
            self.chk_time,
            self.chk_rec,
            self.chk_split,
            self.spin_per_folder,
            self.btn_lang_ru,
            self.btn_lang_en,
        ):
            w.config(state=state)
        if state == tk.NORMAL:
            self.update_mode_ui()

    def cancel_operation(self):
        if self.is_running and not self.cancel_event.is_set():
            self.cancel_event.set()
            self.btn_cancel.config(state=tk.DISABLED)
            self.lbl_status.config(text=self.tr("status_stopping"), fg="#c62828")

    def on_close(self):
        if self.is_running:
            if not messagebox.askyesno(self.tr("exit_title"), self.tr("exit_msg")):
                return
            self.cancel_event.set()
            return
        self.root.destroy()

    def start_process(self):
        if self.is_running:
            return
        if not self.source_dir or not os.path.isdir(self.source_dir):
            messagebox.showwarning(self.tr("warn_title"), self.tr("warn_no_src"))
            return

        split_folders = self.var_split_folders.get()
        per_folder = 100
        if split_folders:
            try:
                per_folder = int(self.var_tracks_per_folder.get().strip())
                if per_folder < 1:
                    raise ValueError
            except ValueError:
                messagebox.showwarning(self.tr("warn_title"), self.tr("warn_bad_split"))
                return

        mode = self.var_mode.get()
        if mode == "copy":
            if not self.target_dir or not os.path.isdir(self.target_dir):
                messagebox.showwarning(self.tr("warn_title"), self.tr("warn_no_dst"))
                return
            if os.path.abspath(self.source_dir) == os.path.abspath(self.target_dir):
                messagebox.showwarning(self.tr("warn_title"), self.tr("warn_same_dir"))
                return

        tracks = self.collect_tracks()
        if not tracks:
            messagebox.showwarning(self.tr("warn_title"), self.tr("warn_no_tracks"))
            return

        random.shuffle(tracks)

        self.is_running = True
        self.cancel_event.clear()
        self._set_controls_state(tk.DISABLED)
        self.btn_cancel.config(state=tk.NORMAL)

        total = len(tracks)
        self.progress["maximum"] = total
        self.progress["value"] = 0

        use_prefix = self.var_prefix.get()
        clean_prefix = self.var_clean_prefix.get()
        touch_time = self.var_touch_time.get()
        target_dir = self.target_dir

        def report_progress(idx, total_count, text):
            self.root.after(0, self._update_ui_progress, idx, total_count, text)

        def worker():
            processed = 0
            errors = []
            digits = max(3, len(str(total)))
            folder_count = (total + per_folder - 1) // per_folder if split_folders else 1
            folder_digits = max(2, len(str(folder_count)))
            base_ts = time.time() - total * 60

            if mode == "copy":
                os.makedirs(target_dir, exist_ok=True)
                for idx, src_path in enumerate(tracks, start=1):
                    if self.cancel_event.is_set():
                        break

                    orig_name = os.path.basename(src_path)

                    if split_folders:
                        folder_idx = (idx - 1) // per_folder + 1
                        sub_name = f"{folder_idx:0{folder_digits}d}"
                        dest_folder = os.path.join(target_dir, sub_name)
                        os.makedirs(dest_folder, exist_ok=True)
                        status_text = f"[{sub_name}] " + self.tr("prog_writing", idx=idx, total=total, name=orig_name)
                    else:
                        dest_folder = target_dir
                        status_text = self.tr("prog_writing", idx=idx, total=total, name=orig_name)

                    report_progress(idx - 1, total, status_text)

                    name = strip_numeric_prefix(orig_name) if clean_prefix else orig_name
                    name = sanitize_fat_filename(name)
                    if use_prefix:
                        name = f"{idx:0{digits}d}_{name}"

                    dst_path = os.path.join(dest_folder, name)
                    if os.path.exists(dst_path):
                        b, ext = os.path.splitext(name)
                        c = 1
                        while os.path.exists(dst_path):
                            dst_path = os.path.join(dest_folder, f"{b}_{c}{ext}")
                            c += 1

                    try:
                        copy_file_chunked(src_path, dst_path, cancel_event=self.cancel_event)
                        if self.cancel_event.is_set():
                            if os.path.exists(dst_path):
                                try:
                                    os.remove(dst_path)
                                except OSError:
                                    pass
                            break

                        if touch_time:
                            ts = base_ts + idx * 60
                            try:
                                os.utime(dst_path, (ts, ts))
                            except OSError:
                                pass

                        processed += 1
                    except Exception as e:
                        errors.append(f"{orig_name}: {e}")

                    report_progress(idx, total, self.tr("prog_written", idx=idx, total=total, name=orig_name))

            else:
                temp_items = []
                for idx, src_path in enumerate(tracks, start=1):
                    if self.cancel_event.is_set():
                        break
                    orig_name = os.path.basename(src_path)
                    report_progress(idx - 1, total, self.tr("prog_prep", idx=idx, total=total, name=orig_name))
                    tmp_name = f"__shuf_tmp_{idx:0{digits}d}_{os.getpid()}{os.path.splitext(orig_name)[1]}"
                    tmp_path = os.path.join(self.source_dir, tmp_name)
                    try:
                        os.rename(src_path, tmp_path)
                        temp_items.append((idx, orig_name, tmp_path))
                    except Exception as e:
                        errors.append(f"{orig_name}: {e}")

                for idx, orig_name, tmp_path in temp_items:
                    if split_folders:
                        folder_idx = (idx - 1) // per_folder + 1
                        sub_name = f"{folder_idx:0{folder_digits}d}"
                        dest_folder = os.path.join(self.source_dir, sub_name)
                        os.makedirs(dest_folder, exist_ok=True)
                    else:
                        dest_folder = self.source_dir

                    name = strip_numeric_prefix(orig_name) if clean_prefix else orig_name
                    name = sanitize_fat_filename(name)
                    if use_prefix:
                        name = f"{idx:0{digits}d}_{name}"

                    final_path = os.path.join(dest_folder, name)
                    if os.path.exists(final_path):
                        b, ext = os.path.splitext(name)
                        c = 1
                        while os.path.exists(final_path):
                            final_path = os.path.join(dest_folder, f"{b}_{c}{ext}")
                            c += 1

                    try:
                        os.rename(tmp_path, final_path)
                        if touch_time:
                            ts = base_ts + idx * 60
                            try:
                                os.utime(final_path, (ts, ts))
                            except OSError:
                                pass
                        processed += 1
                    except Exception as e:
                        errors.append(f"{orig_name}: {e}")

                    report_progress(idx, total, self.tr("prog_renamed", idx=idx, total=total, name=name))

            cancelled = self.cancel_event.is_set()
            self.root.after(0, self._on_finished, processed, total, cancelled, errors, mode)

        threading.Thread(target=worker, daemon=True).start()

    def _update_ui_progress(self, current, total, text):
        if not self.is_running:
            return
        self.progress["value"] = current
        short_text = text if len(text) <= 58 else text[:55] + "..."
        if not self.cancel_event.is_set():
            self.lbl_status.config(text=short_text, fg="#1b5e20")

    def _on_finished(self, processed, total, cancelled, errors, mode):
        self.is_running = False
        self._set_controls_state(tk.NORMAL)
        self.btn_cancel.config(state=tk.DISABLED)
        self.progress["value"] = 0
        self.lbl_status.config(text=self.tr("status_ready"), fg="#333333")

        err_text = ""
        if errors:
            preview = "\n".join(errors[:5])
            err_text = self.tr("errors_header", count=len(errors), preview=preview)

        if cancelled:
            messagebox.showinfo(
                self.tr("cancelled_title"),
                self.tr("msg_cancelled", processed=processed, total=total, err=err_text),
            )
        else:
            dest_info = self.tr("dest_info", path=self.target_dir) if mode == "copy" else ""
            messagebox.showinfo(
                self.tr("done_title"),
                self.tr("msg_done", processed=processed, total=total, dest=dest_info, err=err_text),
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = FlashShufflerApp(root)
    root.mainloop()
