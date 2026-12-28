#!/usr/bin/env python3
"""Turns the Plenty Flow pictures (tools/flow-shots/shoot.mjs, PNGs at twice an iPhone's or iPad's size) into the
site's sizes: phone pictures as <name>.webp (460 px wide) and <name>-756.webp, iPad pictures as <name>.webp (1200 px)
and <name>-760.webp.   python3 convert.py <folder of PNGs> <folder for the webp files>"""
import os, sys
from PIL import Image

src, dst = sys.argv[1:3]
os.makedirs(dst, exist_ok=True)
for name in sorted(os.listdir(src)):
    if not name.endswith('.png'):
        continue
    im = Image.open(os.path.join(src, name)).convert('RGB')
    stem = name[:-4]
    sizes = [(1200, ''), (760, '-760')] if im.width > im.height else [(460, ''), (756, '-756')]
    for w, suffix in sizes:
        h = round(im.height * w / im.width)
        im.resize((w, h), Image.LANCZOS).save(os.path.join(dst, stem + suffix + '.webp'), 'WEBP', quality=82, method=6)
    print(name, im.size)
