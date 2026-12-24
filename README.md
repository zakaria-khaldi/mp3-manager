# MP3 Manager

**English** | [Français](README.fr.md)

A Windows terminal tool to manage a personal MP3 library: rename new downloads, sort them with prefixes, edit their tags, pick songs from albums and copy everything to a USB stick.

```text
What do you want to do ?

1. New Files
2. New Files (playlist mode)
3. Copy to All & Current
4. Copy to USB
5. Edit Metadata
6. Add songs from Albums
7. Fix covers
8. Back
```

## Contents

- [Requirements](#requirements)
- [Installation](#installation)
- [How it works](#how-it-works)
- [Menu guide](#menu-guide)
- [Configuration](#configuration)
- [Known limitations](#known-limitations)
- [Project structure](#project-structure)
- [License](#license)

## Requirements

- **Windows** (the menus use `msvcrt`, which only exists on Windows)
- **Python 3.12** or newer
- **[ffmpeg](https://ffmpeg.org/)** available in your `PATH`, only needed for "Fix covers"
- The Python packages in `requirements.txt`:
  - `mutagen` reads and writes the MP3 tags
  - `pyperclip` copies the current value to the clipboard when you edit it

## Installation

1. Download the project and install the packages:

   ```bash
   git clone https://github.com/zakaria-khaldi/mp3-manager.git
   cd mp3-manager
   pip install -r requirements.txt
   ```

2. Optional: install ffmpeg.

   ```bash
   winget install Gyan.FFmpeg
   ```

3. Run the setup script:

   ```bash
   python first_run.py
   ```

   It opens a window to choose your music folder, asks for the path of your USB stick, creates the folders and writes `config.json`. If you close the window without choosing, it uses `Music\MP3 Manager` in your user folder.

4. Start the program, in English or in French:

   ```bash
   python mp3_manager.py
   python mp3_manager_fr.py
   ```

## How it works

### Folders

| Folder | Contents |
| --- | --- |
| `Temp` | New downloads, waiting to be renamed |
| `All` | Every song you keep |
| `Current` | The songs you want on your USB stick |
| `Albums` | Full albums, one subfolder per album |

### Usual workflow

1. Put your new MP3 files in `Temp`.
2. Use **New Files** to rename them and add a prefix.
3. Use **Copy to All & Current** to add them to your library.
4. Plug in your USB stick and use **Copy to USB**.

### Prefixes

A prefix is a short code at the start of the filename. It keeps songs of the same category together when files are sorted by name.

| Type | Format | Example |
| --- | --- | --- |
| Category | `<prefix>-<name>` | `F-Take On Me - a-ha.mp3` |
| Live concert | `L-<artist> - <city> <year>` | `L-Daft Punk - Paris 2007.mp3` |
| Album | `X-<artist initials>-<album initials>-<track>-<title> - <artist>` | `X-PF-TDSOTM-4-Time - Pink Floyd.mp3` |

You choose the category prefixes. The list in `config.json` is a reminder shown when you name songs one by one.

## Menu guide

Most menus react to a single key press, without Enter. Song and album numbers, and any text you type, need Enter.

### 1. New Files

Processes the songs placed directly in `Temp`:

1. Optionally renames them all to `title - artist`, using their tags.
2. Adds a prefix, either the same one for every song or one by one.

Leaving the prefix empty removes the existing one (1 to 3 characters followed by `-`).

### 2. New Files (playlist mode)

For playlists downloaded as folders. Put one folder per playlist in `Temp`, **with no loose files next to them**. The folder's name becomes the prefix of its songs:

```text
Temp\F\Take On Me.mp3   ->   Temp\F-Take On Me.mp3
```

This mode also removes the `SpotiDownloader.com - ` text from filenames, along with any existing prefix of 1 or 2 characters. It can rename songs to `title - artist` too. The preview shows one example, then the renaming starts by itself after 4 seconds.

### 3. Copy to All & Current

Copies the songs from `Temp` to `All` and `Current`, then asks whether to delete them from `Temp`. A file with the same name in the destination is replaced.

### 4. Copy to USB

Copies the songs from `Current` to the USB stick, skipping filenames already on it. Nothing is deleted from the stick.

### 5. Edit Metadata

Choose `All`, `Current` or `Temp`, then a page, then a song. You can:

- edit its title, artist, album or track number
- add or remove a prefix
- rename the file freely, or as `title - artist`
- turn it into a live concert: enter the artist, city and year, and the tags and filename are filled in

When you edit a tag or rename a file freely, the current value is copied to the clipboard so you can paste and adjust it.

Songs are listed 30 at a time:

| Key | Action |
| --- | --- |
| `a` | Previous page |
| `e` | Next page |
| `z` | Select this page, then choose a number |
| `r` | Exit |

### 6. Add songs from Albums

Choose a page, then an album, then type the track numbers you want, separated by spaces (for example `3 7 10 12`). The songs are copied to `Current` with an album prefix. The original files in `Albums` are not changed.

### 7. Fix covers

Extracts the cover of every song in the chosen folder and embeds it again as a standard front cover, using ID3v2.3 tags. This can help with players that don't show some covers. The audio is not re-encoded, and songs without a cover are skipped.

## Configuration

`first_run.py` creates `config.json`. You can also copy `config.example.json` to `config.json` and fill it in yourself:

```json
{
  "all_dir": "C:/Users/you/Music/MP3 Manager/All",
  "current_dir": "C:/Users/you/Music/MP3 Manager/Current",
  "temp_dir": "C:/Users/you/Music/MP3 Manager/Temp",
  "usb_dir": "E:/",
  "albums_dir": "C:/Users/you/Music/MP3 Manager/Albums",
  "prefixes": [
    "F: 80s and 90s",
    "L: Live Concert",
    "X: Album"
  ]
}
```

| Key | Meaning |
| --- | --- |
| `all_dir`, `current_dir`, `temp_dir`, `albums_dir` | Paths of the four folders |
| `usb_dir` | Path of the USB stick |
| `prefixes` | Reminder list shown when choosing a prefix |

Use `/` in paths, or double each backslash (`\\`). Both language versions share this file, and Git ignores it.

Running `first_run.py` again asks for confirmation, keeps your prefixes and replaces the folder paths. It doesn't move your music.

## Known limitations

- **Invalid input can close the program**, such as a letter where a number is expected or a number that isn't in the list.
- **Renaming to a filename that already exists** stops the program. The existing file is not overwritten.
- **Editing a tag removes the song's date tag.** This also applies to the live concert option.
- **Removing a prefix that doesn't exist** stops the program.
- **Playlist mode** stops if `Temp` is empty or contains loose files.
- **Albums** should contain only MP3 files, each with its own track number. A missing number stops the program, and only one of two songs with the same number is listed.
- **Keep only tagged MP3 files in your folders.** Other files, or songs without tags, can stop the program.

If the program stops, your files stay where they are, but an action on several songs may be only partly done. Start it again to continue.

## Project structure

| File | Role |
| --- | --- |
| `mp3_manager.py` | The program, in English |
| `mp3_manager_fr.py` | The same program, in French |
| `first_run.py` | First-time setup: folders and `config.json` |
| `config.example.json` | Configuration template |
| `requirements.txt` | Python packages to install |

The code of `mp3_manager.py` has three parts:

- **Helper functions** clear the screen, read input and display lists page by page.
- **`Song`** represents one MP3 file: its tags, renaming, prefixes, copying and cover.
- **`MusicEditor`** loads the configuration and runs the menus.

To add an entry to the main menu, write a method in `MusicEditor` and add it to `self.actions`. The menu reads a single key, so it can hold at most 8 actions plus "Back".

To remove the text of another download site, add it to the `WATERMARKS` list at the top of the file.

## License

[MIT](LICENSE)
