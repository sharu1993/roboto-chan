import cv2
import numpy as np

from roboto_camera.camera_node import sharpness


def test_blur_lowers_sharpness():
    # A checkerboard has strong edges; blurring it must lower the score.
    board = (np.indices((240, 320)).sum(axis=0) // 20 % 2 * 255).astype(np.uint8)
    blurred = cv2.GaussianBlur(board, (15, 15), 5)
    assert sharpness(board) > 10 * sharpness(blurred)


def test_flat_image_scores_zero():
    assert sharpness(np.full((100, 100), 128, np.uint8)) == 0.0
