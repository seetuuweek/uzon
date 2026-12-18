import os
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
S = os.environ.get('CB_WORK', os.getcwd()).rstrip('/') + '/'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
import os
J = [
    ('lux', S + 'lux/luxembourg_hungry.mp4', 16.5, ['TINY LUXEMBOURG', 'ATE GERMANY?!']),
    ('ita', S + 'ita/italy_hungry.mp4', 16.5, ['ITALY', 'ATE FRANCE?!']),
]
_X = [
]
for name, vid, t, lines in J:
    fp = S + 'covers/' + name + '_frame.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', vid, '-frames:v', '1', fp], check=True)
    src = Image.open(fp).convert('RGB')
    bg = src.resize((270, 480)).filter(ImageFilter.GaussianBlur(12)).resize((1080, 1920))
    bg = Image.fromarray((np.array(bg).astype(np.float32) * 0.35).astype(np.uint8))
    crop = src.crop((0, 470, 1080, 1170)).resize((1080, 700))
    bg.paste(crop, (0, 760)); im = bg; d = ImageDraw.Draw(im)
    d.rectangle([0, 756, 1080, 760], fill=(255, 214, 40)); d.rectangle([0, 1460, 1080, 1464], fill=(255, 214, 40))
    y = 170
    for j, ln in enumerate(lines):
        fs = 170
        while d.textlength(ln, font=ImageFont.truetype(FB, fs)) > 1000: fs -= 6
        f = ImageFont.truetype(FB, fs); col = (255, 214, 40) if j == len(lines) - 1 else (255, 255, 255)
        d.text((540, y), ln, font=f, fill=col, anchor='mt', stroke_width=12, stroke_fill=(0, 0, 0)); y += int(fs * 1.12)
    im.save(S + 'covers/' + name + '.jpg', quality=90)
# contact sheet
ims = [Image.open(S + 'covers/' + n + '.jpg').resize((240, 427)) for n, *_ in J]
sheet = Image.new('RGB', (240 * len(ims), 427))
for i, x in enumerate(ims): sheet.paste(x, (i * 240, 0))
sheet.save(S + 'covers/sheet23.jpg', quality=85); print('ok')

for n, *_ in J:
    Image.open(S + 'covers/' + n + '.jpg').resize((720, 1280)).save(S + 'covers/up_' + n + '.jpg', quality=88)
