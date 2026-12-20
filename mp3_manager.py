import json
import os
import shutil
import subprocess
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

def pick(options, label=str, back="Previous Menu"):
    for i, option in enumerate(options, start=1):
        print(option) #à voir après


def getmp3s(folder):
    return sorted(path for path in Path(folder).iterdir() if path.is_file() and path.suffix)



class Song:
# I need to
# get file metadata
# remove watermark
# resize cover
# rename a song
# rename a song as title - artist
# add a prefix to a song
# edit metadata

    def __init__(self, path):
        self.path = Path(path)
        self._metadata = None


    @property
    def metadata(self):
        if self._metadata is None:
            self._metadata = EasyID3(self.path)
            self._metadata = EasyID3(self.path)
            if "date" in self._metadata:
                del self._metadata["date"]
        return self._metadata


    def get(self, field):
        if field not in METADATA_FIELDS:
            raise ValueError("Field not in expected fields")
        return self._metadata[field][0]


    def set(self, field, newvalue):
        self._metadata[field] = [newvalue]
        self._metadata.save()


    @staticmethod
    def safe_filename(name):
        for char in FORBIDDEN:
            name = name.replace(char, "")
        return name.strip()


    def rename(self, newvalue):
        new_path = self.safe_filename(self.path.with_name(newvalue + self.path.suffix))
        self.path.rename(new_path)
        self.path = new_path
        self._metadata = None

    def rename_ta(self):
        new_path = self.path.with_name(self.safe_filename(f"{self._metadata["title"][0]} - {self._metadata["artist"][0]}") + self.path.suffix)
        self.path.rename(new_path)
        self.path = new_path


    def remove_watermark(self):
        for watermark in WATERMARKS:
            if self.path.name[:len(watermark)] in WATERMARKS:
                print("gay")


    def resize_cover(self):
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

        

song1 = Song("F:\\Mon dossier\\Random\\Musiques\\USB6\\Temp\\Sur la tête de ma mère - L'Algérino.mp3")
song2 = Song("F:\\Mon dossier\\Random\\Musiques\\USB6\\Temp\\FR-chisa - psycho w∕ miaouzzz.mp3")
song2.metadata
print(song2._metadata)
print(song2._metadata["title"])
print(song2._metadata["title"][0])
song2.rename_ta()