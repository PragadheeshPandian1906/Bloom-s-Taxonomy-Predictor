from docx import Document
import sys

def debug_tables(path):
    doc = Document(path)
    for i, table in enumerate(doc.tables):
        print(f"\nTable {i}:")
        for r_idx, row in enumerate(table.rows):
            row_data = []
            for c_idx, cell in enumerate(row.cells):
                paragraphs = [p.text.strip() for p in cell.paragraphs if p.text.strip()]
                text = " | ".join(paragraphs)
                row_data.append(f"C{c_idx}: {text}")
            print(f"  Row {r_idx}: {row_data}")

if __name__ == "__main__":
    file_path = "UG _ QP_Sample.docx"
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    debug_tables(file_path)
