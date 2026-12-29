import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import pdfextract


class PdfTextTests(unittest.TestCase):
    def extract(self, *texts):
        pages = [Mock() for _ in texts]
        for page, text in zip(pages, texts):
            page.extract_text.return_value = text
        with TemporaryDirectory() as directory, patch.object(pdfextract, "PdfReader") as reader:
            path = Path(directory) / "minutes.pdf"
            path.touch()
            reader.return_value.pages = pages
            return pdfextract.get_text_from_pdf(path)

    def test_collapses_spaces_tabs_and_nonbreaking_spaces(self):
        self.assertEqual(self.extract("Bauhaus   Weimar\t\tim\u00a0 Mai"), {0: "Bauhaus Weimar im Mai"})

    def test_keeps_line_breaks_and_indentation(self):
        text = "  First  item\r\n    Second   item\n\nThird item"
        self.assertEqual(self.extract(text), {0: "  First item\r\n    Second item\n\nThird item"})

    def test_keeps_empty_pages_and_page_numbers(self):
        self.assertEqual(self.extract("One", "", "Two   words"), {0: "One", 1: "", 2: "Two words"})
