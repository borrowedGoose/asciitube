import logging
import yt_dlp

TARGET_HEIGHT = 480


def get_stream_url(youtube_url: str, target_height: int = TARGET_HEIGHT) -> str:
    """
    Given a YouTube video URL, extract a direct, streamable video-only URL
    at (or near) the target height, suitable for cv2.VideoCapture.
    """
    logger = logging.getLogger(__name__)

    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
        info = ydl.extract_info(youtube_url, download=False)

    formats = info["formats"]

    video_formats = [
        fmt
        for fmt in formats
        if fmt.get("vcodec") != "none" and fmt.get("height") is not None
    ]

    if not video_formats:
        raise ValueError(f"No playable video formats found for '{youtube_url}'")

    best_match = min(
        video_formats, key=lambda fmt: abs(fmt["height"] - target_height)
    )

    logger.info(
        f"Selected format {best_match['format_id']} "
        f"({best_match['ext']}, {best_match['height']}p) for '{youtube_url}'"
    )

    return best_match["url"]