class FileHandler:
    def __init__(self, songfile, playlistfile):
        self.__songfile = songfile
        self.__playlistfile = playlistfile

    def load_songs(self):
        songs = {}
        with open(self.__songfile, "r") as file:
            for line in file:
                parts = line.strip().split(';')
                name = parts[0]
                artist = parts[1]
                rating = float(parts[2])
                duration = parts[3]
                songs[(name,artist)] = [name, artist, rating, duration]
        return songs

    def save_songs(self, songs_dict):
        with open(self.__songfile, "w") as file:
            for song in songs_dict.values():
                file.write(f"{song.name};{song.artist};{song.rating};{song.convert_duration()}\n")

    def load_playlists(self):
        playlists = {}
        with open(self.__playlistfile, "r") as file:
            for line in file:
                parts = line.strip().split(';')
                name = parts[0]
                duration = parts[1]
                rating = float(parts[2])
                count = parts[3]
                songs_list = parts[4]
                playlists[name] = [name, duration, rating, count, songs_list]
        return playlists

    def save_playlists(self, play_dict):
        with open(self.__playlistfile, "w") as file:
            for playlist in play_dict.values():
                songs_list = "|".join(f"{n},{a}" for n, a in playlist.get_keys())
                file.write(f"{playlist.name};{playlist.duration};{playlist.rating};{playlist.count};{songs_list}\n")

class MusicItem:
    def __init__(self, name, rating=0.0):
        self.name = name
        self.rating = rating 
        self.note = ""

    @property
    def rating(self):
        return self._rating

    @rating.setter
    def rating(self, rating):
        if 0<=rating<=5:
            self._rating = rating
        else:
            raise ValueError("Bad Rating")

    def add_note(self, note):
        self.note = note
            
class Song(MusicItem):
    def __init__(self, name, artist, rating, duration):
        super().__init__(name, rating)
        self.artist = artist
        self.duration = duration

    @property
    def duration(self):
        return self.__duration

    @duration.setter
    def duration(self, duration):
        lst = duration.split(":")
        self.__duration = 60*int(lst[0])+int(lst[1])

    def convert_duration(self):
        sec = self.__duration%60
        minutes = self.__duration//60
        return f"{minutes}:{sec:02d}"

    def __repr__(self):
        return f"Name: {self.name}\nArtist: {self.artist}\nDuration: {self.convert_duration()}\nRating: {self.rating}\n"

class Playlist(MusicItem):
    def __init__(self, name):
        super().__init__(name)
        self.__playlist = {}
        self.duration = 0
        self.count =0
        

    def add_song(self, name, artist, rating, duration):
        if not (name, artist) in self.__playlist:
            new = Song(name, artist, rating, duration)
            self.__playlist[(name,artist)] = new
            self.duration +=new.duration
            self.count +=1
            self.rating = 0
            return True
        else:
            return False

    def delete_song(self, name, artist):
        if not (name, artist) in self.__playlist:
            return False
        else:
            self.duration -=self.__playlist[(name,artist)].duration  
            self.count -=1
            self.__playlist.pop((name, artist))

    def convert_duration(self):
        sec = self.duration%60
        minutes = self.duration//60
        return f"{minutes}:{sec:02d}"
            
    def search_song(self, name, artist):
        if not (name, artist) in self.__playlist:
            return False
        else:
            return self.__playlist[(name, artist)]

    def get_keys(self):
        return list(self.__playlist.keys())

    def rate_playlist(self, rating):
        self.rating = rating
        return True

    def __repr__(self):
        return f"Name: {self.name}\nDuration: {self.convert_duration()}\nRating: {self.rating}\nCount: {self.count}\nSongs:{[song for song in self.get_keys()]}"
       

