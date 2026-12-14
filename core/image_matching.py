from functools import lru_cache

import numpy as np
import tensorflow as tf
from sklearn.metrics.pairwise import cosine_similarity


@lru_cache(maxsize=1)
def get_mobilenet_model():
    return tf.keras.applications.MobileNetV2(
        weights="imagenet",
        include_top=False,
        pooling="avg",
    )


@lru_cache(maxsize=256)
def get_image_embedding(image_path):
    image = tf.keras.utils.load_img(
        image_path,
        target_size=(224, 224),
    )
    image_array = tf.keras.utils.img_to_array(image)
    image_array = np.expand_dims(image_array, axis=0)
    image_array = tf.keras.applications.mobilenet_v2.preprocess_input(
        image_array
    )
    return get_mobilenet_model().predict(image_array, verbose=0)


def compare_images(first_image, second_image):
    if not first_image or not second_image:
        return 0.0

    try:
        first_vector = get_image_embedding(first_image.path)
        second_vector = get_image_embedding(second_image.path)

        score = cosine_similarity(first_vector, second_vector)[0][0]
        return float(score)
    except (OSError, ValueError):
        return 0.0