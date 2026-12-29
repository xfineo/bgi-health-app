from pathlib import Path

from PIL import Image, ImageDraw

from repair_visual_pages import BG, GREEN, ROOT, build_28, font, save

SCREENSHOTS = ROOT / "validation" / "visual-screenshots"
FIXED = ROOT / "validation" / "rendered_pages" / "full"

KICKERS = {
    29: "实现状态｜F01–F13 功能矩阵",
    30: "实现状态｜真实 Raw 替换接口",
    31: "实现状态｜真实证据与占位验证",
    32: "数据需求｜Mentor Raw 清单",
    33: "发布路径｜从 Raw Ready 到 Launch Ready",
}


def patch_kickers():
    for number, kicker in KICKERS.items():
        fixed = FIXED / f"page-{number}.png"
        source = fixed if fixed.is_file() else SCREENSHOTS / f"page-{number}.png"
        im = Image.open(source).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 1920, 100), fill=BG)
        d.text((100, 58), kicker, font=font(25, True), fill=GREEN)
        save(im, number)


if __name__ == "__main__":
    build_28()
    patch_kickers()
