from pathlib import Path

from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
FIXED = ROOT / "validation" / "rendered_pages" / "full"
BRIEF = ROOT / "validation" / "rendered_pages" / "brief"
OUTPUT = ROOT / "presentation" / "RUNNER_VISUAL_MENTOR_DECK_BRIEF.pdf"
PAGE_SIZE = (960.0, 540.0)
SOURCES = [
    FIXED / "page-1.png",   # 封面
    FIXED / "page-49.png",  # 我的想法
    BRIEF / "page-3.png",   # 用户需求与三种模式
    BRIEF / "page-4.png",   # Raw 维度与优先级
    FIXED / "page-22.png",  # 最新正式整体框架
    FIXED / "page-43.png",  # Label／Feature 时间边界
    FIXED / "page-52.png",  # 跨模式表现预测功能
    BRIEF / "page-7.png",   # F01–F13 模型地图
    FIXED / "page-48.png",  # F11／F13 情景与导航
    FIXED / "page-50.png",  # 我做了什么
    BRIEF / "page-10.png",  # 三模式用户演示
    BRIEF / "page-11.png",  # 目标反算与复盘
    FIXED / "page-51.png",  # Raw 与下一步
]


def main():
    assert len(SOURCES) == 13
    for path in SOURCES:
        if not path.is_file():
            raise FileNotFoundError(path)
        with Image.open(path) as im:
            if im.size != (1920, 1080):
                raise ValueError((path, im.size))

    pdf = canvas.Canvas(str(OUTPUT), pagesize=PAGE_SIZE, pageCompression=1)
    pdf.setTitle("跑者数字镜像｜13 页精简汇报版")
    pdf.setAuthor("BGI Runner Task")
    pdf.setSubject("用户、Raw、模型、真实进度、功能演示与数据需求的精简版")
    width, height = PAGE_SIZE
    for number, path in enumerate(SOURCES, 1):
        pdf.drawImage(ImageReader(str(path)), 0, 0, width=width, height=height,
                      preserveAspectRatio=True, anchor="c", mask="auto")
        pdf.showPage()
        print(f"Added page {number:02d}: {path.parent.name}/{path.name}")
    pdf.save()
    print(f"Saved: {OUTPUT}")
    print(f"Bytes: {OUTPUT.stat().st_size}")


if __name__ == "__main__":
    main()
