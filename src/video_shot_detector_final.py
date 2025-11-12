
import sys
import cv2
import csv
import os
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QGridLayout, QPushButton, QLabel, 
                             QFileDialog, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, 
                             QFrame, QMessageBox, QProgressBar, QDialog, QSlider)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSlot, QTimer, QUrl
from PyQt6.QtGui import QImage, QPixmap, QBrush, QColor, QFont, QIcon
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtMultimediaWidgets import QVideoWidget
from scenedetect import detect, ContentDetector  # type: ignore
import logging

# Suppress VideoPlayer debug output
logging.getLogger("PyQt6.QtMultimedia").setLevel(logging.CRITICAL)
logging.getLogger("PyQt6.QtCore").setLevel(logging.CRITICAL)

# DARK MODE STYLESHEET
DARK_MODE_STYLESHEET = """
QMainWindow {
    background-color: #1e1e1e;
}
QWidget {
    background-color: #1e1e1e;
    color: #e0e0e0;
}
QLabel {
    color: #e0e0e0;
}
QPushButton {
    background-color: #2d2d2d;
    color: #e0e0e0;
    border: 1px solid #3d3d3d;
    border-radius: 3px;
    padding: 5px;
}
QPushButton:hover {
    background-color: #3d3d3d;
    border: 1px solid #4d4d4d;
}
QPushButton:pressed {
    background-color: #1d1d1d;
}
QProgressBar {
    border: 1px solid #0d7377;
    border-radius: 3px;
    background-color: #2d2d2d;
}
QProgressBar::chunk {
    background-color: #14a085;
}
QSlider::groove:horizontal {
    background-color: #2d2d2d;
    height: 8px;
    border-radius: 4px;
}
QSlider::handle:horizontal {
    background-color: #0d7377;
    width: 13px;
    margin: -2px 0;
    border-radius: 6px;
}
QSlider::handle:horizontal:hover {
    background-color: #14a085;
}
"""


class ShotDetectionThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(list, object)
    error = pyqtSignal(str)

    def __init__(self, video_path):
        super().__init__()
        self.video_path = video_path

    def run(self):
        try:
            self.progress.emit(10)
            # Optimized detection for longer videos with higher threshold for efficiency
            scene_list = detect(self.video_path, ContentDetector(threshold=27.0))
            self.progress.emit(50)

            cap = cv2.VideoCapture(self.video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            shots = []
            for i, (start_time, end_time) in enumerate(scene_list):
                start_frame = start_time.frame_num
                end_frame = end_time.frame_num

                shot_info = {
                    'shot_number': i + 1,
                    'start_frame': start_frame,
                    'end_frame': end_frame,
                    'start_time': start_time.get_seconds(),
                    'end_time': end_time.get_seconds(),
                    'frames': [],
                    'marked': False,
                    'current_page': 0
                }

                num_frames = end_frame - start_frame
                sample_frames = self.get_optimized_sample_frames(start_frame, end_frame, num_frames, total_frames)

                for frame_num in sample_frames:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                    ret, frame = cap.read()
                    if ret:
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        shot_info['frames'].append((frame_num, frame_rgb))

                shots.append(shot_info)
                progress_val = 50 + int((i + 1) / len(scene_list) * 50)
                self.progress.emit(progress_val)

            cap.release()
            self.finished.emit(shots, fps)

        except Exception as e:
            self.error.emit(str(e))

    def get_optimized_sample_frames(self, start_frame, end_frame, num_frames, total_frames):
        """Optimized frame sampling for longer videos"""
        sample_frames = []

        # More aggressive sampling for very long videos
        if num_frames <= 50:
            sample_frames = list(range(start_frame, end_frame, 5))
        elif num_frames <= 100:
            sample_frames = list(range(start_frame, end_frame, 10))
        elif num_frames <= 300:
            sample_frames = list(range(start_frame, end_frame, 15))
        elif num_frames <= 500:
            sample_frames = list(range(start_frame, end_frame, 25))
        elif num_frames <= 1000:
            sample_frames = list(range(start_frame, end_frame, 40))
        elif num_frames <= 2000:
            sample_frames = list(range(start_frame, end_frame, 50))
        elif num_frames <= 5000:
            sample_frames = list(range(start_frame, end_frame, 80))
        elif num_frames <= 10000:
            sample_frames = list(range(start_frame, end_frame, 120))
        else:
            sample_frames = list(range(start_frame, end_frame, 200))

        return sample_frames


class ZoomImageWindow(QDialog):

    def __init__(self, frame_data, frame_num, parent=None):
        super().__init__(parent)
        self.frame_data = frame_data
        self.frame_num = frame_num
        self.setWindowTitle(f"Frame {frame_num}")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet(DARK_MODE_STYLESHEET)

        layout = QVBoxLayout(self)

        self.graphics_view = QGraphicsView()
        self.scene = QGraphicsScene()
        self.graphics_view.setScene(self.scene)

        self.graphics_view.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.graphics_view.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.graphics_view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.graphics_view.setBackgroundBrush(QBrush(QColor(30, 30, 30)))
        self.graphics_view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.graphics_view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        height, width, channel = frame_data.shape
        bytes_per_line = 3 * width
        q_image = QImage(frame_data.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image)

        self.photo_item = QGraphicsPixmapItem(pixmap)
        self.scene.addItem(self.photo_item)
        self.graphics_view.fitInView(self.scene.itemsBoundingRect(), Qt.AspectRatioMode.KeepAspectRatio)

        layout.addWidget(self.graphics_view)

        info_label = QLabel(f"Frame Number: {frame_num}")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet("color: #999; font-size: 12px; padding: 5px;")
        layout.addWidget(info_label)

    def wheelEvent(self, event):
        if event.angleDelta().y() > 0:
            self.graphics_view.scale(1.25, 1.25)
        else:
            self.graphics_view.scale(0.8, 0.8)


class VideoPlayerWindow(QDialog):
    "PyQt6 Video Player for shot playback"

    def __init__(self, video_path, start_time, end_time, shot_num, parent=None):
        super().__init__(parent)
        self.video_path = video_path
        self.start_time_sec = start_time
        self.end_time_sec = end_time
        self.start_time = int(start_time * 1000)
        self.end_time = int(end_time * 1000)
        self.shot_num = shot_num
        self.is_playing = False
        self.brightness_value = 0

        self.setWindowTitle(f"Shot {shot_num}")
        self.setGeometry(150, 150, 1000, 600)
        self.setFixedSize(1000, 600)
        self.setStyleSheet(DARK_MODE_STYLESHEET)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(3)

        self.video_widget = QVideoWidget()
        layout.addWidget(self.video_widget, 1)

        self.media_player = QMediaPlayer()
        self.media_player.setVideoOutput(self.video_widget)

        self.audio_output = QAudioOutput()
        self.media_player.setAudioOutput(self.audio_output)

        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(8, 4, 8, 4)
        controls_layout.setSpacing(8)

        self.play_pause_button = QPushButton('▶')
        self.play_pause_button.setMaximumWidth(35)
        self.play_pause_button.clicked.connect(self.toggle_play_pause)
        controls_layout.addWidget(self.play_pause_button)

        self.rewatch_button = QPushButton('⟲ Rewatch')
        self.rewatch_button.setMaximumWidth(70)
        self.rewatch_button.clicked.connect(self.rewatch)
        self.rewatch_button.setStyleSheet("font-size: 9px;")
        controls_layout.addWidget(self.rewatch_button)

        speed_label = QLabel('Speed:')
        speed_label.setMaximumWidth(40)
        controls_layout.addWidget(speed_label)

        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(25)
        self.speed_slider.setMaximum(200)
        self.speed_slider.setValue(100)
        self.speed_slider.setMaximumWidth(80)
        self.speed_slider.valueChanged.connect(self.set_playback_speed)
        controls_layout.addWidget(self.speed_slider)

        self.speed_label_value = QLabel('1.0x')
        self.speed_label_value.setMaximumWidth(35)
        controls_layout.addWidget(self.speed_label_value)

        brightness_label = QLabel('Bright:')
        brightness_label.setMaximumWidth(45)
        controls_layout.addWidget(brightness_label)

        self.brightness_slider = QSlider(Qt.Orientation.Horizontal)
        self.brightness_slider.setMinimum(-100)
        self.brightness_slider.setMaximum(100)
        self.brightness_slider.setValue(0)
        self.brightness_slider.setMaximumWidth(80)
        self.brightness_slider.valueChanged.connect(self.apply_brightness)
        controls_layout.addWidget(self.brightness_slider)

        self.brightness_label_value = QLabel('100%')
        self.brightness_label_value.setMaximumWidth(35)
        controls_layout.addWidget(self.brightness_label_value)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMaximum(self.end_time - self.start_time)
        self.slider.sliderMoved.connect(self.set_position)
        controls_layout.addWidget(self.slider)

        self.time_label = QLabel('00:00/00:00')
        self.time_label.setMaximumWidth(65)
        controls_layout.addWidget(self.time_label)

        layout.addLayout(controls_layout)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_position)

        self.media_player.positionChanged.connect(self.on_position_changed)

        old_stdout = sys.stdout
        sys.stdout = open(os.devnull, 'w')
        self.media_player.setSource(QUrl.fromLocalFile(video_path))
        sys.stdout.close()
        sys.stdout = old_stdout

    def toggle_play_pause(self):
        if self.is_playing:
            self.pause()
        else:
            self.play()

    def play(self):
        self.is_playing = True
        self.play_pause_button.setText('⏸')
        self.media_player.setPosition(self.start_time)
        self.media_player.play()
        self.timer.start(100)

    def pause(self):
        self.is_playing = False
        self.play_pause_button.setText('▶')
        self.media_player.pause()
        self.timer.stop()

    def rewatch(self):
        "Restart from beginning of shot"
        self.media_player.setPosition(self.start_time)
        if not self.is_playing:
            self.play()

    def set_position(self, position):
        self.media_player.setPosition(self.start_time + position)

    def on_position_changed(self, position):
        pass

    def set_playback_speed(self, speed):
        rate = speed / 100.0
        self.media_player.setPlaybackRate(rate)
        self.speed_label_value.setText(f'{rate:.1f}x')

    def apply_brightness(self, brightness):
        self.brightness_value = brightness
        self.brightness_label_value.setText(f'{100 + brightness}%')

    def update_position(self):
        pos = self.media_player.position()

        if pos < self.start_time and self.is_playing:
            self.media_player.setPosition(self.start_time)
            return

        if pos >= self.start_time and pos < self.end_time:
            slider_pos = pos - self.start_time
            self.slider.blockSignals(True)
            self.slider.setValue(slider_pos)
            self.slider.blockSignals(False)

            current_sec = slider_pos // 1000
            total_sec = (self.end_time - self.start_time) // 1000
            self.time_label.setText(f'{current_sec//60:02d}:{current_sec%60:02d}/{total_sec//60:02d}:{total_sec%60:02d}')

        if pos >= self.end_time:
            self.pause()


