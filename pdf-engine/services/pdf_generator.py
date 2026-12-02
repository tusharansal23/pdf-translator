import pymupdf
import io
import html


def convert_color(color_value):
    return (
        (color_value >> 16) & 255,
        (color_value >> 8) & 255,
        color_value & 255
    )


def get_font_style(item):
    flags = int(item.get("flags", 0))

    font_weight = "bold" if flags & 16 else "normal"
    font_style = "italic" if flags & 2 else "normal"

    return font_weight, font_style


def get_run_html(run):

    text = run["translated_text"]

    if not text:
        return ""

    red, green, blue = convert_color(run["color"])

    font_weight, font_style = get_font_style(run)

    return (
        f'<span style="'
        f'font-size:{float(run["font_size"])}pt;'
        f'font-weight:{font_weight};'
        f'font-style:{font_style};'
        f'color:rgb({red},{green},{blue});'
        f'white-space:pre-wrap;'
        f'">'
        f'{html.escape(text)}'
        f'</span>'
    )


def get_expanded_block_area(item, all_items, page):

    bbox = pymupdf.Rect(item["bbox"])

    x0 = bbox.x0
    y0 = bbox.y0
    x1 = page.rect.width - 25
    y1 = page.rect.height - 20

    for other in all_items:

        if other is item:
            continue

        other_box = pymupdf.Rect(other["bbox"])

        vertical_overlap = (
            min(bbox.y1, other_box.y1)
            - max(bbox.y0, other_box.y0)
        )

        if (
            other_box.x0 >= bbox.x1
            and vertical_overlap > 0
        ):
            x1 = min(x1, other_box.x0 - 3)

        horizontal_overlap = (
            min(bbox.x1, other_box.x1)
            - max(bbox.x0, other_box.x0)
        )

        if (
            other_box.y0 >= bbox.y1 - 1
            and horizontal_overlap > 0
        ):
            y1 = min(y1, other_box.y0 - 3)

    return pymupdf.Rect(
        x0,
        y0 - 1,
        max(x1, bbox.x1),
        max(y1, bbox.y1)
    )


def build_block_html(item):

    block_box = pymupdf.Rect(item["bbox"])

    html_parts = []
    previous_line_y = None

    for line in item["lines"]:

        line_box = pymupdf.Rect(line["bbox"])

        left_offset = max(
            0,
            line_box.x0 - block_box.x0
        )

        if previous_line_y is None:
            top_offset = 0
        else:
            top_offset = max(
                0,
                line_box.y0 - previous_line_y
            )

        previous_line_y = line_box.y1

        direction = line.get("dir", (1, 0))

        text_direction = (
            "rtl" if direction[0] < 0 else "ltr"
        )

        run_parts = []
        previous_run_box = None

        for run in line["runs"]:

            current_box = pymupdf.Rect(run["bbox"])

            if previous_run_box is not None:

                gap = current_box.x0 - previous_run_box.x1

                if gap > float(run["font_size"]) * 0.15:
                    run_parts.append(" ")

            run_parts.append(get_run_html(run))

            previous_run_box = current_box

        line_content = "".join(run_parts)

        if line_content:

            html_parts.append(
                f'<div style="'
                f'margin-left:{left_offset:.2f}pt;'
                f'margin-top:{top_offset:.2f}pt;'
                f'direction:{text_direction};'
                f'text-align:left;'
                f'line-height:1.15;'
                f'white-space:pre-wrap;'
                f'">'
                f'{line_content}'
                f'</div>'
            )

    return "".join(html_parts)


# --------------------------------------------------
# TABLE HANDLING
# --------------------------------------------------

def detect_tables(page):

    detected = []

    try:
        finder = page.find_tables()

        for table in finder.tables:

            cells = []

            for row in table.rows:

                row_cells = []

                for cell in row.cells:

                    if cell is None:
                        row_cells.append(None)
                    else:
                        row_cells.append(
                            pymupdf.Rect(cell)
                        )

                cells.append(row_cells)

            detected.append({
                "bbox": pymupdf.Rect(table.bbox),
                "cells": cells
            })

    except Exception as error:
        print("Table detection warning:", error)

    return detected


def block_belongs_to_table(item, tables):

    block_box = pymupdf.Rect(item["bbox"])

    center = block_box.tl + (
        block_box.br - block_box.tl
    ) * 0.5

    for table in tables:

        if table["bbox"].contains(center):
            return True

    return False


