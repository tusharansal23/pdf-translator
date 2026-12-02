import pymupdf

pdf_path = "test.pdf"

doc = pymupdf.open(pdf_path)

for page_number, page in enumerate(doc):

    print(f"\nPAGE {page_number + 1}")

    tables = page.find_tables()

    print("Tables found:", len(tables.tables))

    for table_index, table in enumerate(tables.tables):

        print(f"\nTable {table_index + 1}")
        print("Rows:", table.row_count)
        print("Columns:", table.col_count)

        for row in table.rows:
            print(row.cells)

doc.close()