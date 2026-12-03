from PySide6.QtWidgets import *
from PySide6.QtCore import *
import sys
import cv2 
from image_processor import convert_CVT, convert_to_pixmap, flip_image, save_image, open_image, rotate_image
import numpy as np


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Getting Started with OpenCV")
        self.resize(1200, 550)

        self.container = QWidget()
        self.setCentralWidget(self.container)

        self.blur_source = None
        self.blur_initial_value = None
        self.blur_result = None

        self.brightness_source = None
        self.brightness_initial_value = None
        self.brightness_result = None

        self.original_image = None
        self.current_image = None
        self.image_path = None
        self.image_history_stack = []  # This will store the history of images for undo functionality


        self.original_image_label = QLabel("Select a Image to Edit")   # Objects are mutable
        self.edited_image_label = QLabel("Select a Image to Preview")   # Objects are mutable
        self.image_name = QLineEdit(placeholderText="Enter Image Name")   # Objects are mutable

        # Sliders
        self.blur = QSlider(minimum=1, maximum=45, orientation=Qt.Orientation.Horizontal)
        self.blur.setSingleStep(2)
        self.angle = QSpinBox(minimum=0, maximum=360, singleStep=1, value=90)  # For rotation angle input
        self.brightness = QSlider(minimum=-100, maximum=100, orientation=Qt.Orientation.Horizontal)  # Placeholder for future functionality
        self.contrast = QSlider(minimum=10, maximum=50, orientation=Qt.Orientation.Horizontal)  # Placeholder for future functionality

        # Buttons
        self.open_image_button = QPushButton("Open Image")
        self.close_image = QPushButton("Close Image")
        self.gray_convert_button = QPushButton("Convert to Gray Scale")
        self.save_image_button = QPushButton("Save Image")
        self.undo_button = QPushButton("Undo")
        self.flip_image_horizontally = QPushButton("Flip Horizontally")
        self.flip_image_vertically = QPushButton("Flip Vertically")
        self.flip_image_both = QPushButton("Flip Vertically and Horizontally")
        self.rotate_image_button = QPushButton("Rotate Image")


        # Connections
        self.save_image_button.clicked.connect(lambda : save_image(self.image_name.text(), self.current_image))
        self.open_image_button.clicked.connect(self.display_image)
        self.close_image.clicked.connect(self.clear_buttonImage)
        self.gray_convert_button.clicked.connect(self.gray_conversion)
        self.undo_button.clicked.connect(lambda : self.undo_image())
        self.flip_image_horizontally.clicked.connect(lambda : self.image_flip(self.current_image, 1))
        self.flip_image_vertically.clicked.connect(lambda : self.image_flip(self.current_image, 0))
        self.flip_image_both.clicked.connect(lambda : self.image_flip(self.current_image, -1))
        self.rotate_image_button.clicked.connect(lambda : self.image_rotate(self.current_image))
        self.blur.sliderPressed.connect(lambda : self.start_blur())
        self.blur.valueChanged.connect(lambda : self.apply_blur())
        self.blur.sliderReleased.connect(lambda : self.end_blur())
        self.brightness.sliderPressed.connect(lambda : self.start_brightness_contrast_adjustment())
        self.brightness.valueChanged.connect(lambda : self.apply_brightness_contrast_adjustment())
        self.brightness.sliderReleased.connect(lambda : self.end_brightness_contrast_adjustment())

        self.setAllDisabled()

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
        self.v2_layout.addWidget(QLabel("Blur"))
        self.v2_layout.addWidget(self.blur)
        self.v2_layout.addWidget(QLabel("Brightness"))
        self.v2_layout.addWidget(self.brightness)
        self.v2_layout.addWidget(QLabel("Contrast"))
        self.v2_layout.addWidget(self.contrast)

        # 3rd Vertical Layout
        self.v3_layout.addStretch()
        self.v3_layout.addWidget(self.close_image)
        self.v3_layout.addStretch()
        self.v3_layout.addWidget(self.save_image_button)
        self.v3_layout.addWidget(self.image_name)
        self.v3_layout.addStretch()
        self.v3_layout.addLayout(self.flip_grid)
        self.v3_layout.addStretch()
        self.v3_layout.addWidget(self.rotate_image_button)
        self.v3_layout.addWidget(self.angle)
        self.v3_layout.addStretch()


        self.flip_grid.addWidget(self.flip_image_horizontally, 1, 0, alignment=Qt.AlignmentFlag.AlignCenter)
        self.flip_grid.addWidget(self.flip_image_vertically, 1, 1, alignment=Qt.AlignmentFlag.AlignCenter)
        self.flip_grid.addWidget(self.flip_image_both, 2, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter)


        self.main_layout.addLayout(self.v1_layout, 1)
        self.main_layout.addLayout(self.v2_layout, 6)
        self.main_layout.addLayout(self.v3_layout, 1)

        self.container.setLayout(self.main_layout)


    def start_brightness_contrast_adjustment(self):
        if self.current_image is None:
            return
        self.brightness_initial_value = self.brightness.value()
        self.brightness_source = self.current_image.copy()
        self.brightness_result = self.brightness_source


    def apply_brightness_contrast_adjustment(self):
        if self.brightness_source is None:
            return

        brightness_value = self.brightness.value()
        contrast_value = self.contrast.value() / 10  # Assuming you have a contrast slider as well

        # Apply brightness and contrast adjustment
        self.brightness_result = cv2.convertScaleAbs(self.brightness_source, alpha=contrast_value, beta=brightness_value)
        self.show_edited(self.brightness_result)


    def end_brightness_contrast_adjustment(self):
        if self.brightness_source is None:
            return

        if self.brightness.value() != self.brightness_initial_value:
            self.state_management(self.brightness_source)
        self.current_image = self.brightness_result.copy()
        self.brightness_source = None
        self.brightness_result = None
        self.brightness_initial_value = None

        self.brightness.setValue(0) # Reset the brightness slider to its default value


    def show_edited(self, image):
        pixmap = convert_to_pixmap(image)
        self.edited_image_label.setPixmap(
            pixmap.scaled(650, 650,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation)
        )


    def start_blur(self):
        if self.current_image is None:
            return
        self.blur_initial_value = self.blur.value()
        self.blur_source = self.current_image.copy()
        self.blur_result = self.blur_source


    def apply_blur(self, blur_value=None):
        if self.blur_source is None:
            return

        blur_value = self.blur.value() if blur_value is None else blur_value

        k = max(1, int(blur_value))
        self.blur_result = cv2.blur(self.blur_source, (k, k))
        self.show_edited(self.blur_result)



    def end_blur(self):
        if self.blur_source is None:
            return

        if self.blur.value() != self.blur_initial_value:
            self.state_management(self.blur_source)
        self.current_image = self.blur_result.copy()

        self.blur_source = None
        self.blur_result = None
        self.blur_initial_value = None

        self.blur.blockSignals(True)
        self.blur.setValue(self.blur.minimum())
        self.blur.blockSignals(False)


    def image_rotate(self, image=None, angle=90):
        angle = self.angle.value()  # Get the angle from the spin box
        if image is None:
            return None
        self.state_management(self.current_image)
        self.current_image = rotate_image(image, angle)
        self.show_edited(self.current_image)


    def image_flip(self, image=None, flip_code=1):
        if image is None:
            return None
        self.state_management(self.current_image)
        self.current_image = flip_image(image, flip_code)
        self.show_edited(self.current_image)


    def undo_image(self):
        if self.original_image is None:
            return None

        self.current_image = self.image_history_stack.pop() if self.image_history_stack else self.original_image.copy()
        self.show_edited(self.current_image)


    def gray_conversion(self):
        if self.current_image is None:
            return

        if self.current_image.ndim == 2:
            return 
        
        self.state_management(self.current_image)
        self.current_image = convert_CVT(self.current_image)

        self.show_edited(self.current_image)       


    def clear_buttonImage(self):
        self.edited_image_label.setText("Select a Image to Display")
        self.original_image_label.setText("Select a Image to Display")
        self.current_image = None
        self.original_image = None
        self.image_path = None
        self.image_history_stack.clear()  # Clear the history stack when the image is closed
        self.blur_source = None
        self.blur_result = None
        self.blur_initial_value = None
        self.blur.blockSignals(True)
        self.blur.setValue(self.blur.minimum())
        self.contrast.setValue(10)
        self.blur.blockSignals(False)
        self.setAllDisabled()


    def display_image(self):
        img, loc = open_image(self)
        if img is None:
            return None

        self.image_history_stack.clear()
        self.original_image = img.copy()
        self.current_image = img.copy()
        self.image_path = loc

        pixmap = convert_to_pixmap(self.original_image)
        self.original_image_label.setPixmap(
            pixmap.scaled(250, 250,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation)
        )
        self.show_edited(self.current_image)
        self.setAllEnabled()


    def state_management(self, image=None):
        if image is None:
            return None
        if self.image_history_stack and np.array_equal(image, self.image_history_stack[-1]):
            return  # No change in image, do not add to history
        self.image_history_stack.append(image.copy())

    def setAllEnabled(self):
        self.close_image.setEnabled(True)
        self.gray_convert_button.setEnabled(True)
        self.save_image_button.setEnabled(True)
        self.undo_button.setEnabled(True)
        self.flip_image_horizontally.setEnabled(True)
        self.flip_image_vertically.setEnabled(True)
        self.flip_image_both.setEnabled(True)
        self.rotate_image_button.setEnabled(True)
        self.blur.setEnabled(True)
        self.image_name.setEnabled(True)
        self.image_name.setText("")  # Clear the image name field when enabling
        self.angle.setEnabled(True)  # Enable the angle spin box when an image is loaded
        self.brightness.setEnabled(True)  # Enable the brightness slider when an image is loaded


    def setAllDisabled(self):
        self.close_image.setEnabled(False)
        self.gray_convert_button.setEnabled(False)
        self.save_image_button.setEnabled(False)
        self.undo_button.setEnabled(False)
        self.flip_image_horizontally.setEnabled(False)
        self.flip_image_vertically.setEnabled(False)
        self.flip_image_both.setEnabled(False)
        self.rotate_image_button.setEnabled(False)
        self.blur.setEnabled(False)
        self.image_name.setEnabled(False)
        self.angle.setEnabled(False)  # Disable the angle spin box when no image is loaded
        self.brightness.setEnabled(False)  # Disable the brightness slider when no image is loaded

app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()