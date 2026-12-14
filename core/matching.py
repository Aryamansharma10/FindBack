
import re
from difflib import SequenceMatcher

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .image_matching import compare_images


def clean_text(value):
    """Convert text into a clean, comparable format."""
    if not value:
        return ""

    value = str(value).lower().strip()
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    value = re.sub(r"\s+", " ", value)

    return value


def field_similarity(value1, value2):
    """Compare two individual item fields."""
    text1 = clean_text(value1)
    text2 = clean_text(value2)

    if not text1 or not text2:
        return 0.0

    return SequenceMatcher(None, text1, text2).ratio()


def item_text(item):
    return " ".join([
        clean_text(item.item_name),
        clean_text(item.category),
        clean_text(item.colour),
        clean_text(item.description),
        clean_text(item.location),
    ])


def structured_similarity(lost_item, found_item):
    """Give different importance to different item details."""

    name_score = field_similarity(
        lost_item.item_name,
        found_item.item_name
    )

    category_score = field_similarity(
        lost_item.category,
        found_item.category
    )

    colour_score = field_similarity(
        lost_item.colour,
        found_item.colour
    )

    description_score = field_similarity(
        lost_item.description,
        found_item.description
    )

    location_score = field_similarity(
        lost_item.location,
        found_item.location
    )

    score = (
        name_score * 0.30
        + category_score * 0.25
        + colour_score * 0.10
        + description_score * 0.20
        + location_score * 0.15
    )

    return score


def find_matches(lost_items, found_items):

    lost_items = list(lost_items)
    found_items = list(found_items)

    if not lost_items or not found_items:
        return []

    all_items = lost_items + found_items

    descriptions = [
        item_text(item)
        for item in all_items
    ]

    vectors = None

    try:
        if any(text.strip() for text in descriptions):

            vectorizer = TfidfVectorizer(
                token_pattern=r"(?u)\b\w+\b",
                ngram_range=(1, 2),
                stop_words="english"
            )

            vectors = vectorizer.fit_transform(descriptions)

    except ValueError:
        vectors = None

    matches = []

    lost_count = len(lost_items)

    for lost_index, lost_item in enumerate(lost_items):

        for found_index, found_item in enumerate(found_items):

            vector_index = lost_count + found_index

            # Text similarity
            if vectors is not None:

                text_score = cosine_similarity(
                    vectors[lost_index],
                    vectors[vector_index]
                )[0][0]

            else:
                text_score = 0.0

            # Individual field similarity
            detail_score = structured_similarity(
                lost_item,
                found_item
            )

            # Combine text and structured scores
            combined_score = (
                text_score * 0.60
                + detail_score * 0.40
            )

            # Image similarity
            has_two_images = bool(
                lost_item.image and found_item.image
            )

            if has_two_images:

                try:
                    image_score = compare_images(
                        lost_item.image,
                        found_item.image
                    )

                    image_score = max(
                        0.0,
                        min(1.0, float(image_score))
                    )

                    combined_score = (
                        combined_score * 0.60
                        + image_score * 0.40
                    )

                except Exception:
                    image_score = None

            else:
                image_score = None

            # Minimum match threshold
            if combined_score >= 0.15:

                matches.append({

                    "lost_item": lost_item,

                    "found_item": found_item,

                    "text_score": round(text_score * 100),

                    "image_score": (
                        round(image_score * 100)
                        if image_score is not None
                        else None
                    ),

                    "score": round(
                        max(0, min(100, combined_score * 100))
                    ),

                    "detail_score": round(
                        detail_score * 100
                    ),

                })

    return sorted(
        matches,
        key=lambda match: match["score"],
        reverse=True
    )
