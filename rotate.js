(() => {
  const footer = document.querySelector('footer');
  if (location.protocol === 'https:') {
    const nav = performance.getEntriesByType?.('navigation')[0];
    document.getElementById('transport').textContent =
      ' | ' + (nav?.nextHopProtocol === 'h3' ? 'HTTP/3/QUIC' : 'HTTPS') + ' Secured';
  }
  if (!footer.dataset.photos) return;
  const photos = JSON.parse(footer.dataset.photos);
  const frames = document.querySelectorAll('a.picture');
  function rotate() {
    let start = Math.floor(Math.random() * photos.length);
    try {
      const saved = Number(sessionStorage.getItem('photoIndex'));
      start = Number.isSafeInteger(saved) && saved >= 0 ? saved % photos.length : 0;
      sessionStorage.setItem('photoIndex', (start + 5) % photos.length);
    } catch {} // Random selection when browser storage is disabled.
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
