import pymupdf
import io

from lingua import LanguageDetectorBuilder


# Create detector once, not for every request.
detector = LanguageDetectorBuilder.from_all_languages().build()


def detect_pdf_language(pdf_bytes):

    document = pymupdf.open(
        stream=io.BytesIO(pdf_bytes),
        filetype="pdf"
    )

    try:
        extracted_text = []

        for page in document:
            text = page.get_text("text")

            if text.strip():
                extracted_text.append(text)

        full_text = "\n".join(extracted_text)

        if len(full_text.strip()) < 20:
            return None

        detected_language = detector.detect_language_of(full_text)

        if detected_language is None:
            return None

        language_name = detected_language.name.title()

        language_code = (
            detected_language.iso_code_639_1.name.lower()
            if detected_language.iso_code_639_1
            else None
        )

        return {
            "language": language_name,
            "code": language_code
        }

    finally:
        document.close()