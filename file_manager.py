import base64
import io
import json
import locale
import os
import shutil
import struct

try:
    from mutagen import File as MutagenFile
    from mutagen.flac import Picture
except ImportError:
    MutagenFile = None
    Picture = None

STATE_FILE = "session_state.json"
SUPPORTED_EXTENSIONS = (".mp3", ".flac", ".ogg", ".opus", ".wav", ".mod", ".xm", ".it", ".s3m")


def detect_system_language():
    try:
        sys_lang = locale.getdefaultlocale()[0] or ""
        if sys_lang.lower().startswith("ru"):
            return "ru"
    except Exception:
        pass
    return "en"


def is_supported_audio(filename):
    return filename.lower().endswith(SUPPORTED_EXTENSIONS)


def scan_folder_for_audio(folder_path):
    audio_files = []
    for root_dir, dirs, files in os.walk(folder_path):
        dirs.sort()
        for file in sorted(files):
            if is_supported_audio(file):
                audio_files.append(os.path.join(root_dir, file))
    return audio_files


def _synchsafe_to_int(b):
    return (b[0] << 21) | (b[1] << 14) | (b[2] << 7) | b[3]


def _extract_id3v2_apic(file_path):
    try:
        with open(file_path, "rb") as f:
            header = f.read(10)
            if len(header) < 10 or header[:3] != b"ID3":
                return None

            version = header[3]
            flags = header[5]
            tag_size = _synchsafe_to_int(header[6:10])
            tag_data = f.read(tag_size)

        pos = 0
        if (flags & 0x40) and len(tag_data) >= 4:
            ext_size = _synchsafe_to_int(tag_data[:4]) if version == 4 else struct.unpack(">I", tag_data[:4])[0]
            pos += ext_size if version == 4 else (ext_size + 4)

        while pos + 10 <= len(tag_data):
            frame_id = tag_data[pos:pos + 4]
            if frame_id == b"\x00\x00\x00\x00" or not frame_id.isalnum():
                break

            if version == 4:
                frame_size = _synchsafe_to_int(tag_data[pos + 4:pos + 8])
            else:
                frame_size = struct.unpack(">I", tag_data[pos + 4:pos + 8])[0]

            pos += 10
            if frame_size <= 0 or pos + frame_size > len(tag_data):
                break

            if frame_id == b"APIC":
                frame = tag_data[pos:pos + frame_size]
                if len(frame) < 4:
                    return None
                encoding = frame[0]
                mime_end = frame.find(b"\x00", 1)
                if mime_end == -1 or mime_end + 2 >= len(frame):
                    return None

                idx = mime_end + 2
                if encoding in (1, 2):
                    while idx + 1 < len(frame):
                        if frame[idx:idx + 2] == b"\x00\x00":
                            idx += 2
                            break
                        idx += 2
                else:
                    desc_end = frame.find(b"\x00", idx)
                    if desc_end == -1:
                        return None
                    idx = desc_end + 1

                img_bytes = frame[idx:]
                if img_bytes:
                    return img_bytes
            pos += frame_size
    except Exception:
        return None
    return None


def _extract_mutagen_cover(file_path):
    if MutagenFile is None:
        return None
    try:
        audio = MutagenFile(file_path)
        if audio is None:
            return None

        pictures = getattr(audio, "pictures", None)
        if pictures:
            return pictures[0].data

        tags = getattr(audio, "tags", None)
        if not tags:
            return None

        for key, tag in tags.items():
            if str(key).startswith("APIC") and getattr(tag, "data", None):
                return tag.data

        b64_pics = tags.get("metadata_block_picture")
        if b64_pics and Picture is not None:
            raw = base64.b64decode(b64_pics[0])
            pic = Picture(raw)
            if pic.data:
                return pic.data
    except Exception:
        return None
    return None


