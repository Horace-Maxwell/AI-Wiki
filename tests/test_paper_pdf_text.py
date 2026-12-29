"""Offline regression tests. No external documents or commands are required."""
from pathlib import Path
import sys
from unittest import TestCase, main
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import paper_pdf_text as pdf


class PDFPageNumbers(TestCase):
    file = Path("paper.pdf")

    def test_preserve_layout_and_blank_page_offset(self):
        with patch.object(pdf, "_read", side_effect=["Pages:  3\n", "A  B\n\f\fC\n\f"]) as runner:
            pages = pdf.pages_of_pdf(self.file)
        self.assertEqual(runner.call_count, 2)
        self.assertEqual(pages, ["A  B\n", "", "C\n"])
        self.assertEqual(pdf.with_page_numbers(pages), "=== page 1 ===\nA  B\n\n=== page 3 ===\nC\n\n")

    def test_figure_codes_cannot_create_phantom_pages(self):
        fig = "plot\x00\flegend\n"
        table = "Table on the second page\n"
        responses = ["Title: plots\nPages:  2\n", fig + "\f" + table + "\f", fig + "\f", table + "\f"]
        with patch.object(pdf, "_read", side_effect=responses) as runner:
            pages = pdf.pages_of_pdf(self.file)
        self.assertEqual(pages, ["plot\x00 legend\n", table])
        self.assertIn("=== page 2 ===\n" + table, pdf.with_page_numbers(pages))
        self.assertEqual(runner.call_count, 4)
        for n in (1, 2):
            self.assertEqual(
                runner.call_args_list[n + 1].args[0][2:6],
                ["-f", str(n), "-l", str(n)],
            )

    def test_recover_missing_final_separator(self):
        with patch.object(pdf, "_read", side_effect=["Pages: 2", "f\fs", "f", "s"]):
            self.assertEqual(pdf.pages_of_pdf(self.file), ["f", "s"])

    def test_unavailable_boundaries_do_not_create_evidence(self):
        for output in ["no count", "Pages: 0"]:
            with patch.object(pdf, "_read", return_value=output), self.assertRaises(ValueError):
                pdf.pages_of_pdf(self.file)
        with patch.object(pdf, "_read", side_effect=["Pages: 1", "text", "\f"]), self.assertRaises(ValueError):
            pdf.pages_of_pdf(self.file)


if __name__ == "__main__":
    main()
