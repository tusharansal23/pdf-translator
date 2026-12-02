import pymupdf
import io

from services.translation_service import translate_text


def translate_pdf(pdf_bytes, target_language):

    document = pymupdf.open(
        stream=io.BytesIO(pdf_bytes),
        filetype="pdf"
    )

    translated_blocks = []

    try:
        for page_number, page in enumerate(document):

            page_content = page.get_text("dict")

            for block_index, block in enumerate(page_content["blocks"]):

                if block["type"] != 0:
                    continue

                translated_lines = []

                for line_index, line in enumerate(block["lines"]):

                    translated_runs = []

                    for span_index, span in enumerate(line["spans"]):

                        original_text = span["text"]

                        if not original_text:
                            continue

                        # Preserve whitespace without sending it to Google.
                        if original_text.strip():
                            translated_text = translate_text(
                                original_text,
                                target_language
                            )
                        else:
                            translated_text = original_text

                        translated_runs.append({
                            "original_text": original_text,
                            "translated_text": translated_text,
                            "bbox": span["bbox"],
                            "font_size": span["size"],
                            "flags": span["flags"],
                            "font": span["font"],
                            "color": span["color"],
                            "span_index": span_index
                        })

                    if translated_runs:
                        translated_lines.append({
                            "bbox": line["bbox"],
                            "dir": line.get("dir", (1, 0)),
                            "wmode": line.get("wmode", 0),
                            "runs": translated_runs
                        })

                if translated_lines:
                    translated_blocks.append({
                        "page": page_number,
                        "id": f"{page_number}:{block_index}",
                        "bbox": block["bbox"],
                        "lines": translated_lines
                    })

    finally:
        document.close()

    return translated_blocks