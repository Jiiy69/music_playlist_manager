from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Song(models.Model):
    title = models.CharField(max_length=200)
    artist = models.CharField(max_length=200)
    album = models.CharField(max_length=200, blank=True)
    genre = models.CharField(max_length=100, blank=True)
    audio_file = models.FileField(upload_to='songs/', blank=True, null=True)
    youtube_url = models.URLField(blank=True)
    cover_image = models.ImageField(upload_to='covers/', blank=True, null=True)
    lyrics = models.TextField(blank=True)
    duration_seconds = models.PositiveIntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.title} — {self.artist}"

class Playlist(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    songs = models.ManyToManyField(Song, related_name='playlists', blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='playlists')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.name} ({self.owner.username})"
    def total_length(self):
        total = 0
        for s in self.songs.all():
            if s.duration_seconds:
                total += s.duration_seconds
        return total

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    favorites = models.ManyToManyField(Song, blank=True, related_name='favorited_by')
    def __str__(self):
        return f"Profile: {self.user.username}"

class ListeningHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    song = models.ForeignKey(Song, on_delete=models.CASCADE)
    played_at = models.DateTimeField(default=timezone.now)
    play_count = models.PositiveIntegerField(default=1)
    class Meta:
        ordering = ['-played_at']
    def __str__(self):
        return f"{self.user.username} played {self.song.title} at {self.played_at}"
