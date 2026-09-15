from docx import Document
import sys

def dump_tables(path):
    doc = Document(path)
    for i, table in enumerate(doc.tables):
        print(f"\nTable {i}:")
        for j, row in enumerate(table.rows):
            cells = [cell.text.strip() for cell in row.cells]
            print(f"  Row {j}: {cells}")

if __name__ == "__main__":
    dump_tables(r"c:\Users\Pragadheesh Pandian\Desktop\BL-Prediction\UG _ QP Format.docx")
