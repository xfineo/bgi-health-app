from pathlib import Path

from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS = ROOT / "validation" / "visual-screenshots"
FIXED_PAGES = ROOT / "validation" / "rendered_pages" / "full"
OUTPUT = ROOT / "presentation" / "RUNNER_VISUAL_MENTOR_DECK_FIXED.pdf"
PAGE_SIZE = (960.0, 540.0)  # 16:9, matching the source deck's coordinate system.
PAGE_ORDER = [
    *range(1, 23),   # 用户、产品问题、Raw 与最新整体框架
    43, 44,          # Label／Feature 与开跑前模型
    52,              # 跨模式表现预测：F12／F01–F05 协同
    *range(45, 49),  # 运动中、赛后、恢复与目标导航
    28,              # F13 输出语义与失败边界
    *range(23, 28),  # 三种模式与 Raw 映射
    *range(29, 37),  # 当前实现、证据、需求与技术附录
    *range(37, 43),  # 用户预期功能演示
    *range(49, 52),  # 我的想法、已完成工作、Raw 与下一步
]


def main() -> None:
    pages = [SCREENSHOTS / f"page-{number}.png" for number in range(1, 37)]
    pages.extend(FIXED_PAGES / f"page-{number}.png" for number in range(37, 53))
    for number in range(1, 53):
        fixed = FIXED_PAGES / f"page-{number}.png"
        if fixed.is_file():
            pages[number - 1] = fixed
    missing = [str(path) for path in pages if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing rendered pages: {missing}")
    assert len(PAGE_ORDER) == 52 and sorted(PAGE_ORDER) == list(range(1, 53))
    pages = [pages[number - 1] for number in PAGE_ORDER]

    for path in pages:
        with Image.open(path) as image:
            if image.size != (1920, 1080):
                raise ValueError(f"Unexpected page dimensions for {path}: {image.size}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(OUTPUT), pagesize=PAGE_SIZE, pageCompression=1)
    pdf.setTitle("跑者数字镜像：视觉化模型、数据与实现")
    pdf.setAuthor("BGI Runner Task")
    pdf.setSubject(f"{len(pages)} 页固定版式交付稿；由已验证的 1920×1080 页面渲染生成")

    width, height = PAGE_SIZE
    for number, path in enumerate(pages, start=1):
        pdf.drawImage(
            ImageReader(str(path)),
            0,
            0,
            width=width,
            height=height,
            preserveAspectRatio=True,
            anchor="c",
            mask="auto",
        )
        pdf.showPage()
        print(f"Added page {number:02d}: {path.name}")

    pdf.save()
    print(f"Saved: {OUTPUT}")
    print(f"Bytes: {OUTPUT.stat().st_size}")


if __name__ == "__main__":
    main()
