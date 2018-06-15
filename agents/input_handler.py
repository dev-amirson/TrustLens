import os
import docx
from pypdf import PdfReader

def extract_text(file_path: str) -> str:

    _, file_extension = os.path.splitext(file_path)
    file_extension = file_extension.lower()

    if file_extension == ".txt":
        with open(file_path, "r") as f:
            return f.read()
    elif file_extension == ".docx":
        doc = docx.Document(file_path)
        return "\n".join([paragraph.text for paragraph in doc.paragraphs])
    elif file_extension == ".pdf":
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text
    else:
        raise ValueError(f"Unsupported file type: {file_extension}")
