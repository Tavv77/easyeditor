
import os
import sys

from PyQt5.QtWidgets import (
    QApplication, QWidget,
    QFileDialog, QMessageBox,
    QLabel, QPushButton, QListWidget,
    QHBoxLayout, QVBoxLayout,
    QSplashScreen, QSizePolicy
)

from PyQt5.QtCore import Qt, QTimer, QRect
from PyQt5.QtGui import QPixmap, QPainter, QColor, QFont

from PIL import Image, ImageFilter


# ==============================
# APPLICATION
# ==============================

app = QApplication(sys.argv)

nama_murid = "Gustav"

background = QPixmap(520, 280)
background.fill(QColor("#123E91"))

painter = QPainter(background)

painter.setPen(QColor("#FFFFFF"))
painter.setFont(QFont("Segoe UI", 34, QFont.Bold))
painter.drawText(
    QRect(32, 65, 456, 65),
    Qt.AlignCenter,
    "Easy Editor"
)

painter.setPen(QColor("#D5E5FF"))
painter.setFont(QFont("Segoe UI", 14))
painter.drawText(
    QRect(32, 135, 456, 40),
    Qt.AlignCenter,
    "by " + nama_murid
)

painter.end()

splash = QSplashScreen(background)


# ==============================
# IMAGE PREVIEW
# ==============================

