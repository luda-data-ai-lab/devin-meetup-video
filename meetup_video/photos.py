"""Rebuild a photo project's timeline from local originals."""
import json
import logging
from datetime import datetime
from hashlib import sha256
from pathlib import Path

from PIL import ExifTags, Image

from . import config

PHOTO_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def capture_time(path):
    with Image.open(path) as image:
        image.load()
        exif = image.getexif()
        shot = exif.get_ifd(ExifTags.IFD.Exif)
        for tag in (ExifTags.Base.DateTimeOriginal, ExifTags.Base.DateTimeDigitized):
            for value in (shot.get(tag), exif.get(tag)):
                if isinstance(value, str):
                    try:
                        return datetime.strptime(value.strip(" \0"), "%Y:%m:%d %H:%M:%S")
                    except ValueError:
                        continue
    return None


def rebuild(directory, project, *, root=config.ROOT):
    data = json.loads(project.read_text(encoding="utf-8"))
    parsed = config.parse(data, base_dir=root)
    existing = {parsed.path(s["image"]).resolve(): s for s in data["scenes"] if s.get("type") == "photo"}
    entries = []
    for path in directory.iterdir():
        if path.suffix.lower() in PHOTO_EXT and path.is_file():
            try:
                timestamp = capture_time(path)
            except (OSError, Image.DecompressionBombError) as ex:
                if path.resolve() not in existing:
                    logging.getLogger(__name__).warning("Skipping unreadable photo %s: %s", path, ex)
                    continue
                logging.getLogger(__name__).warning("Keeping previously imported unreadable photo %s: %s", path, ex)
                timestamp = None
            entries.append((timestamp is None, timestamp or datetime.max, path.name.casefold(), path.name, path))
    if not entries:
        raise config.ConfigError(f"no JPG, PNG or WebP photos could be imported from {directory}")

    timeline = [s for s in data["scenes"] if s.get("type") != "photo"]
    insert_at = next((i for i, s in enumerate(timeline) if s.get("type") == "ending"), len(timeline))
    photos = []
    used_ids = {s["id"] for s in data["scenes"]}
    for i, (*_, path) in enumerate(sorted(entries)):
        path = path.resolve()
        image = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
        if path in existing:
            photos.append({**existing[path], "image": image})
            continue
        motion_in = i % 2 == 0
        photo_id = "photo-" + sha256(image.encode("utf-8")).hexdigest()[:12]
        while photo_id in used_ids:
            photo_id += "-new"
        used_ids.add(photo_id)
        photos.append({"id": photo_id, "type": "photo", "image": image, "duration": 3,
                       "zoom": [1, 1.06] if motion_in else [1.06, 1], "pan": 1 if motion_in else -1})

    timeline[insert_at:insert_at] = photos
    data["scenes"] = timeline
    config.parse(data, base_dir=root)
    tmp = project.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(project)
    return len(photos)
