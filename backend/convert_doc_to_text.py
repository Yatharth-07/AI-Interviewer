import os
from pathlib import Path

try:
    import PyPDF2
    from docx import Document
except ImportError:
    print("Required packages not installed. Install with:")
    print("pip install PyPDF2 python-docx")
    exit(1)


def convert_pdf_to_text(pdf_path):
    """Convert PDF file to text using PyPDF2."""
    try:
        text = ""
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error converting PDF: {e}")
        return None


def convert_docx_to_text(docx_path):
    """Convert DOCX file to text."""
    try:
        doc = Document(docx_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        print(f"Error converting DOCX: {e}")
        return None


def convert_document(file_path, output_path=None):
    """Convert document to text based on file type."""
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"File not found: {file_path}")
        return False
    
    file_extension = file_path.suffix.lower()
    
    if file_extension == ".pdf":
        text = convert_pdf_to_text(str(file_path))
    elif file_extension == ".docx":
        text = convert_docx_to_text(str(file_path))
    else:
        print(f"Unsupported file format: {file_extension}")
        return False
    
    if text is None:
        return False
    
    # Save to output file
    if output_path is None:
        output_path = file_path.with_suffix(".txt")
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)
    
    print(f"Conversion successful: {output_path}")
    return True


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python convert_doc_to_text.py <input_file> [output_file]")
        print("Supported formats: PDF (.pdf), Word (.docx)")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    convert_document(input_file, output_file)