def _find_folder_cover(file_path):
    folder = os.path.dirname(file_path)
    if not folder or not os.path.isdir(folder):
        return None
    preferred = ("cover.jpg", "cover.jpeg", "cover.png", "folder.jpg", "folder.png", "front.jpg", "front.png")
    try:
        entries = os.listdir(folder)
        lower_map = {name.lower(): name for name in entries}
        for name in preferred:
            if name in lower_map:
                return os.path.join(folder, lower_map[name])
        for name in sorted(entries):
            if name.lower().endswith((".jpg", ".jpeg", ".png")):
                return os.path.join(folder, name)
    except Exception:
        return None
    return None


def extract_cover_image(file_path, size=(240, 240)):
    if not file_path or not os.path.exists(file_path):
        return None
    try:
        from PIL import Image, ImageTk
    except ImportError:
        return None

    img = None
    raw_bytes = _extract_mutagen_cover(file_path) or _extract_id3v2_apic(file_path)
    if raw_bytes:
        try:
            img = Image.open(io.BytesIO(raw_bytes))
        except Exception:
            img = None

    if img is None:
        folder_cover = _find_folder_cover(file_path)
        if folder_cover:
            try:
                img = Image.open(folder_cover)
            except Exception:
                img = None

    if img is None:
        return None

    try:
        img = img.convert("RGB")
        resample = getattr(Image, "Resampling", Image).LANCZOS
        img.thumbnail(size, resample)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None


def save_session(files, selected_files, current_page=0, volume=80, use_playlist_subfolder=True, lang="ru"):
    data = {
        "files": list(files),
        "selected_files": list(selected_files),
        "current_page": current_page,
        "volume": int(volume),
        "use_playlist_subfolder": bool(use_playlist_subfolder),
        "lang": lang,
    }
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка сохранения сессии: {e}")


def load_session():
    default_lang = detect_system_language()
    if not os.path.exists(STATE_FILE):
        return [], set(), 0, 80, True, default_lang
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        files = [p for p in data.get("files", []) if os.path.exists(p)]
        files_set = set(files)
        selected_files = {
            p for p in data.get("selected_files", []) if p in files_set
        }
        current_page = data.get("current_page", 0)
        volume = int(data.get("volume", 80))
        volume = max(0, min(100, volume))
        use_playlist_subfolder = bool(data.get("use_playlist_subfolder", True))
        lang = data.get("lang")
        if lang not in ("ru", "en"):
            lang = default_lang
        return files, selected_files, current_page, volume, use_playlist_subfolder, lang
    except Exception as e:
        print(f"Ошибка загрузки сессии: {e}")
        return [], set(), 0, 80, True, default_lang


def transfer_files(
    selected_files,
    target_base_dir,
    move=False,
    use_playlist_subfolder=True,
    progress_callback=None,
    cancel_event=None,
):
    if not selected_files or not target_base_dir:
        return 0, "", [], False

    target_dir = (
        os.path.join(target_base_dir, "playlist")
        if use_playlist_subfolder
        else target_base_dir
    )
    os.makedirs(target_dir, exist_ok=True)

    files_list = list(selected_files)
    total = len(files_list)
    success_count = 0
    processed_paths = []
    cancelled = False

    for idx, file_path in enumerate(files_list, start=1):
        if cancel_event is not None and cancel_event.is_set():
            cancelled = True
            break

        filename = os.path.basename(file_path)
        if progress_callback:
            progress_callback(idx - 1, total, filename)

        if not os.path.exists(file_path):
            if progress_callback:
                progress_callback(idx, total, filename)
            continue

        if os.path.abspath(os.path.dirname(file_path)) == os.path.abspath(target_dir):
            processed_paths.append(file_path)
            success_count += 1
            if progress_callback:
                progress_callback(idx, total, filename)
            continue

        dest_path = os.path.join(target_dir, filename)
        if os.path.exists(dest_path):
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(dest_path):
                dest_path = os.path.join(target_dir, f"{base}_{counter}{ext}")
                counter += 1

        try:
            if move:
                shutil.move(file_path, dest_path)
            else:
                shutil.copy2(file_path, dest_path)
            processed_paths.append(file_path)
            success_count += 1
        except Exception as e:
            print(f"Ошибка с файлом {file_path}: {e}")

        if progress_callback:
            progress_callback(idx, total, filename)

    return success_count, target_dir, processed_paths, cancelled
