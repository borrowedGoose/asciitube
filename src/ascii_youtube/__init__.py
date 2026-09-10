import sys
import argparse
import logging
from PySide6.QtWidgets import QApplication

from ascii_youtube.gui.dark_theme import get_darkThemePalette
from ascii_youtube.gui.video_player import App


def main() -> None:
    logger = logging.getLogger(__name__)
    parser = argparse.ArgumentParser()
    _ = parser.add_argument(
        "-log",
        "--loglevel",
        default="warning",
        help="Provide logging level. Example: -log=info",
    )
    _ = parser.add_argument(
        "-t",
        "--theme",
        default="W",
        help="Provide theme. Either (B)lack or (W)hite. Example: -t=W",
    )

    args = parser.parse_args()

    logging.basicConfig(level=args.loglevel.upper())
    logging.info("Logging now setup.")

    logging.info("Starting UI")
    app = QApplication([])

    window = App()
    if args.theme.upper() in ["B", "BLACK"]:
        logger.info("Dark theme selected")
        app.setPalette(get_darkThemePalette(app))
    else:
        logger.info("White theme selected")

    sys.exit(app.exec())