from pathlib import Path
import logging
import cv2 as cv
from PySide6.QtCore import QTimer, Qt, QThread, QObject, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QProgressBar,
    QPushButton,
    QSlider,
    QStyle,
    QVBoxLayout,
    QWidget,
)
from ascii_youtube.graphics.processing import frame_2_ascii


class VideoProcessorWorker(QObject):
    """Reads and converts video frames on a background thread,
    emitting each ASCII frame as soon as it's ready."""

    frame_ready = Signal(str)
    progress = Signal(int)
    finished = Signal()
    error = Signal(str)

    def __init__(self, video_path: str, ascii_frame_function) -> None:
        super().__init__()
        self.video_path = video_path
        self.ascii_frame_function = ascii_frame_function
        self._is_cancelled = False

    def cancel(self) -> None:
        self._is_cancelled = True

    def run(self) -> None:
        video = cv.VideoCapture(self.video_path)
        if not video.isOpened():
            self.error.emit(f"Could not open video source: {self.video_path}")
            return

        frame_count = 0
        try:
            while video.isOpened():
                if self._is_cancelled:
                    break
                ret, frame = video.read()
                if not ret:
                    break
                ascii_frame = self.ascii_frame_function(frame)
                frame_count += 1
                self.frame_ready.emit(ascii_frame)
                self.progress.emit(frame_count)
        except Exception as e:
            self.error.emit(str(e))
        finally:
            video.release()
            self.finished.emit()


class AsciiVideoPlayer(QWidget):
    def __init__(self, button: QPushButton, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.video_path: str = ""
        self.ascii_frame_function = frame_2_ascii

        self.frames_list: list[str] = []
        self.current_frame_idx: int = 0
        self.is_playing: bool = False
        self.is_fully_loaded: bool = False
        self.buffer_threshold: int = 1
        self.fps: float = 0

        self.thread: QThread | None = None
        self.worker: VideoProcessorWorker | None = None

        # Progress bar utilized when processing the video
        self.progress_bar = QProgressBar(self)
        self.progress_bar.hide()
        # Slider to move over the video
        self.slider = QSlider(Qt.Horizontal)
        self.slider.hide()
        self.slider.setRange(0, 0)
        _ = self.slider.valueChanged.connect(self.set_position)
        # Text label that shows the ASCII frame
        self.label: QLabel = QLabel(self)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setText("Choose your video!")
        # Title label that shows the name of the file
        self.title: QLabel = QLabel(self)
        self.title.hide()
        self.title.setAlignment(Qt.AlignCenter)

        self.play_button = button
        _ = self.play_button.clicked.connect(self.toggle_play)

        self.timer: QTimer = QTimer(self)
        _ = self.timer.timeout.connect(self.next_frame)

        layout: QVBoxLayout = QVBoxLayout(self)
        layout.addWidget(self.title)
        layout.addWidget(self.label)
        layout.addWidget(self.slider)
        layout.addWidget(self.progress_bar)

    def _cancel_existing_worker(self) -> None:
        if self.worker is not None:
            self.worker.cancel()
        if self.thread is not None and self.thread.isRunning():
            self.thread.quit()
            self.thread.wait()

    def load_video(self) -> None:
        self._cancel_existing_worker()

        # Quick metadata probe (fast: doesn't read frame data)
        probe = cv.VideoCapture(self.video_path)
        self.fps = probe.get(cv.CAP_PROP_FPS) or 25.0
        frame_count_hint = int(probe.get(cv.CAP_PROP_FRAME_COUNT))
        probe.release()

        self.frames_list = []
        self.current_frame_idx = 0
        self.is_fully_loaded = False
        self.is_playing = False
        self.timer.stop()
        self.buffer_threshold = max(1, int(self.fps * 3))

        self.play_button.setEnabled(False)
        self.play_button.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
        self.label.setFont(QFont("Courier", 5))
        self.label.setText("Buffering...")
        self.slider.hide()

        if frame_count_hint > 0:
            self.progress_bar.setRange(0, frame_count_hint)
        else:
            self.progress_bar.setRange(0, 0)  # indeterminate "busy" bar
        self.progress_bar.setValue(0)
        self.progress_bar.show()

        self.title.setText(Path(self.video_path).name or self.video_path)
        self.title.show()

        logging.info("Starting streamed frame processing")

        self.thread = QThread()
        self.worker = VideoProcessorWorker(self.video_path, self.ascii_frame_function)
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.frame_ready.connect(self._on_frame_ready)
        self.worker.progress.connect(self._on_progress)
        self.worker.error.connect(self._on_error)
        self.worker.finished.connect(self._on_finished)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def _on_frame_ready(self, ascii_frame: str) -> None:
        self.frames_list.append(ascii_frame)
        self.slider.setRange(0, max(0, len(self.frames_list) - 1))

        if not self.play_button.isEnabled() and len(self.frames_list) >= self.buffer_threshold:
            logging.info(f"Buffered {len(self.frames_list)} frames, enabling playback")
            self.label.setText(self.frames_list[0])
            self.slider.show()
            self.play_button.setEnabled(True)

    def _on_progress(self, frame_count: int) -> None:
        if self.progress_bar.maximum() != 0:
            self.progress_bar.setValue(min(frame_count, self.progress_bar.maximum()))

    def _on_error(self, message: str) -> None:
        logging.error(f"Video processing error: {message}")
        self.label.setText("Error loading video.")
        self.progress_bar.hide()

    def _on_finished(self) -> None:
        self.is_fully_loaded = True
        self.progress_bar.hide()
        logging.info(f"Finished processing. Total frames: {len(self.frames_list)}")

        if self.frames_list and not self.play_button.isEnabled():
            # Video was shorter than the buffer threshold (e.g. a short clip)
            self.label.setText(self.frames_list[0])
            self.slider.show()
            self.play_button.setEnabled(True)

    def toggle_play(self) -> None:
        if self.is_playing:
            self.timer.stop()
            self.play_button.setIcon(self.style().standardIcon(QStyle.SP_MediaPause))
        else:
            self.timer.start(int(1000 // self.fps))
            self.play_button.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
        self.is_playing = not self.is_playing

    def next_frame(self) -> None:
        next_idx = self.current_frame_idx + 1

        if next_idx < len(self.frames_list):
            self.current_frame_idx = next_idx
        elif self.is_fully_loaded:
            self.current_frame_idx = 0  # video truly ended, loop
        else:
            # Playback has caught up to processing; wait for more frames
            return

        self.label.setText(self.frames_list[self.current_frame_idx])
        self.slider.setValue(self.current_frame_idx)

    def set_position(self, position: int) -> None:
        if 0 <= position < len(self.frames_list):
            self.label.setText(self.frames_list[position])
            self.current_frame_idx = position