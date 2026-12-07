"""Copy the project's bundled media files to the configured default storage."""

import os
from pathlib import Path

import django
from django.core.files import File
from django.core.files.storage import default_storage

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djangoprojectalbum.settings')
django.setup()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_MEDIA = PROJECT_ROOT / 'media'


def main():
    uploaded = 0
    already_present = 0

    for source_path in sorted(path for path in SOURCE_MEDIA.rglob('*') if path.is_file()):
        storage_name = source_path.relative_to(SOURCE_MEDIA).as_posix()
        if default_storage.exists(storage_name):
            already_present += 1
            continue
        with source_path.open('rb') as source_file:
            default_storage.save(storage_name, File(source_file))
        uploaded += 1

    print(f'Uploaded {uploaded} files; {already_present} were already present.')


if __name__ == '__main__':
    main()
