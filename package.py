"""Build a static nginx release from the checked public folder only."""
import gzip, hashlib, io, subprocess, sys, tarfile
from pathlib import Path

if not __debug__:
    raise SystemExit("Run with Python assertions enabled")

root = Path('phronema')
subprocess.run([sys.executable, 'check.py'], check=True)
files = {}
saved = 0
for path in sorted(root.rglob('*')):
    assert not path.is_symlink() and not path.name.startswith('.'), path
    if path.is_dir():
        continue
    assert path.is_file() and path.suffix in '.html .xml .css .svg .ico .png .gif .webp .asc .woff2'.split(), path
    data = path.read_bytes()
    files[str(path)] = data
    compressed = gzip.compress(data, compresslevel=9, mtime=0)
    if len(data) - len(compressed) >= 32:
        files[str(path)+'.gz'] = compressed
        saved += len(data) - len(compressed)
out = Path('phronema.tar.gz')
with out.open('wb') as stream, gzip.GzipFile(filename='',fileobj=stream,mode='wb',mtime=0) as gz, tarfile.open(fileobj=gz,mode='w') as archive:
    for name, data in files.items():
        entry = tarfile.TarInfo(name)
        entry.size = len(data)
        entry.mode = 0o644
        archive.addfile(entry,io.BytesIO(data))
with tarfile.open(out) as archive:
    assert archive.getnames() == list(files)
    for entry in archive:
        assert entry.isfile()
        data = archive.extractfile(entry).read()
        assert data == files[entry.name]
        if entry.name.endswith('.gz'):
            assert gzip.decompress(data) == files[entry.name[:-3]]
Path(str(out)+'.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n')
n = sum(k.endswith('.gz') for k in files)
print(len(files)-n, 'files checked,', n, 'gzip variants,', saved, 'bytes saved across unique files')
