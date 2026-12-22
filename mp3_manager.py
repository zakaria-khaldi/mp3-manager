import json
import os
import shutil
import subprocess
import msvcrt
from time import sleep
from pathlib import Path
 
import pyperclip
from mutagen.easyid3 import EasyID3
 
HERE = Path(__file__).resolve().parent
FORBIDDEN = '\\/:*?"<>|'
WATERMARKS = ["SpotiDownloader.com - "]
METADATA_FIELDS = ["title", "artist", "album", "tracknumber"]
 
TITLE = r"""
    __  ___           _         ______    ___ __
   /  |/  /_  _______(_)____   / ____/___/ (_) /_____  _____
  / /|_/ / / / / ___/ / ___/  / __/ / __  / / __/ __ \/ ___/
 / /  / / /_/ (__  ) / /__   / /___/ /_/ / / /_/ /_/ / /
/_/  /_/\__,_/____/_/\___/  /_____/\__,_/_/\__/\____/_/
"""
 
 
# ---------------------------------------------------------------- terminal helpers
 
def clear():
    os.system("cls" if os.name == "nt" else "clear")
    print(TITLE)

def ask_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a valid integer.")

def ask_str(prompt):
    while True:
        try:
            return input(prompt)
        except ValueError:
            print("Please enter a valid string")

def pick(actions, label=str):
    for i, action in enumerate(actions, start=1):
        print(f"{i}. {action}")
    print(f"{len(actions) + 1}. Back")
    while True:
        choice = ask_int("\nEnter your choice: ")
        if choice == len(actions) + 1:
            return None
        if 1 <= choice <= len(actions):
            return actions[choice - 1]
        print("Invalid choice.")

def input_yn(input=None):
    if input != None: 
        print(input)
    return msvcrt.getwch().lower()

def getmp3s(folder):
    return sorted(path for path in Path(folder).iterdir() if path.is_file() and path.suffix)



