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
 
 
 
def clear():
    """Clear the terminal and print the title again."""
    os.system("cls" if os.name == "nt" else "clear")
    print(TITLE)

def ask_int(prompt):
    """Ask until the user types a whole number, then return it."""
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a valid integer.")

def ask_str(prompt):
    """Ask the user for some text and return it."""
    while True:
        try:
            return input(prompt)
        except ValueError:
            print("Please enter a valid string")

def input_yn(input=None):
    """Print an optional message, then return one key press in lowercase (no Enter needed)."""
    if input != None: 
        print(input)
    return msvcrt.getwch().lower()

def getmp3s(folder):
    """Return the files of a folder that have an extension, sorted by name."""
    return sorted(path for path in Path(folder).iterdir() if path.is_file() and path.suffix)

def print_songs_range(list, range):
        """Print the numbered items from range[0] to range[1]. Items only need a .name (Song, folder...)."""
        for index, item in enumerate(list, start=1):
            if range[0] <= index <= range[1]:
                print(f"{index}. {item.name}")

def page_parsing(songs):
        """Browse a list 30 items at a time. Return the selected [start, end] range, or None on exit."""
        range = [0, 30]
        while True:
            clear()
            print_songs_range(songs, range)
            key = input_yn("\na: previous page    z: select this page    e: next page    r: exit")

            if key == "a":
                # Never go before the first page
                if range[0] <= 30:
                    range = [0, 30]
                else:
                    range = [x - 30 for x in range]

            if key == "e":
                # Near the end: show the last 30 items
                if range[1] >= len(songs) - 30:
                    range = [len(songs) - 30, len(songs)]
                else:
                    range = [x + 30 for x in range]

            if key == "z":
                return range

            if key == "r":
                return



