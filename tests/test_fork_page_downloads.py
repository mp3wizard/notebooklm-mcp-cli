"""Fork hardening for per-page image downloads."""

import asyncio

import pytest

from notebooklm_tools.core.download import DownloadMixin
from notebooklm_tools.services import downloads
from notebooklm_tools.services.errors import ValidationError

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 8


def _pages(n):
    return [
        {"page": i, "url": f"u{i}", "width": 1, "height": 1, "caption": None, "text": None}
        for i in range(1, n + 1)
    ]


def test_huge_page_range_is_refused():
    with pytest.raises(ValidationError):
        downloads.parse_page_selection("1-1000000000")


def test_failed_page_stops_sibling_downloads(tmp_path):
    finished = []

    class Client(DownloadMixin):
        def __init__(self):
            pass

        async def _download_url(self, url, output_path, progress_callback=None):
            if url == "u1":
                raise RuntimeError("boom")
            await asyncio.sleep(0.05)
            finished.append(url)

    async def run():
        with pytest.raises(RuntimeError):
            await Client()._download_visual_pages("comic", "page", _pages(3), str(tmp_path))
        await asyncio.sleep(0.1)

    asyncio.run(run())
    assert finished == []
    assert list(tmp_path.iterdir()) == []


def test_existing_directory_with_image_suffix_keeps_pages_inside(tmp_path):
    class Client(DownloadMixin):
        def __init__(self):
            pass

        async def _download_url(self, url, output_path, progress_callback=None):
            with open(output_path, "wb") as f:
                f.write(PNG)

    out = tmp_path / "images.png"
    out.mkdir()
    result = asyncio.run(Client()._download_visual_pages("comic", "page", _pages(2), str(out)))
    assert all(path.startswith(str(out)) for path in result["files"])


def test_download_all_refuses_artifact_dir_symlink(tmp_path, monkeypatch):
    root, outside = tmp_path / "root", tmp_path / "outside"
    (root / "NB").mkdir(parents=True)
    outside.mkdir()
    (root / "NB" / "Comic").symlink_to(outside)
    monkeypatch.setenv("NOTEBOOKLM_DOWNLOAD_DIR", str(root))
    monkeypatch.setattr(downloads, "get_notebook", lambda *a: {"title": "NB"})
    artifact = {"type": "comic", "title": "Comic", "artifact_id": "a", "status": "completed"}
    monkeypatch.setattr(
        downloads, "get_studio_status", lambda *a: {"artifacts": [artifact], "total": 1}
    )

    class Client:
        async def download_comic_images_async(self, *args, **kwargs):
            raise AssertionError("must be refused before downloading")

    result = asyncio.run(
        downloads.download_all(Client(), "nb", str(root), comic_format="png", enforce_root=True)
    )
    assert result["failed"] == 1
    assert "outside the download directory" in result["items"][0]["error"]
    assert list(outside.iterdir()) == []
