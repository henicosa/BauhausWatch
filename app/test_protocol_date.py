import unittest
from io import BytesIO
from unittest.mock import patch

import pdfextract


class ProtocolDateTests(unittest.TestCase):
    def extract_date(self, text):
        with patch("pdfextract.open", return_value=BytesIO()), patch.object(pdfextract, "PdfReader") as reader:
            reader.return_value.pages[0].extract_text.return_value = text
            return pdfextract.get_protocol_date_from_pdf_file("minutes.pdf")

    def test_whitespace_in_dates(self):
        for text, expected in [
            ("12.\nOktober 2022", "12.10.2022"),
            ("12 April\t2022", "12.04.2022"),
            ("12.10.\n2022", "12.10.2022"),
            ("1.\n11.2022", "01.11.2022"),
            ("1.11.2022", "01.11.2022"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(self.extract_date(text), expected)

    def test_earliest_date_in_the_text_wins(self):
        self.assertEqual(self.extract_date("12. März\n2022\n01.01.2021"), "12.03.2022")

    def test_invalid_date_stays_unknown(self):
        self.assertEqual(self.extract_date("31.\n02.2022"), "Datum unbekannt")

    def test_pdf_is_closed_if_reading_fails(self):
        stream = BytesIO()
        with patch("pdfextract.open", return_value=stream), patch.object(pdfextract, "PdfReader", side_effect=OSError):
            with self.assertRaises(OSError):
                pdfextract.get_protocol_date_from_pdf_file("minutes.pdf")
        self.assertTrue(stream.closed)
