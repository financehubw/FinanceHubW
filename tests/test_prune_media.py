import datetime as dt
import json

import prune_media


def test_only_archived_and_old_videos_are_removed(tmp_path, monkeypatch):
    (tmp_path / "social").mkdir(); shorts = tmp_path / "site" / "media" / "shorts"; shorts.mkdir(parents=True)
    old = (dt.datetime.utcnow() - dt.timedelta(days=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
    new = (dt.datetime.utcnow() - dt.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for f in ("old_archived.mp4", "old_not_archived.mp4", "new_archived.mp4", "queued.mp4"):
        (shorts / f).write_bytes(b"x")
    (tmp_path / "social" / "posted.json").write_text(json.dumps({"posted": [
        {"file": "old_archived.mp4", "date": old}, {"file": "old_not_archived.mp4", "date": old},
        {"file": "new_archived.mp4", "date": new}]}))
    (tmp_path / "social" / "shorts_archive.json").write_text(json.dumps(["old_archived.mp4", "new_archived.mp4"]))
    (tmp_path / "social" / "queue.json").write_text(json.dumps({"items": [{"file": "queued.mp4"}]}))
    monkeypatch.setattr(prune_media, "ROOT", tmp_path); monkeypatch.setattr(prune_media, "SHORTS", shorts)
    prune_media.main()
    assert sorted(p.name for p in shorts.iterdir()) == ["new_archived.mp4", "old_not_archived.mp4", "queued.mp4"]
