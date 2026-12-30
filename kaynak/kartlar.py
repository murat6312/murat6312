# Profil sayfasındaki proje kartlarını üretir: resim/<proje>.webp (oyunlarda hareketli).
# Kullanım: python kaynak/kartlar.py <Barlow Condensed SemiBold .ttf> <Barlow Regular .ttf> <ffmpeg> [proje ...]
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/')
M = os.path.dirname(KOK) + '/'
EN, BOY, TEL, UST = 520, 760, 300, 170          # kart eni, boyu, telefon ekranının eni, ekranın başladığı yer
X, C = (EN - TEL) // 2, 9                       # ekranın solu, çerçeve kalınlığı

KARTLAR = {  # ad, açıklama, zemin, yazı, görüntü (projeler klasörüne göre), videonun üstünden kırpılan, videonun süresi
    'support-agent': ('AI Support Agent', 'Card terminal help for shops', '#10233b', '#ffffff', 'github-profil/kaynak/pos-ekrani-en.png', 0, 0),
    'knockwind': ('Knockwind', 'Wind and block puzzle game', '#1a6fb0', '#ffffff', 'vitrin/medya/knockwind.mp4', 0, 7),
    'legendfolio': ('Legendfolio', 'Famous investors’ stock picks', '#7a5c16', '#ffffff', 'vitrin/medya/legendfolio-2.webp', 0, 0),
    'elastic-connect': ('Elastic Connect', 'Rubber band puzzle game', '#0e4f5c', '#ffffff', 'vitrin/medya/elastic-connect.mp4', 46, 6.8),
    'home-barista': ('Home Barista', 'Coffee lessons at home', '#e9c9a8', '#11151c', 'ev-baristasi/docs/screenshots/16-today-en.png', 0, 0),
    'golden-frame': ('Golden Frame', 'Best photos from your videos', '#3b2fa8', '#ffffff', 'vitrin/medya/golden-frame-3.webp', 0, 0),
}
CUBUK = 22  # durağan ekranların üstündeki saat ve pil satırının boyu, ekranın kendi zemin rengiyle örtülür
yazi_tipi = lambda i, n: ImageFont.truetype(sys.argv[i], n)

def kart(ad, alt, zemin, yazi):
    """Ekranın yeri boş (saydam) bırakılmış kart."""
    W = Image.new('RGBA', (EN, BOY), (0, 0, 0, 0))
    maske = Image.new('L', (EN * 2, BOY * 2), 0)
    d = ImageDraw.Draw(maske); d.rounded_rectangle((0, 0, EN * 2 - 1, BOY * 2 - 1), 56, fill=255)
    zemin_r = Image.new('RGBA', (EN, BOY), zemin)
    cerceve = Image.new('L', maske.size, 0)
    ImageDraw.Draw(cerceve).rounded_rectangle(((X - C) * 2, (UST - C) * 2, (X + TEL + C) * 2 - 1, BOY * 3), 72, fill=255)
    zemin_r.paste('#0a0c10', (0, 0), cerceve.resize((EN, BOY), Image.LANCZOS))
    d.rounded_rectangle((X * 2, UST * 2, (X + TEL) * 2 - 1, BOY * 3), 54, fill=0)
    W.paste(zemin_r, (0, 0)); W.putalpha(maske.resize((EN, BOY), Image.LANCZOS))
    c = ImageDraw.Draw(W)
    f = yazi_tipi(1, 58); assert c.textlength(ad, font=f) < EN - 60
    c.text((EN / 2, 26), ad, font=f, fill=yazi, anchor='ma')
    f = yazi_tipi(2, 29); assert c.textlength(alt, font=f) < EN - 40
    c.text((EN / 2, 101), alt, font=f, fill=yazi, anchor='ma')
    return W

for slug in sys.argv[4:] or KARTLAR:
    ad, alt, zemin, yazi, kaynak, ustten, sure = KARTLAR[slug]
    K = kart(ad, alt, zemin, yazi); cikti = f'{KOK}/resim/{slug}.webp'
    if kaynak.endswith('.mp4'):
        K.save(f'{cikti}.png')
        gor = BOY - UST
        f = (f'[0:v]fps=30,scale={TEL}:{gor + ustten}:force_original_aspect_ratio=increase:flags=lanczos,crop={TEL}:{gor}:(iw-ow)/2:{ustten},format=rgba,pad={EN}:{BOY}:{X}:{UST}:color=black@0[v];'
             f'[v][1:v]overlay=0:0:format=auto,format=yuva420p')
        subprocess.run([sys.argv[3], '-v', 'error', '-y', '-t', str(sure), '-i', M + kaynak, '-i', f'{cikti}.png', '-filter_complex', f,
                        '-an', '-c:v', 'libwebp_anim', '-q:v', '66', '-compression_level', '4', '-loop', '0', cikti], check=True)
        os.remove(f'{cikti}.png')
    else:
        m = Image.open(M + kaynak).convert('RGBA'); m = m.resize((TEL, round(m.height * TEL / m.width)), Image.LANCZOS)
        m.paste(m.getpixel((TEL // 2, 4)), (0, 0, TEL, CUBUK))
        W = Image.new('RGBA', K.size); W.paste(m.crop((0, 0, TEL, BOY - UST)), (X, UST)); W.alpha_composite(K)
        W.save(cikti, quality=88)
    print(slug, os.path.getsize(cikti) // 1024, 'KB')
