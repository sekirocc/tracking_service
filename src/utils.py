# these packages are available from ppdet
import cv2
import numpy as np


def encode_image_rgb(image_rgb: np.ndarray, ext: str = "jpg"):
    return encode_image(cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR), ext)


def encode_image(cv_img: np.ndarray, ext: str = "jpg"):
    """Encode the img with np.ndarray format to bytes.

    Args:
        cv_img (np.ndarray): The raw img with np.ndarray.
        ext (str, optional): The encoding format. Defaults to "jpg".

    Returns:
        bytes: the bytes of image.
    """
    _, img_encode = cv2.imencode(f".{ext}", cv_img)
    return np.array(img_encode).tobytes()


def decode_image(img_bytes: bytes):
    """Decode image in bytes to cv2 format.

    Args:
        img_bytes (bytes): the image bytes.

    Returns:
        np.ndarray: the decoded img in np.ndarray format.
    """
    cv_img = cv2.imdecode(np.frombuffer(img_bytes, dtype=np.uint8), 1)
    return cv_img

