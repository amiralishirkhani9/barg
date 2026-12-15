# Barg · برگ

**Turn Persian PDF books into e-books you can actually read.**

![Barg reading a Persian book](docs/images/barg.png)

Barg is a free app for Mac and Windows that converts Persian PDF books,
scanned or digital, into right-to-left EPUB e-books. The text reflows to fit your screen, so you
can read comfortably in Apple Books on a Mac, iPhone or iPad, or on any
e-reader: change the font size, search, highlight and take notes.

## Download

Get the latest version from **[Releases](https://github.com/sallar/barg/releases/latest)**.

### Mac

Download `Barg-<version>-mac.zip`, open it and drag **Barg** to your Applications
folder. You need a Mac with Apple Silicon (M1 or later) and macOS 15 or later.

### Windows

Download `Barg-<version>-windows-setup.exe` and open it. The same installer
works on Intel, AMD and ARM PCs, and installs Barg just for you, without an
administrator password. Barg is then in the Start menu, and you can remove it
from **Settings → Apps** like any other app. Barg is made for Windows 11;
Windows 10 (version 1809 or later) should work too.

The installer isn't signed yet, so Windows says **"Windows protected your
PC"** when you open it. Click **More info**, then **Run anyway**. If your PC
doesn't have the Microsoft Visual C++ Runtime that Barg needs, the installer
offers to get it from Microsoft, and Windows asks for your permission.

![Barg for Windows reading a Persian book, in dark and light mode](docs/images/barg-windows.png)

## How to use it

1. **Open Barg and choose a reading model.** The first time, Barg offers two,
   Bina and Ketab OCR, and downloads the one you choose (20 to 47 MB). This
   happens only once. Each can work better on different books, and you can
   download the other one later in Settings.
2. **Drop a PDF** onto the window, or click **Choose PDF…**
3. **Wait a moment** while Barg reads each page. On a recent Mac, a 120-page
   book takes about 20 seconds. On Windows it depends more on the PC.
4. **Open the book.** The EPUB is saved next to your PDF. On a Mac, click
   **Open in Books**. On Windows, click **Open EPUB** to open it in your e-book
   app.

On a Mac you can also drop a PDF on Barg's icon in the Dock, or open a PDF
with Barg from Finder.

![Barg checking spelling, in dark and light mode](docs/images/barg-light-dark.png)

## What Barg does

- Reads Persian text with a recognition model made for Persian: Bina or
  Ketab OCR, whichever you choose.
- Fixes common misreadings with a spelling check that works offline.
- Rebuilds paragraphs, chapters and headings, with a table of contents.
- Removes page numbers and running headers.
- Turns footnotes into notes you can tap.
- Reads Latin-script names and titles with the text recognition built into
  macOS or Windows.

## Your books stay on your computer

Everything happens on your computer. Barg never uploads your books. The only
things it downloads are the reading models you choose, once each, and only
after you agree.

## What to expect

Barg works best with printed, single-column books. Every book will have a few
mistakes, like a misread word here and there, so keep the original PDF.
Tables, poetry laid out in two columns, handwriting and old manuscripts aren't
supported yet.

## Licence

Barg is free and open source under the [MIT licence](LICENSE).

Barg can read with either of two models, downloaded from their authors when
you accept the model's licence:

- [Bina 0.4 Microscopy](https://huggingface.co/Reza2kn/Bina-0.4-Microscopy) by
  Reza2kn, free for non-commercial use ([CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)).
- [Ketab OCR](https://github.com/iw4p/ketab-ocr) by iw4p, free for any use
  ([Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)).

Credits for everything Barg uses are in [NOTICE.md](NOTICE.md).

## For developers

Barg is a SwiftUI app with its whole pipeline in a Swift package, a WinUI 3
app for Windows with the same pipeline in C#, and a Python prototype that
serves as their reference. Building, releasing, the architecture
and accuracy measurements are in **[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)**.

## Fedora / Linux

A PySide6 GUI port for Fedora (and other Linux desktops) lives in this fork.
Install everything (core + GUI + desktop entry) with one command:

```bash
git clone https://github.com/amiralishirkhani9/barg.git && cd barg && ./install.sh
```

Then launch **برگ** from your app menu, or run `barg`.
