"""Generate the public media from the actual Qt workbench and synthetic project."""

import argparse
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "docs/media"
NAVY = "#101c30"
INK = "#edf7ff"
MINT = "#62e1bd"
MUTED = "#b3c6dc"
FONTS = Path(os.environ["WINDIR"]) / "Fonts"


def font(size, bold=False):
    return ImageFont.truetype(str(FONTS / ("segoeuib.ttf" if bold else "segoeui.ttf")), size)


def make_logo():
    size = 512
    image = Image.new("RGBA", (size, size))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((2, 2, 510, 510), 106, fill=NAVY)
    # Three inspection marks trace a stylized articulated arm.
    draw.line([(100, 392), (235, 392)], fill=INK, width=28)
    draw.line([(164, 362), (164, 285), (259, 147), (371, 194)], fill=MINT, width=36)
    for x, y in ((164, 285), (259, 147), (371, 194)):
        draw.ellipse((x - 29, y - 29, x + 29, y + 29), fill=NAVY, outline=MINT, width=13)
    draw.line([(371, 223), (371, 266), (349, 291)], fill=INK, width=18)
    draw.line([(371, 266), (393, 291)], fill=INK, width=18)
    draw.line([(299, 367), (334, 399), (405, 327)], fill=INK, width=24)
    return image


def image_from_widget(window):
    from PySide6.QtCore import QBuffer, QIODevice

    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    if not window.grab().save(buffer, "PNG"):
        raise RuntimeError("Qt could not capture the workbench window")
    from io import BytesIO

    return Image.open(BytesIO(bytes(buffer.data()))).convert("RGB")


def capture_steps(settings_dir):
    sys.path.insert(0, str(ROOT))
    from PySide6.QtCore import QSettings, Qt
    from PySide6.QtGui import QFont, QFontDatabase
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QFrame
    from staubli_workbench.gui import MainWindow

    app = QApplication([])
    app.setStyle("Fusion")
    QFontDatabase.addApplicationFont(str(FONTS / "segoeui.ttf"))
    app.setFont(QFont("Segoe UI", 11))
    window = MainWindow(QSettings(str(settings_dir / "capture.ini"), QSettings.Format.IniFormat))
    window.resize(1180, 710)
    window.show()
    app.processEvents()

    def select(name, path):
        window.operations.setCurrentItem(window.operations.findItems(name, Qt.MatchFlag.MatchExactly)[0])
        window.fields["path"].setText(path)
        app.processEvents()

    def run():
        QTest.mouseClick(window.run_button, Qt.MouseButton.LeftButton)
        for _ in range(500):
            app.processEvents()
            if window.worker is None:
                break
            QTest.qWait(10)
        if window.worker is not None or not window.last_result["ok"]:
            raise RuntimeError(window.last_result)
        # Keep host-specific absolute paths out of the public capture.
        def redact(value):
            if isinstance(value, dict):
                return {key: redact(item) for key, item in value.items()}
            if isinstance(value, list):
                return [redact(item) for item in value]
            if isinstance(value, str):
                return value.replace(str(ROOT), "<demo checkout>")
            return value
        window.show_result(redact(window.last_result))
        app.processEvents()

    def frame(title, seconds):
        return title, seconds, image_from_widget(window)

    select("project.inspect", "examples/demo-cell")
    frames = [frame("1   Choose a saved VAL3 project", 3)]
    run()
    assert not window.last_result["data"]["findings"]
    window.tree.expandToDepth(3)
    app.processEvents()
    frames.append(frame("2   Inspect XML metadata and local references", 5))
    select("val3.analyze", "examples/demo-cell/start.pgx")
    frames.append(frame("3   Select the VAL3 program source", 3))
    run()
    programs = window.last_result["data"]["programs"]
    assert [program["name"] for program in programs] == ["start", "reportSample"]
    assert programs[0]["call_candidates"] == ["reportSample"]
    window.tree.expandToDepth(4)
    app.processEvents()
    frames.append(frame("4   Review programs and call candidates", 5))
    screenshot = frames[-1][2]
    window.tabs.setCurrentWidget(window.json_view)
    app.processEvents()
    frames.append(frame("5   Review the machine-readable JSON receipt", 6))
    window.close()
    return screenshot, frames


def make_social(logo, screenshot):
    cover = Image.new("RGB", (1280, 640), NAVY)
    draw = ImageDraw.Draw(cover)
    draw.rectangle((0, 0, 1279, 7), fill=MINT)
    mark = logo.resize((88, 88), Image.Resampling.LANCZOS)
    cover.paste(mark, (66, 81), mark)
    draw.text((65, 192), "Stäubli", font=font(66, True), fill=INK)
    draw.text((65, 265), "Workbench", font=font(66, True), fill=INK)
    draw.text((69, 371), "Inspect SRS and VAL3 projects", font=font(28), fill=MUTED)
    draw.text((69, 418), "Windows desktop + JSON CLI", font=font(27), fill=MINT)
    image = screenshot.resize((662, 398), Image.Resampling.LANCZOS)
    draw.rounded_rectangle((567, 113, 1247, 529), 14, fill="#263a55")
    cover.paste(image, (576, 122))
    return cover


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=Path, help="Owned folder for disposable Qt settings")
    parser.add_argument("--logo-only", action="store_true")
    args = parser.parse_args()
    if not args.logo_only and not args.scratch:
        parser.error("--scratch is required when capturing the UI")
    MEDIA.mkdir(parents=True, exist_ok=True)
    logo = make_logo()
    logo.save(MEDIA / "logo.png", optimize=True)
    logo.save(MEDIA / "logo.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    if args.logo_only:
        return
    os.chdir(ROOT)
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    with TemporaryDirectory(dir=args.scratch) as temp:
        screenshot, frames = capture_steps(Path(temp))
    screenshot.save(MEDIA / "workbench.png", optimize=True)
    cover = make_social(logo, screenshot)
    cover.save(MEDIA / "social-preview.png", optimize=True)
    slides = []
    durations = []
    for caption, seconds, image in frames:
        image.thumbnail((1056, 635), Image.Resampling.LANCZOS)
        slide = Image.new("RGB", (1056, image.height + 100), NAVY)
        draw = ImageDraw.Draw(slide)
        draw.text((22, 12), caption, font=font(27, True), fill=INK)
        slide.paste(image, (0, 56))
        draw.text((22, 66 + image.height), "Synthetic project  ·  Offline inspection", font=font(19), fill=MINT)
        slides.append(slide.quantize(colors=128))
        durations.append(seconds * 1000)
    slides[0].save(MEDIA / "offline-pipeline.gif", save_all=True, append_images=slides[1:],
                   duration=durations, loop=0, optimize=True, disposal=2)


if __name__ == "__main__":
    main()
