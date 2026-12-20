"""アプリのアイコン（icons/*.png）を作る。元のアイコン（夜空のグラデーションに太陽の玉と輪）を PNG にしたもの。
python tools/make_icons.py"""
import math, os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), '..', 'icons')
S = 4

def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))

def draw(size, maskable):
    n = size * S
    img = Image.new('RGB', (n, n))
    px = img.load()
    c0, c1 = (9, 13, 22), (27, 77, 137)
    for y in range(n):
        for x in range(n):
            px[x, y] = lerp(c0, c1, (x + y) / (2 * n))
    k = 0.78 if maskable else 1.0
    cx = cy = n / 2
    # 光のにじみ
    glow = Image.new('L', (n, n), 0)
    gr = 150 / 512 * n * k
    ImageDraw.Draw(glow).ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=110)
    glow = glow.filter(ImageFilter.GaussianBlur(40 / 512 * n))
    img = Image.composite(Image.new('RGB', (n, n), (253, 224, 120)), img, glow)
    d = ImageDraw.Draw(img)
    ring = 165 / 512 * n * k
    d.ellipse([cx - ring, cy - ring, cx + ring, cy + ring], outline=(120, 140, 170), width=max(2, int(4 / 512 * n)))
    dot = 9 / 512 * n * k
    d.ellipse([cx - dot, cy - ring - dot, cx + dot, cy - ring + dot], fill=(255, 255, 255))
    # 玉（中心を左上にずらした放射グラデーション）
    orb = 110 / 512 * n * k
    hx, hy = cx - orb * 0.35, cy - orb * 0.35
    orb_img = Image.new('RGB', (n, n))
    mask = Image.new('L', (n, n), 0)
    ImageDraw.Draw(mask).ellipse([cx - orb, cy - orb, cx + orb, cy + orb], fill=255)
    op = orb_img.load()
    x0, x1 = int(cx - orb), int(cx + orb) + 1
    for y in range(x0, x1):
        for x in range(x0, x1):
            t = math.hypot(x - hx, y - hy) / (orb * 1.45)
            op[x, y] = lerp((255, 255, 255), (254, 240, 138), t / 0.45) if t < 0.45 else lerp((254, 240, 138), (245, 158, 11), (t - 0.45) / 0.55)
    img = Image.composite(orb_img, img, mask)
    return img.resize((size, size), Image.LANCZOS)

os.makedirs(OUT, exist_ok=True)
draw(192, False).save(os.path.join(OUT, 'icon-192.png'))
draw(512, False).save(os.path.join(OUT, 'icon-512.png'))
draw(512, True).save(os.path.join(OUT, 'maskable-512.png'))
draw(180, False).save(os.path.join(OUT, 'apple-touch-icon.png'))
print('icons ok')
