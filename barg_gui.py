#!/usr/bin/env python3
"""Barg for Fedora/Linux — Persian PDF to RTL EPUB, GUI front-end.

Port of https://github.com/sallar/barg (MIT). The conversion core is the
upstream `pdf2epub` package, reused unchanged; this file only adds a
PySide6 desktop UI in the spirit of the original Mac/Windows apps.
"""
import io
import re
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, QUrl
from PySide6.QtGui import QDesktopServices, QDragEnterEvent, QDropEvent, QIcon
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QLabel, QMainWindow,
    QProgressBar, QPushButton, QVBoxLayout, QWidget,
)

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR))


class _StderrTap(io.TextIOBase):
    """Forward upstream's 'OCR page i/total' stderr prints as progress."""

    def __init__(self, emit):
        self._emit = emit
        self._buf = ""

    def write(self, text):
        self._buf += text
        for m in re.finditer(r"OCR page (\d+)/(\d+)", self._buf):
            self._emit(int(m.group(1)), int(m.group(2)))
        if len(self._buf) > 4096:
            self._buf = self._buf[-512:]
        return len(text)


class ConvertWorker(QThread):
    progress = Signal(int, int)          # page, total
    stage = Signal(str)
    done = Signal(str)                   # epub path
    failed = Signal(str)

    def __init__(self, pdf: Path, reader: str):
        super().__init__()
        self.pdf = pdf
        self.reader = reader

    def run(self):
        old_stderr = sys.stderr
        try:
            from pdf2epub.epub import write_epub
            from pdf2epub.layout import analyze
            from pdf2epub.ocr import ocr_pdf, render_pages
            from pdf2epub.pipeline import clean

            self.stage.emit("در حال خواندن صفحه‌ها…")
            sys.stderr = _StderrTap(lambda i, t: self.progress.emit(i, t))
            ocr = ocr_pdf(self.pdf, dpi=200, reader=self.reader)
            sys.stderr = old_stderr

            self.stage.emit("در حال مرتب‌کردن متن…")
            clean(ocr, self.pdf, spelling=True)
            blocks = analyze(ocr)
            title = next((b.plain_text for b in blocks if b.kind == "title"),
                         self.pdf.stem)
            cover = None
            try:
                _, image = next(render_pages(self.pdf, dpi=110))
                buf = io.BytesIO()
                image.save(buf, "PNG", optimize=True)
                cover = buf.getvalue()
            except Exception:
                pass
            out = self.pdf.with_suffix(".epub")
            write_epub(blocks, out, title=title, author="", cover_png=cover)
            self.done.emit(str(out))
        except Exception as exc:  # surface, don't crash the UI
            self.failed.emit(str(exc))
        finally:
            sys.stderr = old_stderr


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("برگ · Barg")
        self.setLayoutDirection(Qt.RightToLeft)
        self.resize(520, 420)
        icon = APP_DIR / "barg.png"
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))
        self.setAcceptDrops(True)
        self.pdf: Path | None = None
        self.worker: ConvertWorker | None = None

        title = QLabel("کتاب PDF فارسی را به کتاب الکترونیکی تبدیل کن")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 17px; font-weight: bold;")

        self.drop_label = QLabel("فایل PDF را اینجا رها کن\nیا با دکمهٔ زیر انتخابش کن")
        self.drop_label.setAlignment(Qt.AlignCenter)
        self.drop_label.setStyleSheet(
            "border: 2px dashed palette(mid); border-radius: 12px;"
            "padding: 36px; font-size: 15px;")

        self.choose_btn = QPushButton("انتخاب PDF…")
        self.choose_btn.clicked.connect(self.choose_pdf)

        self.model_box = QComboBox()
        self.model_box.addItem("مدل خواندن: بینا (Bina)", "bina")
        self.model_box.addItem("مدل خواندن: کتاب (Ketab OCR)", "ketab")

        self.convert_btn = QPushButton("تبدیل به EPUB")
        self.convert_btn.setEnabled(False)
        self.convert_btn.clicked.connect(self.start_convert)

        self.progress = QProgressBar()
        self.progress.setVisible(False)

        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setWordWrap(True)

        self.open_btn = QPushButton("باز کردن EPUB")
        self.open_btn.setVisible(False)
        self.open_btn.clicked.connect(self.open_epub)
        self.epub_path: str | None = None

        layout = QVBoxLayout()
        for w in (title, self.drop_label, self.choose_btn, self.model_box,
                  self.convert_btn, self.progress, self.status, self.open_btn):
            layout.addWidget(w)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

    # -- file picking / drag & drop -------------------------------------
    def set_pdf(self, path: str):
        p = Path(path)
        if p.suffix.lower() != ".pdf" or not p.exists():
            self.status.setText("فقط فایل PDF قبول است.")
            return
        self.pdf = p
        self.drop_label.setText(p.name)
        self.convert_btn.setEnabled(True)
        self.open_btn.setVisible(False)
        self.status.setText("")

    def choose_pdf(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "انتخاب کتاب PDF", str(Path.home()), "PDF (*.pdf)")
        if path:
            self.set_pdf(path)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            self.set_pdf(urls[0].toLocalFile())

    # -- conversion ------------------------------------------------------
    def start_convert(self):
        if not self.pdf:
            return
        self.convert_btn.setEnabled(False)
        self.choose_btn.setEnabled(False)
        self.open_btn.setVisible(False)
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)  # busy until first page report
        self.status.setText("در حال آماده‌سازی مدل خواندن…")
        self.worker = ConvertWorker(self.pdf, self.model_box.currentData())
        self.worker.progress.connect(self.on_progress)
        self.worker.stage.connect(self.status.setText)
        self.worker.done.connect(self.on_done)
        self.worker.failed.connect(self.on_failed)
        self.worker.start()

    def on_progress(self, page: int, total: int):
        self.progress.setRange(0, total)
        self.progress.setValue(page)
        self.status.setText(f"صفحهٔ {page} از {total} خوانده شد…")

    def on_done(self, epub: str):
        self.epub_path = epub
        self.progress.setVisible(False)
        self.status.setText(f"تمام شد! کتاب الکترونیکی کنار PDF ساخته شد:\n{epub}")
        self.open_btn.setVisible(True)
        self.convert_btn.setEnabled(True)
        self.choose_btn.setEnabled(True)

    def on_failed(self, message: str):
        self.progress.setVisible(False)
        self.status.setText(f"خطا: {message}")
        self.convert_btn.setEnabled(True)
        self.choose_btn.setEnabled(True)

    def open_epub(self):
        if self.epub_path:
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.epub_path))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Barg")
    app.setLayoutDirection(Qt.RightToLeft)
    win = MainWindow()
    win.show()
    if len(sys.argv) > 1:  # barg book.pdf
        win.set_pdf(sys.argv[1])
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
