# Music Sorter & FlashShuffler

**Manual audio preview & playlist selector + FAT32 USB randomizer (Win7–11)**

Набор лёгких утилит для быстрого **ручного отбора музыки на слух** (с неизвестных накопителей или из больших архивов) и случайной записи треков на флешки или старые MP3-плееры.  
Поддерживаются **Windows 7 SP1 / 8 / 8.1 / 10 / 11 (32-bit и 64-bit)**, а также запуск из исходников на **Linux / macOS**.

[English description below](#english)

---

## Что входит в набор

### 1. Music Sorter (`MusicSorter.exe`)
Плеер для сверхбыстрого **ручного прослушивания и отбора треков** в плейлист:
* **Управление с клавиатуры**: `Пробел` — пауза/старт, `→` — перемотка на `+20 сек`, `Enter` — добавить/убрать трек в плейлист, `↑` / `↓` — переключение треков.
* **Поддержка форматов**: `.mp3`, `.flac`, `.ogg`, `.opus`, `.wav`, `.mod`, `.xm`, `.it`, `.s3m` + рекурсивное сканирование подпапок.
* **Отображение обложек**: автоматическое извлечение обложек из тегов MP3/FLAC/OGG или папки с альбомом.
* **Автосохранение сессии**: запоминает загруженный список, отмеченные песни, страницу, громкость и язык (`RU / EN`).
* **Фоновый перенос с прогресс-баром**: копирование или перемещение выбранных треков в подпапку `playlist` или напрямую в указанный каталог с возможностью отмены.

### 2. FlashShuffler (`FlashShuffler.exe`)
Утилита для капризных MP3-плееров и автомагнитол, которые игнорируют встроенный shuffle и читают треки строго по таблице FAT, алфавиту или времени записи:
* **Случайный порядок записи на флешку**: пишет файлы по одному блоками со сбросом кэша (`fsync`), формируя случайный порядок в файловой системе FAT32/exFAT.
* **Тройной обход сортировки плеера**:
  * добавление случайного числового префикса (`001_`, `002_...`) с очисткой старых номеров;
  * сдвиг даты и времени изменения файлов (`mtime`) с шагом 1 минута по порядку записи;
  * разбивка на пронумерованные подпапки (`01`, `02`...) по заданному количеству треков.
* **Два режима**: запись на внешний носитель или перемешивание на месте.
* **Двуязычный интерфейс**: `RU / EN`.

---

## Скачивание готовых EXE (Windows 7 – 11)

Перейдите в раздел **[Releases](../../releases)** справа и скачайте:
* `MusicSorterPro.exe`
* `FlashShuffler.exe`

*(Оба файла собраны в 32-битном режиме и работают как на 32-битных, так и на 64-битных системах Windows начиная с Windows 7 SP1.)*

---

## Запуск из исходников и сборка EXE

### Установка зависимостей
```bash
pip install -r requirements.txt
```

### Запуск
```bash
python main.py           # Плеер для ручного отбора треков
python flash_shuffler.py # Рандомайзер для флешек
```

### Сборка EXE для Windows 7 – 11 (32-bit)
1. Установите **Python 3.8.10 (32-bit)** в `C:\Python38-32`.
2. Запустите `build_win7_32bit.bat` — готовые `.exe` появятся в папке `dist\`.

---

## Лицензия / License

Проект распространяется в общественном достоянии по лицензии **[The Unlicense](LICENSE)** — вы можете свободно использовать, изменять и распространять исходный код и собранные файлы в любых целях без ограничений.

---

<a name="english"></a>
## English Overview

**Manual audio preview & playlist selector + FAT32 USB randomizer (Win7–11)**

A lightweight toolkit for **fast manual listen-and-pick track auditioning** from unknown drives and shuffling audio onto hardware MP3 players / car stereos that sort files strictly by FAT entry order, filename, or modification timestamp.

* **Music Sorter (`main.py`)**: Fast keyboard-driven audio previewer (`Space` play/pause, `Right` +20s skip, `Enter` toggle playlist, `Up/Down` switch tracks) for quick manual curation, featuring cover art display, session persistence, background copy/move progress, and `RU / EN` UI.
* **FlashShuffler (`flash_shuffler.py`)**: Writes audio files in randomized physical FAT order with optional numeric prefixes (`001_`), sequential timestamps, and automatic subfolder splitting (`01`, `02`...).

Download ready-to-run Windows 7–11 (x86/x64) binaries from the **[Releases](../../releases)** page.
