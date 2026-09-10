import logging
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStyle,
    QWidget,
    QLabel,
    QVBoxLayout,
)
from ascii_youtube.gui.ascii_label import AsciiVideoPlayer
from ascii_youtube.graphics.youtube import get_stream_url


class App(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ASCII video player")
        self.setGeometry(640, 100, 700, 500)

        self.ascii_label = QLabel(self)

        self.__init_ui__()

        self.show()

    def __init_ui__(self):
        self.open_button = QPushButton()
        self.open_button.setText("Choose a video!")
        self.open_button.clicked.connect(self.open_file)

        self.youtube_button = QPushButton()
        self.youtube_button.setText("Paste YouTube link")
        self.youtube_button.clicked.connect(self.open_youtube_link)

        self.play_button = QPushButton()
        self.play_button.setEnabled(False)
        self.play_button.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))

        self.asciiPlayer = AsciiVideoPlayer(self.play_button)

        hbox_layout = QHBoxLayout()
        hbox_layout.setContentsMargins(0, 0, 0, 0)
        hbox_layout.addWidget(self.open_button)
        hbox_layout.addWidget(self.youtube_button)
        hbox_layout.addWidget(self.play_button)

        vbox_layout = QVBoxLayout()
        vbox_layout.addWidget(self.asciiPlayer)
        vbox_layout.addLayout(hbox_layout)

        self.setLayout(vbox_layout)

    def open_file(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, caption="Open video", filter="Videos (*.mp4)"
        )
        self.open_button.setEnabled(False)
        if filename != "":
            logging.info(f"File selected: '{filename}'")
            self.asciiPlayer.frames_list.clear()
            self.asciiPlayer.video_path = filename
            _ = self.asciiPlayer.load_video()
        self.open_button.setEnabled(True)

    def open_youtube_link(self):
        url, ok = QInputDialog.getText(
            self,
            "Open YouTube video",
            "Paste a YouTube URL:",
            QLineEdit.Normal,
            "",
        )
        if not ok or url == "":
            return

        self.youtube_button.setEnabled(False)
        try:
            logging.info(f"Resolving YouTube URL: '{url}'")
            stream_url = get_stream_url(url)
        except Exception as e:
            logging.error(f"Failed to resolve YouTube URL: {e}")
            QMessageBox.critical(
                self,
                "Error",
                f"Could not load that YouTube video.\n\n{e}",
            )
            self.youtube_button.setEnabled(True)
            return

        self.asciiPlayer.frames_list.clear()
        self.asciiPlayer.video_path = stream_url
        _ = self.asciiPlayer.load_video()
        self.youtube_button.setEnabled(True)