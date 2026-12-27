"""Publish identical, downloadable copies of the sketches."""
from pathlib import Path
from shutil import copyfile
root = Path(__file__).resolve().parents[1]
for sketch in (root / 'firmware').glob('*/*.ino'):
    copyfile(sketch, root / 'site' / sketch.name)
