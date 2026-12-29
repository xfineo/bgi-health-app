from pathlib import Path

from pypdf import PdfReader

from build_visual_pdf import PAGE_ORDER
from build_brief_pdf import SOURCES

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT / "validation" / "rendered_pages"
FULL_PDF = ROOT / "presentation" / "RUNNER_VISUAL_MENTOR_DECK_FIXED.pdf"
BRIEF_PDF = ROOT / "presentation" / "RUNNER_VISUAL_MENTOR_DECK_BRIEF.pdf"


def save_page_image(page, destination: Path) -> None:
    images = list(page.images)
    if len(images) != 1:
        raise ValueError(f"Expected one image per page, found {len(images)}: {destination}")
    image = images[0].image
    if image.size != (1920, 1080):
        raise ValueError(f"Unexpected embedded image size {image.size}: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(destination, optimize=True)


def main() -> None:
    full_reader = PdfReader(FULL_PDF)
    brief_reader = PdfReader(BRIEF_PDF)
    if len(full_reader.pages) != 52 or len(brief_reader.pages) != 13:
        raise ValueError("Unexpected PDF page counts")

    for source_number in sorted(set(PAGE_ORDER)):
        pdf_index = PAGE_ORDER.index(source_number)
        destination = SOURCE_ROOT / "full" / f"page-{source_number}.png"
        save_page_image(full_reader.pages[pdf_index], destination)
        print(f"Restored full page {source_number}: {destination.name}")

    for page, source in zip(brief_reader.pages, SOURCES):
        destination = SOURCE_ROOT / source.parent.name / source.name
        save_page_image(page, destination)
        print(f"Restored brief source: {source.parent.name}/{source.name}")

    full_count = len(list((SOURCE_ROOT / "full").glob("page-*.png")))
    brief_count = len(list((SOURCE_ROOT / "brief").glob("page-*.png")))
    print(f"Full source images: {full_count}")
    print(f"Brief source images: {brief_count}")


if __name__ == "__main__":
    main()
