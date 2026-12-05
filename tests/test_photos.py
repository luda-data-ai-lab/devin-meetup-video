import json
import shutil

import pytest
from PIL import Image, ImageDraw

from meetup_video import config
from meetup_video.cli import main
from meetup_video.photos import rebuild
from meetup_video.render import Renderer


def test_import_sorts_by_capture_time_then_filename_and_keeps_edits(tmp_path):
    folder = tmp_path / "assets" / "photos"
    folder.mkdir(parents=True)
    project = tmp_path / "project.json"
    shutil.copyfile(config.DEFAULT_CONFIG.with_name("meetup-photos.json"), project)
    original = json.loads(project.read_text(encoding="utf-8"))
    for name, size, timestamp in (
        ("a-undated.jpg", (160, 90), None),
        ("B-undated.png", (90, 160), None),
        ("Z-earliest.jpg", (90, 160), "2026:12:01 18:00:00"),
        ("a-later.jpg", (160, 90), "2026:12:01 18:10:00"),
    ):
        img = Image.new("RGB", size, "white")
        exif = Image.Exif()
        if timestamp:
            exif[0x8769] = {0x9003: timestamp}
        img.save(folder / name, exif=exif)
    (folder / "skip.txt").touch()

    assert rebuild(folder, project, root=tmp_path) == 4
    data = json.loads(project.read_text(encoding="utf-8"))
    first, *photos, final = data["scenes"]
    assert [first, final] == original["scenes"]
    assert data["ending"] == original["ending"]
    assert data["music"] == original["music"]
    assert [s["image"] for s in photos] == ["assets/photos/" + name for name in (
        "Z-earliest.jpg", "a-later.jpg", "a-undated.jpg", "B-undated.png")]
    assert [s["duration"] for s in photos] == [3] * 4
    assert [s["pan"] for s in photos] == [1, -1, 1, -1]
    assert photos[0]["zoom"] == photos[1]["zoom"][::-1]

    photos[0].update(caption_ko="서울", caption_en="Seoul", duration=5, contain=False)
    data["scenes"][1:5] = photos[::-1]
    project.write_text(json.dumps(data), encoding="utf-8")
    (folder / "a-later.jpg").unlink()
    assert rebuild(folder, project, root=tmp_path) == 3
    assert json.loads(project.read_text(encoding="utf-8"))["scenes"] == [
        first, photos[0], photos[2], photos[3], final]


def test_photos_command_does_not_replace_project_when_folder_is_empty(tmp_path, capsys):
    project = tmp_path / "project.json"
    shutil.copyfile(config.DEFAULT_CONFIG.with_name("meetup-photos.json"), project)
    original = project.read_bytes()
    with pytest.raises(SystemExit) as exc:
        main(["photos", "--dir", str(tmp_path), "--config", str(project)])
    assert exc.value.code == 2
    assert "no JPG, PNG or WebP photos" in capsys.readouterr().err
    assert project.read_bytes() == original


def test_photo_orientation_and_fit_keep_the_top_and_bottom(tmp_path):
    path = tmp_path / "rotated.jpg"
    original = Image.new("RGB", (300, 150), "#24b744")
    draw = ImageDraw.Draw(original)
    draw.rectangle((0, 0, 49, 149), fill="#f2181e")
    draw.rectangle((250, 0, 299, 149), fill="#2828f2")
    exif = Image.Exif()
    exif[274] = 6
    original.save(path, exif=exif)
    scene = {"type": "photo", "id": "photo", "image": path.name, "duration": 1, "zoom": [1, 1]}
    data = {"video": {"width": 160, "height": 90}, "scenes": [scene]}

    fitted = Renderer(config.parse(data, base_dir=tmp_path)).frame_at(0.5)
    r, g, b = fitted.getpixel((80, 5))
    assert r > 200 and g < 60 and b < 60
    r, g, b = fitted.getpixel((80, 85))
    assert b > 200 and r < 70 and g < 70
    assert fitted.getpixel((5, 5))[1] > 150

    scene["contain"] = False
    cropped = Renderer(config.parse(data, base_dir=tmp_path)).frame_at(0.5)
    assert cropped.getpixel((80, 5))[1] > 150
    with pytest.raises(config.ConfigError, match="contain must be true or false"):
        config.parse({"scenes": [{**scene, "contain": "no"}]})
