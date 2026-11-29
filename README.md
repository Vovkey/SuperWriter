# SuperWriter

_The machine every kid dreams of_

It's basically a 'homework machine' like you imagine it. It takes samples of your handwriting, takes text input and writes in on a piece of paper in your handwriting.

Of course, the intent of this project is not to endorse academic dishonesty, but to learn about machine learning.

This project was made for hack club terra, which's theme this week was ***_Fantasy_***. I know it's supposed to be dragons and stuff, but this is like a _fantasy_ of a young boy doing homework wishing for a machine doing it for him...

## Install
Python 3.11+
```
python -m venv .venv
source .venv/bin/activate
pip install opencv-python scikit-image scipy matplotlib numpy
```

## Quickstart

You need a printer and A4 paper, a dark pen and a phone or camera. A 3D printer with a pen mounted is only needed for last step. *(If you just want to test it quickly, i've left my test.jpeg and the gcode files in there and your can use https://ncviewer.com/ to test the gcode if you dont have a 3D printer avaialber)*
The superwriter executable has to have config.toml next to it!

**1. Set printer** open config.toml and configure `[printer]` with your printer specs. Leave `z_down` equal to `z_up` for now, so the pen never touches the paper.

**2. Make template**

```
./superwriter template (for dev: python superwriter.py template)
```

This writes `template_page1.pdf`, `template_page2.pdf` and so on. Page 1 is a to m, page 2 is n to z. Start with those two.

**3. fill in** print it out and fill in the templates. Letters with tails (g, j, p, q, y) should line up with the printed line. The faint lines only help you write; the software doesn't need them.
 
**4. Photograph** Lay it on a plain dark surface. Shoot straight from above. Try to get even lighting and no shadows across the paper.

**5. Check alignment**

```
./superwriter check phot.jpg 1 (for dev: python superwriter.py check photo.jpg 1)
```

Open `grid_check.png`. The red boxes must sit on the printed boxes, with your letters inside them. If not, retake the photo or check that you printed at actual size.

**6. Load handwriting**

```
./superwriter ingest photo.jpg 1
./superwriter ingest photo.jpg 2
./superwriter status

(for dev: python superwriter.py ingest photo.jpg 1
python superwriter.py ingest photo.jpg 2     # second sheet
python superwriter.py status)
```
`status` lists every character learned and how many versions of each. Lines like "variant 2: empty, skipped" mean that cell had no detectable ink.
 
**7. Write something.**
 
```
./superwriter write "hello world"

(for dev: python superwriter.py write "hello world")
```

You get `out.gcode` and `gcode_preview.png`. Use `\n` for a new line, `--seed 3` for a different variation, `--out name.gcode` to pick the file name. Change the size with `scale` under `[text]` in `config.toml` (`0.5` is about half size).

**8. Run it on the machine, carefully.**
 
1. `python superwriter.py calibrate --size 20`, then run `calibrate_air.gcode` first. The pen stays raised; watch that the path stays on the bed.
2. Find the touch height by hand: jog Z down in 0.1 mm steps until the pen just touches the paper, and put that Z value in `z_down`.
3. Run `calibrate_square.gcode` and measure the square. It should be 20 mm each way.
4. Write a short text on scrap paper and check that it isn't mirrored or upside down.

***Keep a hand near the power switch for the first runs. (had some _accidents_)***

## Configure
 
Everything is in `config.toml`: printer bed size, pen heights, text size, image settings, template pages. Capitals, digits and punctuation need extra template pages: add strings to `pages` under `[template]`, then run `template` and `ingest` again.