class FrameThumbnail(QLabel):

    clicked = pyqtSignal(object, int)

    def __init__(self, frame_data, frame_num, shot_num, parent=None):
        super().__init__(parent)
        self.frame_data = frame_data
        self.frame_num = frame_num
        self.shot_num = shot_num
        self.setFrameShape(QFrame.Shape.Box)
        self.setLineWidth(2)
        self.setScaledContents(False)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("border: 2px solid #444; background-color: #2d2d2d;")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.frame_data, self.frame_num)


class VideoShotDetectorTool(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon('assets/icon.png'))
        self.shots = []
        self.video_path = None
        self.csv_path = None
        self.fps = None
        self.current_shot_index = 0
        self.is_resizing_enabled = True
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Annotation Tool')
        self.setGeometry(0, 0, 1920, 1080)
        self.setStyleSheet(DARK_MODE_STYLESHEET)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Top navigation bar
        nav_bar = QHBoxLayout()
        nav_bar.setContentsMargins(12, 8, 12, 8)
        nav_bar.setSpacing(8)

        self.load_button = QPushButton('Load Video')
        self.load_button.setStyleSheet(
            "QPushButton { background-color: #0d7377; color: white; border: none; "
            "padding: 6px 16px; border-radius: 3px; font-weight: bold; font-size: 11px; } "
            "QPushButton:hover { background-color: #14a085; }"
        )
        self.load_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.load_button.clicked.connect(self.load_video)
        nav_bar.addWidget(self.load_button)

        self.save_button = QPushButton('Save CSV')
        self.save_button.setStyleSheet(
            "QPushButton { background-color: #2a9d4f; color: white; border: none; "
            "padding: 6px 16px; border-radius: 3px; font-weight: bold; font-size: 11px; } "
            "QPushButton:hover { background-color: #35c744; }"
        )
        self.save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_button.clicked.connect(self.save_csv)
        self.save_button.setEnabled(False)
        nav_bar.addWidget(self.save_button)

        self.video_label = QLabel('No video loaded')
        self.video_label.setStyleSheet("font-size: 10px; color: #999;")
        nav_bar.addWidget(self.video_label)

        nav_bar.addStretch()

        self.title_label = QLabel('Shot 0 of 0')
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.title_label.setStyleSheet("color: #14a085;")
        self.title_label.setMinimumWidth(180)
        nav_bar.addWidget(self.title_label)

        nav_bar.addStretch()

        self.shot_count_label = QLabel('Shots: 0')
        count_font = QFont()
        count_font.setPointSize(11)
        count_font.setBold(True)
        self.shot_count_label.setFont(count_font)
        self.shot_count_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.shot_count_label.setStyleSheet("color: #ff6b6b;")
        nav_bar.addWidget(self.shot_count_label)

        nav_bar_widget = QWidget()
        nav_bar_widget.setLayout(nav_bar)
        nav_bar_widget.setStyleSheet("background-color: #252525; border-bottom: 1px solid #3d3d3d;")
        nav_bar_widget.setMaximumHeight(50)
        main_layout.addWidget(nav_bar_widget)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMaximumHeight(3)
        main_layout.addWidget(self.progress_bar)

        nav_panel = QHBoxLayout()
        nav_panel.setContentsMargins(12, 8, 12, 8)
        nav_panel.setSpacing(12)

        self.prev_button = QPushButton('◄ Previous (A)')
        self.prev_button.setStyleSheet(
            "QPushButton { background-color: #3d3d3d; color: white; border: none; "
            "padding: 5px 12px; border-radius: 3px; font-size: 10px; } "
            "QPushButton:hover:!disabled { background-color: #4d4d4d; } "
            "QPushButton:disabled { background-color: #2d2d2d; color: #666; }"
        )
        self.prev_button.clicked.connect(self.previous_shot)
        self.prev_button.setEnabled(False)
        nav_panel.addWidget(self.prev_button)

        nav_panel.addStretch()

        self.shot_info_label = QLabel('Select video | Z:Mark | X:Next Page | A/D:Nav | C:Play')
        self.shot_info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.shot_info_label.setStyleSheet("font-size: 10px; color: #999;")
        nav_panel.addWidget(self.shot_info_label, 1)

        nav_panel.addStretch()

        self.next_button = QPushButton('Next (D) ►')
        self.next_button.setStyleSheet(
            "QPushButton { background-color: #3d3d3d; color: white; border: none; "
            "padding: 5px 12px; border-radius: 3px; font-size: 10px; } "
            "QPushButton:hover:!disabled { background-color: #4d4d4d; } "
            "QPushButton:disabled { background-color: #2d2d2d; color: #666; }"
        )
        self.next_button.clicked.connect(self.next_shot)
        self.next_button.setEnabled(False)
        nav_panel.addWidget(self.next_button)

        nav_panel_widget = QWidget()
        nav_panel_widget.setLayout(nav_panel)
        nav_panel_widget.setStyleSheet("background-color: #252525; border-bottom: 1px solid #3d3d3d;")
        nav_panel_widget.setMaximumHeight(40)
        main_layout.addWidget(nav_panel_widget)

        # GRID AREA
        self.grid_widget = QWidget()
        self.grid_widget.setStyleSheet("background-color: #1e1e1e;")
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(12)
        self.grid_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.addWidget(self.grid_widget, 1)

        # PAGE INFO BAR - BOTTOM
        info_bar_layout = QHBoxLayout()
        info_bar_layout.setContentsMargins(15, 8, 15, 8)
        info_bar_layout.setSpacing(0)

        self.page_info_label = QLabel("Page 1 | Frames: 0-3 of 0")
        self.page_info_label.setStyleSheet(
            "font-weight: bold; font-size: 11px; color: #e0e0e0; padding: 8px 12px; "
            "background-color: #252525; border-radius: 3px; border: 1px solid #3d3d3d;"
        )
        self.page_info_label.setMinimumHeight(35)
        info_bar_layout.addWidget(self.page_info_label)

        info_bar_widget = QWidget()
        info_bar_widget.setLayout(info_bar_layout)
        info_bar_widget.setStyleSheet("background-color: #1e1e1e;")
        info_bar_widget.setMaximumHeight(50)
        info_bar_widget.setMinimumHeight(50)
        main_layout.addWidget(info_bar_widget, 0)

        self.statusBar().showMessage('Ready')

    def load_video(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Video File",
            "",
            "Video Files (*.mp4 *.avi *.mov *.mkv *.flv);;All Files (*)"
        )

        if file_path:
            self.video_path = file_path
            video_name = file_path.split("/")[-1]
            video_base = os.path.splitext(video_name)[0]
            self.csv_path = os.path.join(os.path.dirname(file_path), f"{video_base}.csv")

            self.video_label.setText(f'{video_name}')

            if os.path.exists(self.csv_path):
                reply = QMessageBox.question(
                    self,
                    'CSV File Found',
                    f'CSV file "{video_base}.csv" found. Load existing marks?',
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )

                if reply == QMessageBox.StandardButton.Yes:
                    self.load_csv_file()
                    return

            self.statusBar().showMessage('Detecting shots...')
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)

            self.detection_thread = ShotDetectionThread(file_path)
            self.detection_thread.progress.connect(self.update_progress)
            self.detection_thread.finished.connect(self.on_detection_finished)
            self.detection_thread.error.connect(self.on_detection_error)
            self.detection_thread.start()

    def load_csv_file(self):
        "Load marks from existing CSV file"
        try:
            with open(self.csv_path, 'r') as csvfile:
                reader = csv.DictReader(csvfile)
                rows = list(reader)

            if not rows:
                QMessageBox.warning(self, 'Error', 'CSV file is empty.')
                return

            self.shots = []
            for row in rows:
                shot_info = {
                    'shot_number': int(row['Shot Number']),
                    'start_frame': int(row['Start Frame']),
                    'end_frame': int(row['End Frame']),
                    'start_time': float(row['Start Time']),
                    'end_time': float(row['End Time']),
                    'frames': [],
                    'marked': row['Marked'].lower() == 'yes',
                    'current_page': 0
                }
                self.shots.append(shot_info)

            cap = cv2.VideoCapture(self.video_path)
            self.fps = cap.get(cv2.CAP_PROP_FPS)

            for shot in self.shots:
                sample_frames = self.get_sample_frames(shot['start_frame'], shot['end_frame'], 
                                                       shot['end_frame'] - shot['start_frame'])
                for frame_num in sample_frames:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                    ret, frame = cap.read()
                    if ret:
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        shot['frames'].append((frame_num, frame_rgb))

            cap.release()

            self.progress_bar.setVisible(False)
            self.statusBar().showMessage(f'Loaded {len(self.shots)} shots from CSV')
            self.save_button.setEnabled(True)

            self.current_shot_index = 0
            self.display_current_shot()
            self.update_navigation_buttons()

        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to load CSV: {str(e)}')

    def get_sample_frames(self, start_frame, end_frame, num_frames):
        sample_frames = []

        if num_frames <= 50:
            sample_frames = list(range(start_frame, end_frame, 5))
        elif num_frames <= 100:
            sample_frames = list(range(start_frame, end_frame, 10))
        elif num_frames <= 500:
            sample_frames = list(range(start_frame, end_frame, 20))
        elif num_frames <= 2000:
            sample_frames = list(range(start_frame, end_frame, 30))
        elif num_frames <= 10000:
            sample_frames = list(range(start_frame, end_frame, 50))
        else:
            sample_frames = list(range(start_frame, end_frame, 100))

        return sample_frames

    @pyqtSlot(int)
    def update_progress(self, value):
        self.progress_bar.setValue(value)

    @pyqtSlot(list, object)
    def on_detection_finished(self, shots, fps):
        self.shots = shots
        self.fps = fps
        self.progress_bar.setVisible(False)
        self.statusBar().showMessage(f'Detected {len(shots)} shots')
        self.save_button.setEnabled(True)

        self.current_shot_index = 0
        self.display_current_shot()
        self.update_navigation_buttons()

    @pyqtSlot(str)
    def on_detection_error(self, error_msg):
        self.progress_bar.setVisible(False)
        self.statusBar().showMessage('Error occurred')
        QMessageBox.critical(self, 'Error', f'Shot detection failed: {error_msg}')

    def get_aspect_ratio_dimensions(self, original_height, original_width, max_width, max_height):
        if original_height == 0 or original_width == 0:
            return int(max_width * 0.95), int(max_height * 0.95)

        aspect_ratio = original_width / original_height
        calc_height_from_width = max_width / aspect_ratio

        if calc_height_from_width <= max_height:
            final_width = int(max_width * 0.95)
            final_height = int(final_width / aspect_ratio)
        else:
            final_height = int(max_height * 0.95)
            final_width = int(final_height * aspect_ratio)

        return final_width, final_height

    def display_current_shot(self):
        if not self.shots:
            return

        self.is_resizing_enabled = False

        for i in reversed(range(self.grid_layout.count())): 
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        shot = self.shots[self.current_shot_index]
        shot_num = shot['shot_number']

        self.title_label.setText(f'Shot {shot_num}')
        self.shot_count_label.setText(f'Shots: {shot_num}/{len(self.shots)}')

        current_page = shot['current_page']
        start_idx = current_page * 4
        end_idx = min(start_idx + 4, len(shot['frames']))
        display_frames = shot['frames'][start_idx:end_idx]

        total_pages = (len(shot['frames']) + 3) // 4
        self.page_info_label.setText(
            f"Page {current_page + 1} of {total_pages} | Frames: {start_idx}-{end_idx-1} of {len(shot['frames'])-1}"
        )

        cols_per_row = 2
        rows = 2
        spacing = 12

        available_width = max(self.width() - 50, 1850)
        available_height = max(int((self.height() - 200) * 0.95), 700)

        frame_width = int((available_width - spacing) / cols_per_row * 0.95)
        frame_height = int((available_height - spacing) / rows * 0.95)

        grid_bg_color = "#1b5e20" if shot['marked'] else "#1e1e1e"

        row = 0
        col = 0

        for frame_num, frame_data in display_frames:
            orig_height, orig_width, channel = frame_data.shape

            scaled_width, scaled_height = self.get_aspect_ratio_dimensions(
                orig_height, orig_width, frame_width, frame_height
            )

            frame_resized = cv2.resize(frame_data, (scaled_width, scaled_height), interpolation=cv2.INTER_LINEAR)

            height, width, channel = frame_resized.shape
            bytes_per_line = 3 * width
            q_image = QImage(frame_resized.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)
            pixmap = QPixmap.fromImage(q_image)

            thumbnail = FrameThumbnail(frame_data, frame_num, shot_num)
            thumbnail.setPixmap(pixmap)
            thumbnail.clicked.connect(self.on_frame_clicked)
            thumbnail.setFixedSize(scaled_width, scaled_height)

            frame_time = frame_num / self.fps if self.fps else 0
            tooltip_text = f"Frame {frame_num} ({frame_time:.2f}s)"
            thumbnail.setToolTip(tooltip_text)

            self.grid_layout.addWidget(thumbnail, row, col, Qt.AlignmentFlag.AlignCenter)

            col += 1
            if col >= cols_per_row:
                col = 0
                row += 1

        self.grid_widget.setStyleSheet(f"background-color: {grid_bg_color};")

        self.page_info_label.update()

        self.is_resizing_enabled = True

    def next_shot(self):
        if self.current_shot_index < len(self.shots) - 1:
            self.is_resizing_enabled = False
            self.current_shot_index += 1
            self.shots[self.current_shot_index]['current_page'] = 0
            self.display_current_shot()
            self.update_navigation_buttons()

    def previous_shot(self):
        if self.current_shot_index > 0:
            self.is_resizing_enabled = False
            self.current_shot_index -= 1
            self.shots[self.current_shot_index]['current_page'] = 0
            self.display_current_shot()
            self.update_navigation_buttons()

    def update_navigation_buttons(self):
        self.prev_button.setEnabled(self.current_shot_index > 0)
        self.next_button.setEnabled(self.current_shot_index < len(self.shots) - 1)

    def toggle_mark(self):
        if self.shots:
            self.shots[self.current_shot_index]['marked'] = not self.shots[self.current_shot_index]['marked']
            self.display_current_shot()
            mark_status = "MARKED" if self.shots[self.current_shot_index]['marked'] else "UNMARKED"
            self.statusBar().showMessage(
                f"Shot {self.shots[self.current_shot_index]['shot_number']} {mark_status}"
            )

    def next_page(self):
        "Go to next page of frames in current shot"
        if self.shots:
            shot = self.shots[self.current_shot_index]
            total_pages = (len(shot['frames']) + 3) // 4

            if shot['current_page'] < total_pages - 1:
                shot['current_page'] += 1
                self.display_current_shot()
                self.statusBar().showMessage(f"Page {shot['current_page'] + 1} of {total_pages}")

    def play_shot(self):
        "Play current shot using PyQt6 Video Player"
        if not self.shots or not self.video_path:
            QMessageBox.warning(self, 'No Shot', 'No shot to play.')
            return

        shot = self.shots[self.current_shot_index]
        player_window = VideoPlayerWindow(
            self.video_path,
            shot['start_time'],
            shot['end_time'],
            shot['shot_number'],
            self
        )
        player_window.exec()

    def save_csv(self):
        if not self.shots:
            QMessageBox.warning(self, 'No Data', 'No video loaded. Cannot save CSV.')
            return

        if self.csv_path:
            file_path = self.csv_path
        else:
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Marked Shots",
                "shot_marks.csv",
                "CSV Files (*.csv);;All Files (*)"
            )

        if file_path:
            try:
                with open(file_path, 'w', newline='') as csvfile:
                    fieldnames = ['Shot Number', 'Start Frame', 'End Frame', 'Start Time', 'End Time', 'Duration', 'Marked']
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                    writer.writeheader()
                    for shot in self.shots:
                        duration = shot['end_time'] - shot['start_time']
                        writer.writerow({
                            'Shot Number': shot['shot_number'],
                            'Start Frame': shot['start_frame'],
                            'End Frame': shot['end_frame'],
                            'Start Time': f"{shot['start_time']:.2f}",
                            'End Time': f"{shot['end_time']:.2f}",
                            'Duration': f"{duration:.2f}",
                            'Marked': 'Yes' if shot['marked'] else 'No'
                        })

                csv_name = os.path.basename(file_path)
                QMessageBox.information(self, 'Success', f'Saved to {csv_name}')
                self.statusBar().showMessage(f'Saved to {csv_name}')
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to save CSV: {str(e)}')

    @pyqtSlot(object, int)
    def on_frame_clicked(self, frame_data, frame_num):
        zoom_window = ZoomImageWindow(frame_data, frame_num, self)
        zoom_window.show()

    def resizeEvent(self, event):
        "Override resize event to prevent resizing during shot navigation"
        if not self.is_resizing_enabled:
            event.ignore()
        else:
            super().resizeEvent(event)

    def keyPressEvent(self, event):
        if not event.isAutoRepeat():
            key = event.text().lower()
            if key == 'z':
                self.toggle_mark()
            elif key == 'x':
                self.next_page()
            elif key == 'a':
                self.previous_shot()
            elif key == 'd':
                self.next_shot()
            elif key == 'c':
                self.play_shot()
            else:
                super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)


def main():
    app = QApplication(sys.argv)
    window = VideoShotDetectorTool()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
