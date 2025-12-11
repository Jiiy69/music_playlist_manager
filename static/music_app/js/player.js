// Simple player controller
$(document).ready(function() {
  $(document).on('click', '#play-btn', function() {
    const songId = $(this).data('song-id');
    fetch(`/play/${songId}/`)
      .then(res => res.json())
      .then(data => {
        if (data.audio_url) {
          const audioHtml = `<audio controls autoplay src="${data.audio_url}"></audio>`;
          $('#player-area').html(audioHtml);
        } else if (data.youtube_url) {
          const idMatch = data.youtube_url.match(/v=([\w-]+)/) || data.youtube_url.match(/youtu\.be\/([\w-]+)/);
          const id = idMatch ? idMatch[1] : '';
          if (id) {
            const origin = encodeURIComponent(window.location.origin);
            const iframe = `<iframe width="560" height="315" src="https://www.youtube.com/embed/${id}?autoplay=1&enablejsapi=1&origin=${origin}" frameborder="0" allow="autoplay; encrypted-media" allowfullscreen></iframe>`;
            const fallback = `<p><a href="https://www.youtube.com/watch?v=${id}" target="_blank" rel="noopener noreferrer">Open on YouTube</a></p>`;
            $('#player-area').html(iframe + fallback);
          } else {
            // If we can't extract an ID, provide a direct link
            $('#player-area').html(`<p><a href="${data.youtube_url}" target="_blank" rel="noopener noreferrer">Open on YouTube</a></p>`);
          }
        }
        if (data.lyrics) {
          $('#player-area').append(`<div class="mt-3"><h5>Lyrics</h5><pre>${data.lyrics}</pre></div>`);
        }
      })
      .catch(err => console.error(err));
  });

  $(document).on('click', '#fav-btn', function() {
    const songId = $(this).data('song-id');
    fetch(`/favorite/${songId}/`, { method: 'POST', headers: { 'X-CSRFToken': getCookie('csrftoken') }})
      .then(res => res.json())
      .then(data => {
        if (data.action === 'added') { $('#fav-btn').text('Unfavorite'); }
        else { $('#fav-btn').text('Favorite'); }
      });
  });
});

function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}
