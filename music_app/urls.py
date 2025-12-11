from django.urls import path, reverse_lazy
from . import views
from django.contrib.auth import views as auth_views

app_name = 'music_app'

urlpatterns = [
    path('', views.index, name='index'),
    path('songs/upload/', views.song_upload, name='song_upload'),
    path('songs/<int:pk>/', views.song_detail, name='song_detail'),
    path('songs/<int:pk>/delete/', views.delete_song, name='delete_song'),
    path('play/<int:pk>/', views.play_song, name='play_song'),
    path('favorite/<int:song_id>/', views.toggle_favorite, name='toggle_favorite'),

    path('playlists/create/', views.create_playlist, name='create_playlist'),
    path('playlists/<int:pk>/', views.playlist_detail, name='playlist_detail'),
    path('playlists/', views.playlist_list, name='playlist_list'),
    path('playlists/add/', views.add_song_to_playlist_post, name='add_song_to_playlist_post'),
    path('playlists/<int:pk>/delete/', views.delete_playlist, name='delete_playlist'),
    path('playlists/<int:pk>/add/<int:song_id>/', views.add_song_to_playlist, name='add_song_to_playlist'),

    path('favorites/', views.favorites_view, name='favorites'),
    path('stats/', views.stats_view, name='stats'),

    # Auth
    path('accounts/register/', views.register_view, name='register'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    # After logout, redirect users back to the login page
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page=reverse_lazy('music_app:login')), name='logout'),
]
