(() => {
  const footer = document.querySelector('footer');
  const photos = JSON.parse(footer.dataset.photos);
  const frames = document.querySelectorAll('a.picture');
  const badges = document.querySelectorAll('.favorites [data-rotate]');
  function rotate() {
    let start = Math.floor(Math.random() * photos.length);
    try {
      const saved = Number(sessionStorage.getItem('photoIndex'));
      start = Number.isSafeInteger(saved) && saved >= 0 ? saved % photos.length : 0;
      sessionStorage.setItem('photoIndex', (start + 5) % photos.length);
    } catch {} // Random selection when browser storage is disabled.
    badges.forEach((badge, i) => { badge.hidden = i !== start % badges.length; });
    let bytes = Number(footer.dataset.base);
    frames.forEach((frame, i) => {
      const [name, alt, width, height, size] = photos[(start + i) % photos.length];
      const img = frame.querySelector('img');
      const stem = frame.getAttribute('href').split('photos/')[0] + 'photos/' + name;
      frame.href = stem + '.webp';
      frame.dataset.photo = name;
      img.alt = alt;
      img.width = width;
      img.height = height;
      img.src = stem + '-thumb.webp';
      bytes += size;
    });
    footer.querySelector('.weight').textContent = Math.round(bytes / 1000) + 'KB Page';
  }
  rotate();
  addEventListener('pageshow', event => { if (event.persisted) rotate(); });
})();
