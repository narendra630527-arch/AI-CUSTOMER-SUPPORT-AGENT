"""
Document Loader module supporting Markdown (.md), Text (.txt), and PDF (.pdf) files.
"""
import os
from typing import List, Dict, Any

class DocumentLoader:
    def __init__(self, docs_dir: str):
        self.docs_dir = docs_dir

    def load_documents(self) -> List[Dict[str, Any]]:
        """
        Scans docs_dir for supported files (.md, .txt, .pdf) and returns list of document dicts.
        """
        documents = []
        if not os.path.exists(self.docs_dir):
            print(f"Warning: Directory {self.docs_dir} does not exist.")
            return documents

        for root, _, files in os.walk(self.docs_dir):
            for file in files:
                file_path = os.path.join(root, file)
                ext = os.path.splitext(file)[1].lower()
                
                content = ""
                if ext in [".md", ".txt"]:
                    content = self._read_text_file(file_path)
                elif ext == ".pdf":
                    content = self._read_pdf_file(file_path)
                else:
                    continue

                if content and content.strip():
                    documents.append({
                        "file_name": file,
                        "file_path": file_path,
                        "extension": ext,
                        "content": content.strip()
                    })

        return documents

    def _read_text_file(self, path: str) -> str:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            print(f"Error reading text file {path}: {e}")
            return ""

    def _read_pdf_file(self, path: str) -> str:
        try:
            import pypdf
            reader = pypdf.PdfReader(path)
            text_parts = [page.extract_text() for page in reader.pages if page.extract_text()]
            return "\n".join(text_parts)
        except ImportError:
            print(f"pypdf not installed. Falling back to basic binary extraction for {path}")
            try:
                with open(path, "rb") as f:
                    content = f.read().decode("latin1", errors="ignore")
                    return content
            except Exception:
                return ""
        except Exception as e:
            print(f"Error reading PDF file {path}: {e}")
            return ""
