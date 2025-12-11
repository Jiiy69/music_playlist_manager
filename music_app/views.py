from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count
from .models import Song, Playlist, ListeningHistory
from .forms import SongForm, PlaylistForm, RegisterForm
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import user_passes_test

def index(request):
    query = request.GET.get('q', '')
    if query:
        songs = Song.objects.filter(title__icontains=query) | Song.objects.filter(artist__icontains=query)
    else:
        songs = Song.objects.order_by('-created_at')[:50]

    most_played = (
        ListeningHistory.objects.values('song')
        .annotate(plays=Count('song'))
        .order_by('-plays')[:5]
    )
    most_played_ids = [item['song'] for item in most_played]
    most_played_songs = Song.objects.filter(id__in=most_played_ids)
    recently_added = Song.objects.order_by('-created_at')[:10]

    context = {
        'songs': songs,
        'most_played_songs': most_played_songs,
        'recently_added': recently_added,
        'query': query,
    }
    return render(request, 'music_app/index.html', context)

@login_required
def song_upload(request):
    if request.method == 'POST':
        form = SongForm(request.POST, request.FILES)
        if form.is_valid():
            song = form.save()
            messages.success(request, 'Song uploaded successfully.')
            return redirect('music_app:song_detail', pk=song.pk)
    else:
        form = SongForm()
    return render(request, 'music_app/song_upload.html', {'form': form})

def song_detail(request, pk):
    song = get_object_or_404(Song, pk=pk)
    is_fav = False
    if request.user.is_authenticated:
        is_fav = song in request.user.profile.favorites.all()
    # Include playlists owned by the current user so they can add this song to one.
    user_playlists = None
    if request.user.is_authenticated:
        user_playlists = Playlist.objects.filter(owner=request.user)
    return render(request, 'music_app/song_detail.html', {'song': song, 'is_fav': is_fav, 'user_playlists': user_playlists})

@login_required
def play_song(request, pk):
    song = get_object_or_404(Song, pk=pk)
    lh, created = ListeningHistory.objects.get_or_create(user=request.user, song=song)
    if not created:
        lh.play_count += 1
        lh.played_at = timezone.now()
        lh.save()
    data = {
        'id': song.id,
        'title': song.title,
        'artist': song.artist,
        'audio_url': song.audio_file.url if song.audio_file else '',
        'youtube_url': song.youtube_url,
        'cover_url': song.cover_image.url if song.cover_image else '',
        'lyrics': song.lyrics,
    }
    return JsonResponse(data)

@login_required
def toggle_favorite(request, song_id):
    song = get_object_or_404(Song, pk=song_id)
    profile = request.user.profile
    if song in profile.favorites.all():
        profile.favorites.remove(song)
        action = 'removed'
    else:
        profile.favorites.add(song)
        action = 'added'
    return JsonResponse({'status': 'ok', 'action': action})

@login_required
def create_playlist(request):
    if request.method == 'POST':
        form = PlaylistForm(request.POST)
        if form.is_valid():
            playlist = form.save(commit=False)
            playlist.owner = request.user
            playlist.save()
            messages.success(request, 'Playlist created')
            return redirect('music_app:playlist_detail', pk=playlist.pk)
    else:
        form = PlaylistForm()
    return render(request, 'music_app/create_playlist.html', {'form': form})

@login_required
def playlist_detail(request, pk):
    playlist = get_object_or_404(Playlist, pk=pk)
    return render(request, 'music_app/playlist_detail.html', {'playlist': playlist})

@login_required
def add_song_to_playlist(request, pk, song_id):
    playlist = get_object_or_404(Playlist, pk=pk, owner=request.user)
    song = get_object_or_404(Song, pk=song_id)
    playlist.songs.add(song)
    messages.success(request, f'Added {song.title} to {playlist.name}')
    return redirect('music_app:playlist_detail', pk=pk)


@login_required
def add_song_to_playlist_post(request):
    if request.method == 'POST':
        playlist_id = request.POST.get('playlist_id')
        song_id = request.POST.get('song_id')
        if not playlist_id or not song_id:
            messages.error(request, 'Missing playlist or song selection.')
            return redirect('music_app:index')
        playlist = get_object_or_404(Playlist, pk=playlist_id, owner=request.user)
        song = get_object_or_404(Song, pk=song_id)
        playlist.songs.add(song)
        messages.success(request, f'Added {song.title} to {playlist.name}')
        return redirect('music_app:song_detail', pk=song.pk)
    return redirect('music_app:index')


@login_required
def delete_playlist(request, pk):
    playlist = get_object_or_404(Playlist, pk=pk, owner=request.user)
    if request.method == 'POST':
        playlist.delete()
        messages.success(request, 'Playlist deleted.')
        return redirect('music_app:playlist_list')
    # If not POST, just redirect back to playlist detail.
    return redirect('music_app:playlist_detail', pk=pk)

@login_required
def playlist_list(request):
    # Show all playlists so users can browse public playlists.
    # Previously this returned only playlists owned by the logged-in user.
    playlists = Playlist.objects.all()
    return render(request, 'music_app/playlist_list.html', {'playlists': playlists})

@login_required
def favorites_view(request):
    favs = request.user.profile.favorites.all()
    return render(request, 'music_app/favorites.html', {'favorites': favs})

@login_required
def stats_view(request):
    top = (
        ListeningHistory.objects.values('song__title')
        .annotate(plays=Count('song'))
        .order_by('-plays')[:10]
    )
    genres = Song.objects.values('genre').annotate(count=Count('id')).order_by('-count')
    context = {
        'top_songs': list(top),
        'genres': list(genres),
    }
    return render(request, 'music_app/stats.html', context)

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful.')
            return redirect('music_app:index')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def delete_song(request, pk):
    song = get_object_or_404(Song, pk=pk)
    # Only allow staff or superusers to delete songs
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, 'You do not have permission to delete this song.')
        return redirect('music_app:song_detail', pk=pk)

    if request.method == 'POST':
        song.delete()
        messages.success(request, 'Song deleted successfully.')
        return redirect('music_app:index')

    # If not POST, redirect back to song detail
    return redirect('music_app:song_detail', pk=pk)
