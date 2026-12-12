from audio_preview.file_scanner import scan_folder


def touch(folder, name):
    path = folder / name
    path.write_bytes(b"")
    return path


def names(paths):
    return [p.name for p in paths]


def test_filters_by_extension(tmp_path):
    for name in ["a.mp3", "b.wav", "c.ogg", "d.txt", "e.flac", "f"]:
        touch(tmp_path, name)
    assert names(scan_folder(tmp_path)) == ["a.mp3", "b.wav", "c.ogg"]


def test_upper_case_extensions(tmp_path):
    for name in ["A.MP3", "B.Wav", "C.OGG"]:
        touch(tmp_path, name)
    assert names(scan_folder(tmp_path)) == ["A.MP3", "B.Wav", "C.OGG"]


def test_ignores_subfolders(tmp_path):
    touch(tmp_path, "top.mp3")
    sub = tmp_path / "sub"
    sub.mkdir()
    touch(sub, "nested.mp3")
    (tmp_path / "folder.mp3").mkdir()
    assert names(scan_folder(tmp_path)) == ["top.mp3"]


def test_sorted_case_insensitively(tmp_path):
    for name in ["beta.mp3", "Alpha.wav", "gamma.ogg", "Delta.mp3"]:
        touch(tmp_path, name)
    assert names(scan_folder(tmp_path)) == [
        "Alpha.wav", "beta.mp3", "Delta.mp3", "gamma.ogg",
    ]


def test_empty_folder(tmp_path):
    assert scan_folder(tmp_path) == []


def test_missing_folder(tmp_path):
    assert scan_folder(tmp_path / "does-not-exist") == []


def test_accepts_string_path(tmp_path):
    touch(tmp_path, "a.mp3")
    assert names(scan_folder(str(tmp_path))) == ["a.mp3"]
