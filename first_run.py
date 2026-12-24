import ctypes
import json
import string
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / "config.json"
EXAMPLE_PATH = HERE / "config.example.json"

DEFAULT_BASE = Path.home() / "Music" / "MP3 Manager"

# Key in config.json -> folder to create inside the main folder
FOLDERS = {
    "all_dir": "All",
    "current_dir": "Current",
    "temp_dir": "Temp",
    "albums_dir": "Albums",
}

DRIVE_REMOVABLE = 2  # Value Windows uses for USB sticks


def ask_base_dir():
    """Open a window to choose where to create the folders. Cancelling uses the default."""
    print("Choose where to store your music in the window that just opened.")
    root = tk.Tk()
    root.withdraw()  # Hide the empty main window
    root.attributes("-topmost", True)  # Show the dialog in front of the terminal
    answer = filedialog.askdirectory(title="Where do you want to store your music ?", initialdir=Path.home() / "Music")
    root.destroy()
    if not answer:
        print(f"No folder chosen, using {DEFAULT_BASE}")
        return DEFAULT_BASE
    return Path(answer)


def find_usb_drives():
    """Return the removable drives plugged in right now (ex: ["E:/"])."""
    if sys.platform != "win32":
        return []
    drives = [f"{letter}:/" for letter in string.ascii_uppercase]
    return [d for d in drives if ctypes.windll.kernel32.GetDriveTypeW(d.replace("/", "\\")) == DRIVE_REMOVABLE]


def ask_usb_dir():
    """Suggest the USB stick that was found, or ask for its path."""
    drives = find_usb_drives()
    if drives:
        print(f"\nUSB drive(s) found: {', '.join(drives)}")
        answer = input(f"USB path (Enter = {drives[0]}): ")
    else:
        print("\nNo USB drive found. You can still enter the path it usually has.")
        answer = ""
        while answer.strip() == "":
            answer = input("USB path (ex: E:/): ")

    answer = answer.strip().strip('"')
    if answer == "":
        return drives[0]
    # "E" or "E:" -> "E:/"
    if len(answer.rstrip(":")) == 1 and answer[0].isalpha():
        return f"{answer[0].upper()}:/"
    return Path(answer).as_posix()


def load_prefixes():
    """Keep the prefixes of the current config, or start with the example ones."""
    for path in (CONFIG_PATH, EXAMPLE_PATH):
        if path.exists():
            config = json.loads(path.read_text(encoding="utf-8"))
            if "prefixes" in config:
                return config["prefixes"]
    return ["X: Album"]


def create_folders(base_dir):
    """Create the folders (existing ones are left as they are) and return their paths."""
    paths = {}
    for key, name in FOLDERS.items():
        folder = base_dir / name
        status = "EXISTS" if folder.is_dir() else "CREATED"
        folder.mkdir(parents=True, exist_ok=True)
        print(f"[{status}] {folder}")
        paths[key] = folder.as_posix()
    return paths


def main():
    # Never replace an existing config without asking
    if CONFIG_PATH.exists():
        print("config.json already exists. Your prefixes will be kept, but its folder paths will be replaced.")
        if input("Do you want to continue ? (y/n) ").strip().lower() != "y":
            print("Nothing was changed.")
            return
        print()

    try:
        prefixes = load_prefixes()
        base_dir = ask_base_dir()
        usb_dir = ask_usb_dir()
        print()
        config = create_folders(base_dir)
        config["usb_dir"] = usb_dir
        config["prefixes"] = prefixes
        # ensure_ascii=False keeps letters like "Я" readable in the file
        CONFIG_PATH.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    except json.JSONDecodeError as e:
        print(f"[ERROR] A config file is not valid JSON: {e}")
        return
    except OSError as e:
        print(f"[ERROR] {e}")
        return

    print(f"\nConfig saved to {CONFIG_PATH}")
    print("You can edit the prefixes in this file, then run mp3_manager.py.")


if __name__ == "__main__":
    main()