class MusicLogApplication:
    def __init__(self, songs_file, playlists_file):
        self.filehandler = FileHandler(songs_file, playlists_file)
        self.__song_storage = {}
        self.__playlist_storage = {}
        for key, value in self.filehandler.load_songs().items():
            self.__song_storage[key] = Song(value[0], value[1], value[2], value[3])
        for key, value in self.filehandler.load_playlists().items():
            playlist = Playlist(key)
            songs_list = value[4].split('|')
            new = []
            for song in songs_list:
                parts = tuple(song.split(','))
                new.append(parts)
            for song in new:
                if song in self.__song_storage.keys():
                    s = self.__song_storage[song]
                    playlist.add_song(s.name, s.artist, s.rating, s.convert_duration())
            playlist.rate_playlist(value[2])
            self.__playlist_storage[key] = playlist

    def help(self):
        print("commands: ")
        print("0 exit")
        print("1 add a song")
        print("2 add a playlist")
        print("3 add a song to a playlist")
        print("4 delete a song from a playlist")
        print("5 search for a song")
        print("6 search for a playlist")
        print("7 add a note to a song")
        print("8 add a note to a playlist")

    def exit(self):
        self.filehandler.save_songs(self.__song_storage)
        self.filehandler.save_playlists(self.__playlist_storage)

    def add_song(self):
        name = input("Enter name: ")
        artist = input("Enter artist name: ")
        rating = float(input("Enter rating: "))
        duration = input("Enter duration: ")
        if (name, artist) in self.__song_storage:
            print("Song already exists.")
            return False
        self.__song_storage[(name, artist)] = Song(name, artist, rating, duration)
        return True

    def add_playlist(self):
        name = input("Enter name: ")
        if name in self.__playlist_storage:
            print("Playlist already exists.")
            return False
        self.__playlist_storage[name] = Playlist(name)
        return True

    def add_song_in_playlist(self, playlist_name, name, artist):
        if playlist_name not in self.__playlist_storage:
            return False
        playlist = self.__playlist_storage[playlist_name]
        if (name, artist) not in self.__song_storage:
            return False
        s = self.__song_storage[(name, artist)]
        return playlist.add_song(s.name, s.artist, s.rating, s.convert_duration())

    def del_song_in_playlist(self, playlist_name, name, artist):
        if playlist_name not in self.__playlist_storage:
            return False
        self.__playlist_storage[playlist_name].delete_song(name, artist)
        return True

    def search_song(self, name, artist):
        return self.__song_storage.get((name, artist), False)

    def search_playlist(self, name):
        return self.__playlist_storage.get(name, False)

    def note_song(self, name, artist, note):
        if (name, artist) not in self.__song_storage:
            return False
        self.__song_storage[(name, artist)].add_note(note)
        return True

    def note_playlist(self, playlist_name, note):
        if playlist_name not in self.__playlist_storage:
            return False
        self.__playlist_storage[playlist_name].add_note(note)
        return True

    def execute(self):
        while True:
            self.help()
            command = input("Command: ")
            if command == "0":
                self.exit()
                break
            elif command == "1":
                self.add_song()
            elif command == "2":
                self.add_playlist()
            elif command == "3":
                pname = input("Playlist name: ")
                name = input("Song name: ")
                artist = input("Artist: ")
                self.add_song_in_playlist(pname, name, artist)
            elif command == "4":
                pname = input("Playlist name: ")
                name = input("Song name: ")
                artist = input("Artist: ")
                self.del_song_in_playlist(pname, name, artist)
            elif command == "5":
                name = input("Song name: ")
                artist = input("Artist: ")
                print(self.search_song(name, artist))
            elif command == "6":
                pname = input("Playlist name: ")
                print(self.search_playlist(pname))
            elif command == "7":
                name = input("Song name: ")
                artist = input("Artist: ")
                note = input("Note: ")
                self.note_song(name, artist, note)
            elif command == "8":
                pname = input("Playlist name: ")
                note = input("Note: ")
                self.note_playlist(pname, note)


musiclogapp = MusicLogApplication("songs.csv", "playlists.csv")
musiclogapp.execute()



