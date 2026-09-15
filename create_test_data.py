from docx import Document
import os

def create_populated_docx(template_path, output_path):
    if not os.path.exists(template_path):
        print(f"Template not found: {template_path}")
        return

    doc = Document(template_path)
    
    # Let's populate Table 1 (Part A)
    # Row 0 is header: ['Q. No', 'Questions', 'Marks', 'CO', 'BL']
    # Sample questions for BT1-BT6
    questions = [
        "Define the term recursion in computer science.", # L1
        "Explain the process of function calling in a stack.", # L2
        "Write a C program to find the factorial of a number using recursion.", # L3
        "Compare iterative and recursive approaches for Fibonacci series.", # L4
        "Evaluate the efficiency of recursion in terms of space complexity.", # L5
        "Design a recursive algorithm to solve the Tower of Hanoi problem.", # L6
        "List the basic features of cloud computing.", # L1
        "Describe how virtualization works in cloud environments.", # L2
        "Implement a simple client-server application using sockets.", # L3
        "Illustrate the differences between TCP and UDP protocols." # L2/L4
    ]

    # Find the tables that look like question tables (have COL_QUESTION at index 1)
    for table in doc.tables:
        if len(table.rows) > 1 and table.rows[0].cells[1].text.strip().lower() == "questions":
            for i, q_text in enumerate(questions):
                if i + 1 < len(table.rows):
                    row = table.rows[i + 1]
                    row.cells[1].text = q_text
                    # row.cells[4] (BL) is left empty for the model to fill
    
    doc.save(output_path)
    print(f"Created populated docx at: {output_path}")

if __name__ == "__main__":
    create_populated_docx(
        r"c:\Users\Pragadheesh Pandian\Desktop\BL-Prediction\UG _ QP Format.docx",
        r"c:\Users\Pragadheesh Pandian\Desktop\BL-Prediction\populated_test_paper.docx"
    )
