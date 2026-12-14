
class Playlist:
    def __init__(self, songs):
        self.songs = songs

    def __len__(self):
        return len(self.songs)

    def __iter__(self):
        return iter(self.songs)

    def __contains__(self, song):
        return song in self.songs


playlist = Playlist([
    "Perfect",
    "Believer",
    "Shape of You",
    "Memories"
])

print("Total Songs:", len(playlist))

print("\nPlaylist Songs:")
for song in playlist:
    print(song)

print("\nChecking Songs:")
print("Believer" in playlist)
print("Despacito" in playlist)