class Song:
    """One MP3 file: its path, its metadata, and everything you can do to it."""
    def __init__(self, path):
        self.path = Path(path)
        self._metadata = None

    @property
    def name(self):
        """Filename with its extension."""
        return self.path.name

    @property
    def song_path(self):
        return self.path

    @property
    def metadata(self):
        """ID3 tags of the file, read from disk only the first time they are needed."""
        if self._metadata is None:
            self._metadata = EasyID3(self.path)
            if "date" in self._metadata:
                del self._metadata["date"]
        return self._metadata


    def get_field(self, field):
        """Return a tag as text, or "" if it is missing. Only keeps what comes before a "/" (ex: "3/12" -> "3")."""
        self.metadata
        if field not in METADATA_FIELDS:
            raise ValueError("Field not in expected fields")
        if field not in self._metadata:
            return ""
        return self._metadata[field][0].split("/")[0]


    def set(self, **fields):
        """Change one or more tags and save the file (ex: song.set(title="...", artist="..."))."""
        self.metadata
        for field, value in fields.items():
            self._metadata[field] = [value]
        self._metadata.save()


    @staticmethod
    def safe_filename(name):
        """Remove the characters Windows forbids in filenames."""
        for char in FORBIDDEN:
            name = name.replace(char, "")
        return name


    def rename(self, newname):
        """Rename the file in its folder, adding the extension if needed."""
        self.metadata
        if newname[-4:] != ".mp3":
            newname += self.path.suffix
        new_path = self.path.with_name(self.safe_filename(newname))
        if new_path.exists():
            raise FileExistsError
        self.path.rename(new_path)
        self.path = new_path
        self._metadata = None

    def askrename(self):
        """Copy the current filename to the clipboard, then ask for a new one."""
        pyperclip.copy(self.name)
        print(f"Current filename: {self.name}")
        newname = input("New filename: ")
        self.rename(newname)

    def rename_ta(self):
        """Rename the file as "title - artist"."""
        self.metadata
        newname = self.safe_filename(f"{self.get_field("title")} - {self.get_field("artist")}")
        self.rename(newname)


    def addprefix(self, prefix):
        """Add "prefix-" before the filename, replacing the existing one. An empty prefix only removes it."""
        newname = self.name
        # Look for already existing prefix (1 to 3 characters)
        for i in range(1, 4):
            if self.name[i] == "-" and self.name[i-1] != " ":
                newname = self.name[i+1:]
                break
        if prefix != "":
            newname = f"{prefix}-{newname}"
        if newname != self.name:
            self.rename(newname)

    def askprefix(self):
        """Ask for a prefix, then add it."""
        prefix = input(f"Enter your desired prefix for {self.name}: ")
        self.addprefix(prefix)
        

    def albumprefix(self):
        """Add an album prefix: X-<artist initials>-<album initials>-<tracknumber>."""
        prefix = "X-"
        # [1:3] keep the first letter of each word for artist and album
        for field in METADATA_FIELDS[1:3]:
            for i in self.get_field(field).split():
                prefix += i[0].upper()
            prefix += "-"
        prefix += self.get_field("tracknumber").split("/")[0]
        self.addprefix(prefix)


    def make_live(self, artist, city, year):
        """Fill in the tags of a live concert, and rename the file as "L-artist - city year"."""
        title = f"{artist} - {city} {year}"
        self.set(title=title, artist=artist, album="Live Concert")
        self.rename(title)
        self.addprefix("L")

    def ask_live(self):
        """Ask for the details of a live concert, then apply them."""
        artist = input("Enter the name of the artist: ")
        city = input("Enter the name of the city: ")
        year = int(input("Enter the year: "))
        self.make_live(artist=artist, city=city, year=year)


    def remove_watermark(self):
        """Remove the downloader's watermark, then a 1 or 2 character prefix (ex: "C-")."""
        for watermark in WATERMARKS:
            if self.name[:len(watermark)] in WATERMARKS:
                newname = self.name[len(watermark):]
                self.rename(newname)
        # Already existing prefix
        for i in range(1, 3):
            if self.name[i] == "-":
                self.rename(self.name[i+1:])


    def copy_to(self, folder):
        """Copy the file into a folder and return the copy as a new Song."""
        new_path = shutil.copy2(self.path, folder)
        print(f"[COPIED] {self.path.name}")
        return Song(new_path)

    def move_to(self, folder):
        """Move the file into a folder. This Song then points to the new location."""
        self.path = Path(shutil.move(self.path, folder))
        self._metadata = None
        print(f"[MOVED] {self.path.name}")
 

    def fix_cover(self):
        """Extract the cover with ffmpeg, then embed it again. The audio is not re-encoded."""
        # Temporary files, created next to the song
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
                print(f"[SKIP] {self.name}: No cover or extraction failed")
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

            # Embed failed: delete the temporary files and keep the original song
            if embed.returncode != 0:
                print(f"[ERROR] {self.name}: embed failed")
                temp_path.unlink(missing_ok=True)
                cover_path.unlink(missing_ok=True)
                return

            # Replace the original song with the fixed one
            os.replace(temp_path, self.path)
            os.remove(cover_path)

            print(f"[SUCCESS] {self.name}: Resized cover")
        
        except Exception as e:
            print(f"[ERROR] {self.name}: {e}")