def collect_cell_lines(cell_rect, page_items):

    runs = []

    for item in page_items:

        for line in item["lines"]:

            for run in line["runs"]:

                run_box = pymupdf.Rect(run["bbox"])

                center_x = (run_box.x0 + run_box.x1) / 2
                center_y = (run_box.y0 + run_box.y1) / 2

                if (
                    cell_rect.x0 <= center_x <= cell_rect.x1
                    and cell_rect.y0 <= center_y <= cell_rect.y1
                ):
                    runs.append({
                        **run,
                        "center_y": center_y
                    })

    runs.sort(
        key=lambda run: (
            run["center_y"],
            run["bbox"][0]
        )
    )

    # Group runs that belong to the same visual line.
    lines = []

    for run in runs:

        placed = False

        for line in lines:

            average_y = sum(
                item["center_y"] for item in line
            ) / len(line)

            tolerance = max(
                2,
                float(run["font_size"]) * 0.35
            )

            if abs(run["center_y"] - average_y) <= tolerance:
                line.append(run)
                placed = True
                break

        if not placed:
            lines.append([run])

    for line in lines:
        line.sort(key=lambda run: run["bbox"][0])

    return lines


def build_cell_html(cell_rect, page_items):

    lines = collect_cell_lines(
        cell_rect,
        page_items
    )

    html_parts = []

    for line in lines:

        if not line:
            continue

        line_html = []
        previous_box = None

        for run in line:

            current_box = pymupdf.Rect(run["bbox"])

            if previous_box is not None:

                gap = current_box.x0 - previous_box.x1

                if gap > float(run["font_size"]) * 0.15:
                    line_html.append(" ")

            line_html.append(get_run_html(run))

            previous_box = current_box

        html_parts.append(
            '<div style="line-height:1.2; white-space:pre-wrap;">'
            + "".join(line_html)
            + '</div>'
        )

    return "".join(html_parts)


def render_tables(page, tables, page_items):

    for table in tables:

        for row in table["cells"]:

            for cell in row:

                if cell is None:
                    continue

                cell_rect = pymupdf.Rect(cell)

                cell_html = build_cell_html(
                    cell_rect,
                    page_items
                )

                if not cell_html:
                    continue

                # Small padding inside each cell.
                text_rect = pymupdf.Rect(
                    cell_rect.x0 + 2,
                    cell_rect.y0 + 2,
                    cell_rect.x1 - 2,
                    cell_rect.y1 - 2
                )

                result = page.insert_htmlbox(
                    text_rect,
                    cell_html,
                    css="""
                        body {
                            margin: 0;
                            padding: 0;
                        }
                    """,
                    scale_low=0.5
                )

                spare_height, scale = result

                if spare_height < 0:

                    print(
                        "Warning: Table cell text did not fit:",
                        cell_rect
                    )


# --------------------------------------------------
# MAIN PDF GENERATOR
# --------------------------------------------------

def generate_translated_pdf(pdf_bytes, translated_blocks):

    document = pymupdf.open(
        stream=io.BytesIO(pdf_bytes),
        filetype="pdf"
    )

    try:

        # STEP 1: Detect tables before modifying the PDF.
        page_tables = {}

        for page_number, page in enumerate(document):

            page_tables[page_number] = detect_tables(page)

        # STEP 2: Remove original text.
        for item in translated_blocks:

            page_number = item["page"]

            if page_number < 0 or page_number >= len(document):
                raise ValueError("Invalid page number")

            page = document[page_number]

            bbox = pymupdf.Rect(item["bbox"])

            page.add_redact_annot(
                bbox,
                fill=False,
                cross_out=False
            )

        # STEP 3: Apply redactions.
        for page in document:

            page.apply_redactions(
                images=0,
                graphics=0,
                text=0
            )

        # STEP 4: Insert translated content.
        for page_number, page in enumerate(document):

            page_items = [
                item for item in translated_blocks
                if item["page"] == page_number
            ]

            tables = page_tables.get(
                page_number,
                []
            )

            # Render ordinary text blocks.
            for item in page_items:

                if block_belongs_to_table(item, tables):
                    continue

                block_html = build_block_html(item)

                if not block_html:
                    continue

                text_rect = get_expanded_block_area(
                    item,
                    page_items,
                    page
                )

                result = page.insert_htmlbox(
                    text_rect,
                    block_html,
                    css="""
                        body {
                            margin: 0;
                            padding: 0;
                        }
                    """,
                    scale_low=0.5
                )

                spare_height, scale = result

                if spare_height < 0:

                    raise ValueError(
                        f"Could not fit translated block "
                        f"on page {page_number + 1}: "
                        f"{item['id']}"
                    )

            # Render detected tables separately.
            if tables:

                render_tables(
                    page,
                    tables,
                    page_items
                )

        # STEP 5: Save PDF.
        output = io.BytesIO()

        document.save(
            output,
            garbage=4,
            deflate=True
        )

        output.seek(0)

        return output

    finally:
        document.close()