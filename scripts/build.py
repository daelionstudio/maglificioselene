"""Package the static website without build dependencies."""
from pathlib import Path
import shutil
root = Path(__file__).resolve().parents[1]
dest = root / 'dist'
if dest.exists():
    shutil.rmtree(dest)
dest.mkdir()
for pattern in ('*.html', '*.css', '*.js', 'robots.txt', 'sitemap.xml', '.htaccess'):
    for path in root.glob(pattern):
        shutil.copy2(path, dest / path.name)
shutil.copytree(root / 'assets', dest / 'assets', dirs_exist_ok=True)
print('Sito statico pronto in dist/')
