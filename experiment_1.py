from PySide6.QtWidgets import *
from PySide6.QtCore import *
import sys 
from image_processor import convert_CVT, convert_to_pixmap, flip_image, save_image, open_image
import numpy as np


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Getting Started with OpenCV")
        self.resize(1200, 550)

        self.container = QWidget()
        self.setCentralWidget(self.container)

        self.original_image = None
        self.current_image = None
        self.image_path = None
        self.image_history_stack = []  # This will store the history of images for undo functionality


        self.original_image_label = QLabel("Select a Image to Edit")   # Objects are mutable
        self.edited_image_label = QLabel("Select a Image to Preview")   # Objects are mutable
        self.image_name = QLineEdit(placeholderText="Enter Image Name")   # Objects are mutable

        # Sliders
        self.red = QSlider(minimum=0, maximum=255, orientation=Qt.Orientation.Horizontal)
        self.green = QSlider(minimum=0, maximum=255, orientation=Qt.Orientation.Horizontal)
        self.blue = QSlider(minimum=0, maximum=255, orientation=Qt.Orientation.Horizontal)

        # Buttons
        self.open_image_button = QPushButton("Open Image")
        self.close_image = QPushButton("Close Image")
        self.gray_convert_button = QPushButton("Convert to Gray Scale")
        self.save_image_button = QPushButton("Save Image")
        self.undo_button = QPushButton("Undo")
        self.flip_image_horizontally = QPushButton("Flip Horizontally")
        self.flip_image_vertically = QPushButton("Flip Vertically")
        self.flip_image_both = QPushButton("Flip Vertically and Horizontally")


        # Connections
        self.save_image_button.clicked.connect(lambda : save_image(self.image_name.text(), self.current_image))
        self.open_image_button.clicked.connect(self.display_image)
        self.close_image.clicked.connect(self.clear_buttonImage)
        self.gray_convert_button.clicked.connect(self.gray_conversion)
        self.undo_button.clicked.connect(lambda : self.undo_image())
        self.flip_image_horizontally.clicked.connect(lambda : self.image_flip(self.current_image, 1))
        self.flip_image_vertically.clicked.connect(lambda : self.image_flip(self.current_image, 0))
        self.flip_image_both.clicked.connect(lambda : self.image_flip(self.current_image, -1))

        self.close_image.setEnabled(False)
        self.gray_convert_button.setEnabled(False)
        self.save_image_button.setEnabled(False)
        self.undo_button.setEnabled(False)
        self.flip_image_horizontally.setEnabled(False)
        self.flip_image_vertically.setEnabled(False)
        self.flip_image_both.setEnabled(False)

        # Layouts
        self.main_layout = QHBoxLayout()
        self.v1_layout = QVBoxLayout()
        self.v2_layout = QVBoxLayout()
        self.image_grid = QGridLayout()
        self.v3_layout = QVBoxLayout()
        self.flip_grid = QGridLayout()

        self.v2_layout.addWidget(QLabel("Image Processing Application"), alignment=Qt.AlignmentFlag.AlignCenter)
        self.v2_layout.addStretch()
        self.v2_layout.addLayout(self.image_grid)

        self.image_grid.addWidget(QLabel("Original Image"), 0, 0, alignment=Qt.AlignmentFlag.AlignCenter)
        self.image_grid.addWidget(QLabel("Edited Image"), 0, 1, alignment=Qt.AlignmentFlag.AlignCenter)
        self.image_grid.addWidget(self.original_image_label, 1, 0, alignment=Qt.AlignmentFlag.AlignCenter)
        self.v2_layout.addStretch()
        self.image_grid.addWidget(self.edited_image_label, 1, 1, alignment=Qt.AlignmentFlag.AlignCenter)
        self.v2_layout.addStretch()

        # 1st Vertical Layout
        self.v1_layout.addWidget(self.open_image_button)
        self.v1_layout.addWidget(self.gray_convert_button)
        self.v1_layout.addWidget(self.undo_button)

        # 2nd Vertical Layout
        self.v2_layout.addWidget(QLabel("Red"))
        self.v2_layout.addWidget(self.red)
        self.v2_layout.addWidget(QLabel("Green"))
        self.v2_layout.addWidget(self.green)
        self.v2_layout.addWidget(QLabel("Blue"))
        self.v2_layout.addWidget(self.blue)

        # 3rd Vertical Layout
        self.v3_layout.addStretch()
        self.v3_layout.addWidget(self.close_image)
        self.v3_layout.addStretch()
        self.v3_layout.addWidget(self.save_image_button)
        self.v3_layout.addWidget(self.image_name)
        self.v3_layout.addStretch()
        self.v3_layout.addLayout(self.flip_grid)
        self.v3_layout.addStretch()
        self.v3_layout.addWidget(QPushButton("Button 6"))
        self.v3_layout.addStretch()


        self.flip_grid.addWidget(self.flip_image_horizontally, 1, 0, alignment=Qt.AlignmentFlag.AlignCenter)
        self.flip_grid.addWidget(self.flip_image_vertically, 1, 1, alignment=Qt.AlignmentFlag.AlignCenter)
        self.flip_grid.addWidget(self.flip_image_both, 2, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)


        self.main_layout.addLayout(self.v1_layout, 1)
        self.main_layout.addLayout(self.v2_layout, 6)
        self.main_layout.addLayout(self.v3_layout, 1)

        self.container.setLayout(self.main_layout)


    def image_flip(self, image=None, flip_code=1):
        if image is None:
            return None
        self.state_management(self.current_image)
        self.current_image = flip_image(image, flip_code)
        pixmap = convert_to_pixmap(self.current_image)
        self.edited_image_label.setPixmap(
            pixmap.scaled(
                650,
                650,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )


    def undo_image(self):
        if self.original_image is None:
            return None

        self.current_image = self.image_history_stack.pop() if self.image_history_stack else self.original_image.copy()
        pixmap = convert_to_pixmap(self.current_image)
        self.edited_image_label.setPixmap(
            pixmap.scaled(
                650,
                650,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )


    def gray_conversion(self):
        if self.current_image is None:
            return

        if self.current_image.ndim == 2:
            return 
        
        self.state_management(self.current_image)
        self.current_image = convert_CVT(self.current_image)

        pixmap = convert_to_pixmap(self.current_image)
        self.edited_image_label.setPixmap(
            pixmap.scaled(
                650,
                650,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )       


    def clear_buttonImage(self):
        self.edited_image_label.setText("Select a Image to Display")
        self.original_image_label.setText("Select a Image to Display")
        self.current_image = None
        self.original_image = None
        self.image_path = None
        self.image_history_stack.clear()  # Clear the history stack when the image is closed
        self.close_image.setEnabled(False)
        self.gray_convert_button.setEnabled(False)
        self.save_image_button.setEnabled(False)
        self.undo_button.setEnabled(False)
        self.flip_image_horizontally.setEnabled(False)
        self.flip_image_vertically.setEnabled(False)
        self.flip_image_both.setEnabled(False)


    def display_image(self):
        img, loc = open_image(self)
        if img is None:
            return None

        self.image_history_stack.clear()  # Clear the history stack when a new image is opened
        self.original_image = img.copy()
        self.current_image = img.copy()
        self.image_path = loc

        pixmap = convert_to_pixmap(self.current_image)

        self.original_image_label.setPixmap(
            pixmap.scaled(
                250,
                250,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )
        self.edited_image_label.setPixmap(
            pixmap.scaled(
                650,
                650,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )
        self.close_image.setEnabled(True)
        self.gray_convert_button.setEnabled(True)
        self.save_image_button.setEnabled(True)
        self.undo_button.setEnabled(True)
        self.flip_image_horizontally.setEnabled(True)
        self.flip_image_vertically.setEnabled(True)
        self.flip_image_both.setEnabled(True)


    def state_management(self, image=None):
        if image is None:
            return None
        if self.image_history_stack and np.array_equal(image, self.image_history_stack[-1]):
            return  # No change in image, do not add to history
        self.image_history_stack.append(image.copy())
        self.current_image = image.copy()
        
    

app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()