class MusicEditor:
    def __init__(self, config_path=HERE / "config.json"):
        config = json.loads(Path(config_path).read_text(encoding="utf-8"))
        self.all_dir = Path(config["all_dir"])
        self.current_dir = Path(config["current_dir"])
        self.temp_dir = Path(config["temp_dir"])
        self.usb_dir = Path(config["usb_dir"])
        self.albums_dir = Path(config["albums_dir"])
        self.prefixes = config["prefixes"]
        self.music_dirs = [self.all_dir, self.current_dir, self.temp_dir]

        # Main menu
        self.actions = {
            "New Files": self.new_files,
            "New Files (playlist mode)": self.new_files_playlist,
            "Copy to All & Current": self.copy_to_allcur,
            "Copy to USB": self.copy_to_usb,
            "Edit Metadata": self.edit_metadata,
            "Add songs from Albums": self.add_from_albums,
            "Fix covers": self.fix_covers
        }

        # Extra choices of Edit Metadata
        self.edit_metadata_actions = {
            "Add prefix": Song.askprefix,
            "Rename file": Song.askrename,
            "Rename file as: title - artist": Song.rename_ta,
            "Rename file as: live concert": Song.ask_live,
        }

    @staticmethod
    def get_songs(dir):
        """Return the files of a folder as a list of Songs."""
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
        """Show the main menu and run the chosen action, until the user leaves."""
        while True:
            clear()
            print("What do you want to do ?\n")
            actions = list(self.actions)
            for i, action in enumerate(actions, start=1):
                print(f"{i}. {action}")
            print(f"{len(actions) + 1}. Back")
            while True:
                choice = int(input_yn("\nEnter your choice: "))
                if choice == len(actions) + 1:
                    return
                if 1 <= choice <= len(actions):
                    break
                print("Invalid choice.")
            self.actions[actions[choice - 1]]() # () are to execute the method stored in the dict


    def new_files(self):
        """Rename the songs in Temp and give them a prefix, the same for all or one by one."""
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
        """Process Temp when it contains one folder per playlist: each folder's name becomes the prefix."""
        clear()
        choice_rename_ta = input_yn('Do you want to rename songs as "title - artist" ? (y/n)" ')
        
        clear()
        print("Playlist(s) to process:")
        # List the playlists. After the loop, the preview uses the last folder
        for folder in os.scandir(self.temp_dir):
            path_to_folder = Path(folder)
            print(folder.name)

        print(f"\nPreview - Songs under {folder.name} folder will be renamed as:")
        # Preview the first song only (its watermark is really removed)
        for f in os.listdir(path_to_folder):
            example_path = os.path.join(path_to_folder, f)
            example = Song(example_path)
            example.remove_watermark()
            if choice_rename_ta == "y":
                print(f"{folder.name}-{example.get_field("title")} - {example.get_field("artist")}")
            else:
                print(f"{folder.name}-{example.path.name}")
            sleep(4)
            break

        # Actually ename every song, then move it out of its playlist folder into Temp
        for folder in os.scandir(self.temp_dir):
            prefix = folder.name
            path_to_folder = Path(folder)
            for s in os.scandir(path_to_folder):
                song = Song(s)
                song.remove_watermark()
                if choice_rename_ta == "y":
                    song.rename_ta()
                song.addprefix(prefix)
                song.path = Path(shutil.move(song.path, self.temp_dir))

        print("All songs have been renamed and moved to Temp")
        sleep(2)
        

    def copy_to_allcur(self):
        """Copy the songs from Temp to All and Current, then offer to delete them from Temp."""
        clear()
        songs = self.temp_songs
        if not songs:
            print("No songs in Temp.")
            sleep(2)
            return

        for song in songs:
            shutil.copy2(song.path, self.all_dir)
            shutil.copy2(song.path, self.current_dir)
            print(f"[COPIED] {song.path.name}")
        print(f"\n{len(songs)} song(s) copied to All & Current")

        if input_yn("\nDo you want to delete them from Temp ? (y/n)") == "y":
            for song in songs:
                song.path.unlink()
            print("Temp has been emptied.")
        sleep(2)
    
    
    def copy_to_cur(self):
        """Copy the songs from Temp to Current only (not in the menu)."""
        clear()
        songs = self.temp_songs
        if not songs:
            print("No songs in Temp.")
            sleep(2)
            return

        for song in songs:
            shutil.copy2(song.path, self.current_dir)
            print(f"[COPIED] {song.path.name}")
        print(f"\n{len(songs)} song(s) copied to All & Current")


    def copy_to_usb(self):
        """Copy the songs from Current that are not on the USB stick yet."""
        clear()
        if not self.usb_dir.exists():
            print(f"USB not found: {self.usb_dir}")
            sleep(2)
            return

        copied = 0
        for song in self.current_songs:
            if (self.usb_dir / song.path.name).exists():
                continue
            shutil.copy2(song.path, self.usb_dir)
            print(f"[COPIED] {song.path.name}")
            copied += 1
        print(f"\n{copied} new song(s) copied to USB")
        sleep(2)


    def edit_metadata(self):
        """Pick a folder, a page, then a song, and edit its tags or filename."""
        while True:
            clear()
            # 1. Choose a folder
            for index, dir in enumerate(self.music_dirs, start=1):
                print(f"{index}. {dir.name}")
            print("0. Back")
            dir_choice = int(input_yn("\nEnter your choice: "))
            if dir_choice == 0:
                break
            dir = self.music_dirs[dir_choice - 1]
            songs = []
            for s in os.scandir(dir):
                s = Song(s)
                songs.append(s)

            # 2. Choose a page of songs
            range = page_parsing(songs)
            if range is None:
                return

            while True:
                clear()
                # 3. Choose a song
                print_songs_range(songs, range)
                print("0. Back")
                song_choice = ask_int("\nEnter your choice: ") - 1
                if song_choice == -1:
                    break
                current_song = songs[song_choice]

                while True:
                    clear()
                    # 4. Choose what to edit: tags first, then the extra actions
                    print("What metadata do you want to edit ?\n")

                    print(current_song.path.name)
                    for index, field in enumerate(METADATA_FIELDS, start=1):
                        print(f"{index}. {field}: {current_song.get_field(field)}")
                    print()
                    for index, action in enumerate(self.edit_metadata_actions, start=index + 1):
                        print(f"{index}. {action}")
                    print(f"0. Back")

                    action_choice = int(input_yn("\nEnter your choice: ")) - 1

                    if action_choice == -1:
                        break

                    elif 0 <= action_choice < len(METADATA_FIELDS):
                        clear()
                        field = METADATA_FIELDS[action_choice]
                        print(f"Current {field}: {current_song.get_field(field)}")
                        pyperclip.copy(current_song.get_field(field))
                        # field is a variable, so ** turns {field: value} into field=value
                        current_song.set(**{field: input(f"New {field}: ")})

                    elif len(METADATA_FIELDS) <= action_choice <= len(METADATA_FIELDS) + len(self.edit_metadata_actions):
                        clear()
                        # Find the chosen Song method and run it on current_song
                        action = list(self.edit_metadata_actions.values())[action_choice - len(METADATA_FIELDS)](current_song)

                    else:
                        print(action_choice)
                        raise ValueError("Value out of range")


    def add_from_albums(self):
        """Pick an album, then copy the chosen songs to Current with an album prefix."""
        while True:
            clear()
            # 1. Choose a page of albums
            albums = []
            for album in os.scandir(self.albums_dir):
                if album.is_dir():
                    albums.append(album)

            range = page_parsing(albums)
            if range is None:
                return

            while True:
                clear()
                # 2. Choose an album
                print_songs_range(albums, range)
                print("0. Back")
                album_choice = ask_int("\nEnter your choice: ") - 1
                if album_choice == -1:
                    break
                current_album = albums[album_choice]
                # Dict of tracknumber -> Song, sorted by tracknumber
                current_album_songs = {}

                for song in os.scandir(current_album):
                    song = Song(song)
                    current_album_songs[int(song.get_field("tracknumber"))] = song
                current_album_songs = dict(sorted(current_album_songs.items()))

                while True:
                    clear()
                    # 3. Choose the songs
                    for tracknumber, song in current_album_songs.items():
                        print(f"{tracknumber}. {song.name}")
                    print("0. Back")

                    tracknumbers_to_move = list(map(int, input("\nEnter tracknumbers of songs you want, separated by spaces (ex: 3 7 10 12): ").split()))
                    if tracknumbers_to_move == 0 or tracknumbers_to_move == [0]:
                        break

                    for tracknumber in tracknumbers_to_move:
                        song = current_album_songs[tracknumber]
                        # From here, song is the copy: the original in Albums is not renamed
                        song = song.copy_to(self.current_dir)
                        song.rename_ta()
                        song.albumprefix()

                    


    def fix_covers(self):
        """Fix the cover of every song in the chosen folder."""
        clear()
        while True:
            for index, dir in enumerate(self.music_dirs, start=1):
                print(f"{index}. {dir.name}")
            dir = self.music_dirs[int(input_yn("\nEnter your choice: ")) - 1]
            for s in os.scandir(dir):
                s = Song(s)
                s.fix_cover()
            return


MusicEditor().run()