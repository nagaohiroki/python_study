import pathlib
import time
import typing

import static_ffmpeg
import yt_dlp
from yt_dlp.utils import DownloadError


def download_youtube_video_from_url(url: str, output_dir: pathlib.Path):
    file_name = (
        "%(playlist_title)s/%(upload_date)s_%(channel)s_%(title)s [%(id)s].%(ext)s"
    )
    ydl_opts = {
        "format": "bestvideo+bestaudio/best",
        "outtmpl": str(output_dir / file_name),
        "windowsfilename": True,
        "quiet": False,
        "no_warnings": False,
        "sleep_interval": 3,
        "max_sleep_interval": 8,
        "sleep_interval_requests": 1,
        "retries": 5,
        "fragment_retries": 5,
        "download_archive": str(output_dir / "downloaded.txt"),
        # "cookiefile": "cookies.txt",
        "cookiesfrombrowser": ("chrome", "Default"),
        "extractor_args": {"youtube": {"player_js_variant": ["tv"]}},
    }
    with yt_dlp.YoutubeDL(typing.cast(typing.Any, ydl_opts)) as ydl:  # pyright: ignore[reportAny]
        _ = ydl.download([url])


def download_list_file(url_file: pathlib.Path, output_dir: pathlib.Path):
    with url_file.open() as f:
        index = 0
        for url in f:
            url = url.strip()
            if not url:
                continue
            try:
                download_youtube_video_from_url(url, output_dir)
                time.sleep(1)
            except DownloadError as e:
                print(f"error:{url}:\n{e}")
                continue
            index += 1
            print("download " + url)


def main() -> None:
    if not static_ffmpeg.add_paths():  # pyright: ignore[reportUnknownMemberType]
        print("ffmpeg not found")
        return
    current_dir = pathlib.Path(__file__).parent.parent.parent
    dir_path = current_dir / "videos"
    url_file = current_dir / "urls.txt"
    download_list_file(url_file, dir_path)