class Song:
    def __init__(self, path):
        self.path = Path(path)
        self._metadata = None

    @property
    def song_path(self):
        return self.path

    @property
    def metadata(self):
        if self._metadata is None:
            self._metadata = EasyID3(self.path)
            if "date" in self._metadata:
                del self._metadata["date"]
        return self._metadata


    def get_field(self, field):
        self.metadata
        if field not in METADATA_FIELDS:
            raise ValueError("Field not in expected fields")
        return self._metadata[field][0].split("/")[0]


    def set(self, **fields):
        self.metadata
        for field, value in fields.items():
            self._metadata[field] = [value]
        self._metadata.save()


    @staticmethod
    def safe_filename(name):
        for char in FORBIDDEN:
            name = name.replace(char, "")
        return name


    def rename(self, newname):
        self.metadata
        if newname[-4:] != ".mp3":
            newname += self.path.suffix
        new_path = self.path.with_name(self.safe_filename(newname))
        self.path.rename(new_path)
        self.path = new_path
        self._metadata = None

    def rename_ta(self):
        self.metadata
        newname = self.safe_filename(f"{self.get_field("title")} - {self.get_field("artist")}")
        self.rename(newname)


    def addprefix(self, prefix):
        newname = f"{prefix}-{self.path.name}"
        self.rename(newname)


    def albumprefix(self):
        prefix = "X-"
        for field in METADATA_FIELDS[1:3]:
            for i in self.get_field(field).split(" "):
                prefix += i[0].upper()
            prefix += "-"
        prefix += self.get_field("tracknumber").split("/")[0]
        self.addprefix(prefix)


    def make_live(self, artist, city, year):
        title = f"{artist} - {city} {year}"
        self.set(title=title, artist=artist, album="Live Concert")
        self.rename(title)
        self.addprefix("L")


    def remove_watermark(self):
        for watermark in WATERMARKS:
            if self.path.name[:len(watermark)] in WATERMARKS:
                newname = self.path.name[len(watermark):]
                self.rename(newname)
        for i in range(1, 3):
            if self.path.name[i] == "-":
                self.rename(self.path.name[i+1:])

 

    def fix_cover(self):
        cover_path = Path(str(self.path)[:-3] + "jpg")
        temp_path = Path(str(self.path)[:-3] + "_temp.mp3")
        try:
            # Extract cover from file
            extract = subprocess.run(
                    ["ffmpeg", "-y", "-i", self.path, "-an", "-vcodec", "copy", cover_path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
            )

            if extract.returncode != 0 or not os.path.exists(cover_path):
                print(f"[SKIP] {self.path.name}: No cover or extraction failed")
                return

            # Re embed cover into file
            embed = subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-i", self.path,
                    "-i", cover_path,
                    "-map", "0:a",
                    "-map", "1",
                    "-c", "copy",
                    "-id3v2_version", "3",
                    "-metadata:s:v", "title=Album cover",
                    "-metadata:s:v", "comment=Cover (front)",
                    temp_path
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            if embed.returncode != 0:
                print(f"[ERROR] {self.path.name}: embed failed")

            os.replace(temp_path, self.path)
            os.remove(cover_path)

            print(f"[SUCCESS] {self.path.name}: Resized cover")
        
        except Exception as e:
            print(f"[ERROR] {self.path.name}: {e}")




class MusicEditor:
    def __init__(self, config_path=HERE / "config.json"):
        config = json.loads(Path(config_path).read_text(encoding="utf-8"))
        self.all_dir = Path(config["all_dir"])
        self.current_dir = Path(config["current_dir"])
        self.temp_dir = Path(config["temp_dir"])
        self.usb_dir = Path(config["usb_dir"])
        self.albums_dir = Path(config["albums_dir"])
        self.prefixes = config["prefixes"]

        self.actions = {
            "New Files": self.new_files,
            "New Files (playlist mode)": self.new_files_playlist,
            "Copy to All & Current": self.copy_to_allcur,
            "Copy to USB": self.copy_to_usb,
            "Edit Metadata": self.edit_metadata,
            "Add songs from Albums": self.add_from_albums,
            "Fix covers": self.fix_covers
        }

    @staticmethod
    def get_songs(dir):
        songs = [Song(i) for i in getmp3s(dir)]
        return songs

    @property
    def temp_songs(self):
        return self.get_songs(self.temp_dir)

    @property
    def current_songs(self):
        return self.get_songs(self.current_dir)

    @property
    def all_songs(self):
        return self.get_songs(self.all_dir)
        

    def run(self):
        while True:
            print(TITLE)
            print("What do you want to do ?\n")
            action = pick(list(self.actions))
            if action is None:
                return
            self.actions[action]() # () are to execute the method stored in the dict


    def new_files(self):
        clear()
        songs = self.temp_songs
        if input_yn('Do you want to rename songs as "title - artist" ? (y/n)" ') == "y":
            for song in songs:
                song.rename_ta()
            print(f'All songs have been renamed as "title - artist"')
            sleep(1)
            clear()

        songs = self.temp_songs
        if input_yn('Do you want to choose the same prefix for all songs ? (y/n)') == "y":
            clear()
            prefix = ask_str("Enter your desired prefix: ")
            for song in songs:
                song.addprefix(prefix)
            print(f'All songs have been renamed with {prefix}')
            sleep(1)
        else:
            clear()
            for song in songs:
                for i in self.prefixes:
                    print(i)
                print(f"\n{song.path.name[:-4]}")
                prefix = ask_str("Enter your desired prefix: ")
                song.addprefix(prefix)
                clear()
            print("No song remaining.")
            sleep(2)
                
        
    def new_files_playlist(self):
        clear()
        choice_rename_ta = input_yn('Do you want to rename songs as "title - artist" ? (y/n)" ')
        
        clear()
        print("Playlist(s) to process:")
        for folder in os.scandir(self.temp_dir):
            path_to_folder = Path(folder)
            print(folder.name)

        print(f"\nPreview - Songs under {folder.name} folder will be renamed as:")
        for f in os.listdir(path_to_folder):
            example_path = os.path.join(path_to_folder, f)
            example = Song(example_path)
            example.remove_watermark()
            if choice_rename_ta == "y":
                print(f"{folder.name}-{example.get_field("title")} - {example.get_field("artist")}")
            else:
                print(f"{folder.name}-{example.path.name}")
            break
        input_yn("\nAre you ok with this ? (y/n)")

        clear()

        for folder in os.scandir(self.temp_dir):
            print("gay")

        
        
        

    def copy_to_allcur(self):
        print("later")

    def copy_to_usb(self):
        print("later")

    def edit_metadata(self):
        print("later")

    def add_from_albums(self):
        print("later")

    def fix_covers(self):
        print("later")



        

song1 = Song("F:\\Mon dossier\\Random\\Musiques\\USB6\\Temp\\Sur la tête de ma mère - L'Algérino.mp3")
song2 = Song("F:\\Mon dossier\\Random\\Musiques\\USB6\\Temp\\FR-chisa - psycho w∕ miaouzzz.mp3")
song3 = Song("F:\\Mon dossier\\Random\\Musiques\\USB6\\Temp\\seum - Chisa.mp3")
song4 = Song ("F:\\Mon dossier\\Random\\Musiques\\USB6\\Temp\\SpotiDownloader.com - rather be - Chisa.mp3")

MusicEditor().run()