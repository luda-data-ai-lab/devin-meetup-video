import json
import shutil

import pytest
from PIL import Image, ImageDraw

from meetup_video import config
from meetup_video.cli import main
from meetup_video.photos import rebuild
from meetup_video.render import Renderer


def truncate_jpeg(path):
    Image.new("RGB", (256, 256), "red").save(path)
    data = path.read_bytes()
    path.write_bytes(data[:len(data) * 2 // 3])
    with Image.open(path) as header:
        assert header.size == (256, 256)
        with pytest.raises(OSError, match="truncated"):
            header.load()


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


def test_import_skips_and_reports_truncated_photo(tmp_path, caplog):
    folder = tmp_path / "photos"
    folder.mkdir()
    project = tmp_path / "project.json"
    shutil.copyfile(config.DEFAULT_CONFIG.with_name("meetup-photos.json"), project)
    good = folder / "good.png"
    Image.new("RGB", (160, 90), "blue").save(good)
    broken = folder / "truncated.jpg"
    truncate_jpeg(broken)

    assert rebuild(folder, project, root=tmp_path) == 1
    assert f"Skipping unreadable photo {broken}:" in caplog.text
    scenes = json.loads(project.read_text(encoding="utf-8"))["scenes"]
    assert [s["image"] for s in scenes if s["type"] == "photo"] == ["photos/good.png"]

    unchanged = project.read_bytes()
    good.unlink()
    with pytest.raises(config.ConfigError, match="no JPG, PNG or WebP photos could be imported"):
        rebuild(folder, project, root=tmp_path)
    assert project.read_bytes() == unchanged


def test_reimport_keeps_edits_when_an_existing_photo_becomes_unreadable(tmp_path, caplog):
    folder = tmp_path / "photos"
    folder.mkdir()
    project = tmp_path / "project.json"
    shutil.copyfile(config.DEFAULT_CONFIG.with_name("meetup-photos.json"), project)
    original = folder / "existing.jpg"
    Image.new("RGB", (160, 90), "blue").save(original)
    original_bytes = original.read_bytes()
    assert rebuild(folder, project, root=tmp_path) == 1
    data = json.loads(project.read_text(encoding="utf-8"))
    edited = data["scenes"][1]
    edited.update(caption_ko="서울", caption_en="Seoul", duration=5)
    project.write_text(json.dumps(data), encoding="utf-8")

    truncate_jpeg(original)
    Image.new("RGB", (160, 90), "green").save(folder / "new.jpg")
    assert rebuild(folder, project, root=tmp_path) == 2
    assert f"Keeping previously imported unreadable photo {original}:" in caplog.text
    assert json.loads(project.read_text(encoding="utf-8"))["scenes"][1] == edited

    original.write_bytes(original_bytes)
    assert rebuild(folder, project, root=tmp_path) == 2
    assert json.loads(project.read_text(encoding="utf-8"))["scenes"][1] == edited


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_failed_photo_rerender_leaves_the_previous_video_intact(tmp_path):
    image = tmp_path / "source.jpg"
    Image.new("RGB", (160, 90), "blue").save(image)
    scenes = [{"type": "photo", "id": "valid", "image": image.name, "duration": 1}]
    data = {"video": {"width": 160, "height": 90, "fps": 5}, "scenes": scenes}
    out = tmp_path / "slideshow.mp4"
    Renderer(config.parse(data, base_dir=tmp_path)).render(out)
    original = out.read_bytes()
    assert b"ftyp" in original[:16]
    broken = tmp_path / "bad.jpg"
    truncate_jpeg(broken)
    scenes.append({"type": "photo", "id": "broken", "image": broken.name, "duration": 1})

    progress = []
    with pytest.raises(OSError, match="truncated"):
        Renderer(config.parse(data, base_dir=tmp_path)).render(out, progress=lambda f, n: progress.append(f))
    assert progress == [0]
    assert out.read_bytes() == original
    assert {p.name for p in tmp_path.iterdir()} == {"source.jpg", "bad.jpg", "slideshow.mp4"}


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


def test_photo_transitions_keep_only_the_latest_previous_frame(tmp_path):
    colors = [(i * 25, 0, 255 - i * 25) for i in range(10)]
    scenes = []
    for i, color in enumerate(colors):
        image = tmp_path / f"photo-{i}.png"
        Image.new("RGB", (32, 18), color).save(image)
        scenes.append({"type": "photo", "id": image.stem, "image": image.name, "duration": 1})
    cfg = config.parse({"video": {"width": 32, "height": 18, "transition_sec": 0.25}, "scenes": scenes},
                       base_dir=tmp_path)
    renderer = Renderer(cfg)

    for i in range(1, len(scenes)):
        assert renderer.frame_at(i).getpixel((16, 9)) == colors[i - 1]
        assert list(renderer._last) == [i - 1]
        assert renderer.frame_at(i + 0.125).getpixel((16, 9)) == tuple(
            (left + right) // 2 for left, right in zip(colors[i - 1], colors[i]))
        assert renderer.frame_at(i + 0.25).getpixel((16, 9)) == colors[i]
    assert renderer.frame_at(2).getpixel((16, 9)) == colors[1]
    assert list(renderer._last) == [1]
