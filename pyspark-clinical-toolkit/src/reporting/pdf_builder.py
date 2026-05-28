"""PDF report builder for clinical outputs."""
from fpdf import FPDF
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class ClinicalPDFReport(FPDF):
    """Builds multi-page clinical PDF reports."""

    def __init__(self, title: str = "Clinical Report") -> None:
        super().__init__()
        self.title = title

    def header(self) -> None:
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 8, self.title, new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(2)

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def add_text_section(self, heading: str, body: str) -> None:
        """Add a text section with heading."""
        self.add_page()
        self.set_font("Helvetica", "B", 12)
        self.cell(0, 10, heading, new_x="LMARGIN", new_y="NEXT")
        self.set_font("Courier", "", 8)
        self.multi_cell(0, 4, body)

    def add_image_page(self, image_path: str, caption: str = "") -> None:
        """Add a full-page image (e.g., a box plot)."""
        self.add_page("L")
        if Path(image_path).exists():
            self.image(image_path, x=10, y=20, w=270)
        if caption:
            self.set_y(-25)
            self.set_font("Helvetica", "I", 9)
            self.cell(0, 10, caption, align="C")

    def save(self, output_path: str) -> str:
        """Save the PDF report."""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        self.alias_nb_pages()
        self.output(output_path)
        logger.info(f"PDF report saved: {output_path}")
        return output_path
