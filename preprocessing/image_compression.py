import cv2
import numpy as np
import os
from os import path
import shutil


def main():
    """Function to compress images from ../img/cards directory to ../compressed_cards/"""
    target_dir = "../img/cards"
    output_dir = "../img/compressed_cards"
    image_compression(target_dir=target_dir, output_dir=output_dir, quality=60)


def image_compression(target_dir, output_dir, quality=90):
    BASE_DIR = os.path.dirname(os.path.join(os.path.abspath(__file__)))
    target_dir = os.path.join(BASE_DIR, target_dir)
    output_dir = os.path.join(BASE_DIR, output_dir)
    create_output_directory(output_dir=output_dir)

    for path, _, files in os.walk(target_dir):
        for file_name in files:
            print("path", path, "file_name", file_name)
            src = os.path.join(path, file_name)
            img = cv2.imread(src)

            if img is None:
                print(f"Broken image found, {file_name} skipping")
                continue

            # encode image with jpeg compression
            encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
            _, encode_img = cv2.imencode(".jpg", img, encode_param)

            # decode the compressed image
            decoded_img = cv2.imdecode(encode_img, cv2.IMREAD_COLOR)
            output_path = os.path.join(output_dir, file_name)
            cv2.imwrite(output_path, decoded_img)


def create_output_directory(output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(os.path.join(output_dir))


if __name__ == "__main__":
    main()