class ImagePreview(QLabel):

    def __init__(self):
        super().__init__()

        self.source_pixmap = QPixmap()

        self.setObjectName("preview")
        self.setAlignment(Qt.AlignCenter)

        self.setSizePolicy(
            QSizePolicy.Ignored,
            QSizePolicy.Ignored
        )

        self.setMinimumSize(1, 1)

    def showMessage(self, message):

        self.source_pixmap = QPixmap()

        self.setPixmap(QPixmap())
        self.setText(message)

    def showImage(self, path):

        pixmap = QPixmap(path)

        if pixmap.isNull():
            self.showMessage("Foto tidak bisa ditampilkan")
            return

        self.source_pixmap = pixmap

        self.setText("")
        self.updatePreview()

    def updatePreview(self):

        if self.source_pixmap.isNull():
            return

        size = self.contentsRect().size()

        pixmap = self.source_pixmap.scaled(
            size,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        self.setPixmap(pixmap)

    def resizeEvent(self, event):

        super().resizeEvent(event)

        self.updatePreview()


# ==============================
# MAIN WINDOW
# ==============================

win = QWidget()

win.resize(700, 500)
win.setWindowTitle("Easy Editor - " + nama_murid)


# ==============================
# WIDGETS
# ==============================

btn_dir = QPushButton("Buka Folder")
btn_dir.setObjectName("openFolder")

lw_files = QListWidget()

lw_files.setMinimumWidth(165)
lw_files.setMaximumWidth(230)

lb_image = ImagePreview()

lb_image.showMessage(
    "Buka folder untuk memilih foto"
)

btn_left = QPushButton("Putar Kiri")
btn_right = QPushButton("Putar Kanan")
btn_flip = QPushButton("Cermin")
btn_sharp = QPushButton("Pertajam")
btn_bw = QPushButton("Hitam Putih")

edit_buttons = [
    btn_left,
    btn_right,
    btn_flip,
    btn_sharp,
    btn_bw
]


# ==============================
# LAYOUT
# ==============================

row = QHBoxLayout()

row.setContentsMargins(20, 20, 20, 20)
row.setSpacing(16)

col1 = QVBoxLayout()

col1.addWidget(btn_dir)
col1.addWidget(lw_files)

col2 = QVBoxLayout()

col2.addWidget(lb_image, 95)

row_tools = QHBoxLayout()

row_tools.setSpacing(8)

for button in edit_buttons:

    row_tools.addWidget(button, 1)
    button.setEnabled(False)

col2.addLayout(row_tools)

row.addLayout(col1, 20)
row.addLayout(col2, 80)

win.setLayout(row)


# ==============================
# STYLESHEET
# ==============================

win.setStyleSheet("""

    QWidget {
        background-color: #FFFFFF;
        color: #172033;
        font-family: "Segoe UI";
        font-size: 13px;
    }

    QListWidget {
        background-color: #F6F8FB;
        border: 1px solid #E2E7EF;
        border-radius: 10px;
        padding: 5px;
        outline: none;
    }

    QListWidget::item {
        padding: 8px;
        border-radius: 5px;
    }

    QListWidget::item:selected {
        background-color: #DCE9FF;
        color: #123E91;
    }

    QLabel#preview {
        background-color: #F6F8FB;
        color: #586579;
        border: 1px solid #E2E7EF;
        border-radius: 12px;
        padding: 12px;
    }

    QPushButton {
        background-color: #FFFFFF;
        border: 1px solid #D7DFEB;
        border-radius: 8px;
        padding: 9px 12px;
    }

    QPushButton:hover {
        background-color: #F1F5FC;
        border-color: #A9BDE0;
    }

    QPushButton:pressed {
        background-color: #DCE9FF;
    }

    QPushButton:disabled {
        background-color: #F6F8FB;
        color: #8C97A8;
        border-color: #E2E7EF;
    }

    QPushButton#openFolder {
        background-color: #123E91;
        color: #FFFFFF;
        border: 1px solid #123E91;
        font-weight: bold;
    }

    QPushButton#openFolder:hover {
        background-color: #1B4CA4;
    }

    QPushButton#openFolder:pressed {
        background-color: #0D3175;
    }

""")


# ==============================
# WORK DIRECTORY
# ==============================

workdir = ""


# ==============================
# IMAGE PROCESSOR
# ==============================

class ImageProcessor:

    def __init__(self):

        self.image = None
        self.source_path = None

    def loadImage(self, filename):

        try:

            with Image.open(filename) as source:
                self.image = source.copy()

            self.source_path = filename

            return True

        except (OSError, ValueError):

            self.image = None
            self.source_path = None

            return False

    def saveImage(self):

        if self.image is None or self.source_path is None:
            return

        folder = os.path.join(
            os.path.dirname(self.source_path),
            "Modified"
        )

        filename = os.path.basename(self.source_path)

        output_path = os.path.join(folder, filename)

        edited_image = self.image.copy()

        if filename.lower().endswith((".jpg", ".jpeg")):

            if edited_image.mode not in ("RGB", "L", "CMYK"):

                edited_image = edited_image.convert("RGB")

        try:

            os.makedirs(folder, exist_ok=True)

            edited_image.save(output_path)

            lb_image.showImage(output_path)

        except (OSError, ValueError) as error:

            QMessageBox.warning(
                win,
                "Gagal menyimpan foto",
                str(error)
            )

    def do_bw(self):

        if self.image is None:
            return

        self.image = self.image.convert("L")

        self.saveImage()

    def do_left(self):

        if self.image is None:
            return

        self.image = self.image.transpose(
            Image.Transpose.ROTATE_90
        )

        self.saveImage()

    def do_right(self):

        if self.image is None:
            return

        self.image = self.image.transpose(
            Image.Transpose.ROTATE_270
        )

        self.saveImage()

    def do_flip(self):

        if self.image is None:
            return

        self.image = self.image.transpose(
            Image.Transpose.FLIP_LEFT_RIGHT
        )

        self.saveImage()

    def do_sharpen(self):

        if self.image is None:
            return

        self.image = self.image.filter(
            ImageFilter.SHARPEN
        )

        self.saveImage()


# ==============================
# IMAGE PROCESSOR OBJECT
# ==============================

workimage = ImageProcessor()


# ==============================
# SHOW FILE NAMES
# ==============================

def showFilenamesList():

    global workdir

    folder = QFileDialog.getExistingDirectory(
        win,
        "Pilih folder foto",
        workdir
    )

    if not folder:
        return

    try:

        filenames = sorted(
            os.listdir(folder),
            key=str.lower
        )

    except OSError as error:

        QMessageBox.warning(
            win,
            "Gagal membuka folder",
            str(error)
        )

        return

    workdir = folder

    lw_files.clear()

    for button in edit_buttons:
        button.setEnabled(False)

    lb_image.showMessage(
        "Pilih foto dari daftar"
    )

    extensions = (
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".bmp"
    )

    for filename in filenames:

        path = os.path.join(folder, filename)

        if (
            os.path.isfile(path)
            and filename.lower().endswith(extensions)
        ):

            lw_files.addItem(filename)

    if lw_files.count() == 0:

        lb_image.showMessage(
            "Folder ini tidak berisi foto yang didukung"
        )


# ==============================
# SHOW CHOSEN IMAGE
# ==============================

def showChosenImage(current=None, previous=None):

    for button in edit_buttons:
        button.setEnabled(False)

    if current is None:
        return

    path = os.path.join(
        workdir,
        current.text()
    )

    if not workimage.loadImage(path):

        lb_image.showMessage(
            "Foto tidak bisa dibuka"
        )

        QMessageBox.warning(
            win,
            "Gagal membuka foto",
            "File gambar tidak dapat dibuka."
        )

        return

    lb_image.showImage(path)

    for button in edit_buttons:
        button.setEnabled(True)


# ==============================
# BUTTON CONNECTIONS
# ==============================

btn_dir.clicked.connect(showFilenamesList)

lw_files.currentItemChanged.connect(showChosenImage)

btn_left.clicked.connect(workimage.do_left)
btn_right.clicked.connect(workimage.do_right)
btn_flip.clicked.connect(workimage.do_flip)
btn_sharp.clicked.connect(workimage.do_sharpen)
btn_bw.clicked.connect(workimage.do_bw)


# ==============================
# SHOW EDITOR
# ==============================

def buka_editor():

    win.show()

    splash.finish(win)


# ==============================
# START APPLICATION
# ==============================

splash.show()

QTimer.singleShot(1500, buka_editor)

sys.exit(app.exec_())
