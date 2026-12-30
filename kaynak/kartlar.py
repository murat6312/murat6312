# Profil sayfasındaki proje kartlarını üretir: resim/<proje>.webp (oyunlarda hareketli).
# Kullanım: python kaynak/kartlar.py <Barlow Condensed SemiBold .ttf> <Barlow Regular .ttf> <ffmpeg> [proje ...]
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/')
M = os.path.dirname(KOK) + '/vitrin/medya/'
EN, BOY, TEL, UST = 520, 760, 300, 176          # kart eni, boyu, telefon ekranının eni, ekranın başladığı yer
X, C = (EN - TEL) // 2, 9                       # ekranın solu, çerçeve kalınlığı

KARTLAR = {  # ad, Türkçe, İngilizce, zemin, yazı, görüntü, videoda başlangıç ve süre
    'knockwind': ('Knockwind', 'Rüzgârla blok uçurma bulmacası', 'Wind and block puzzle', '#1a6fb0', '#ffffff', 'knockwind.mp4', 0, 7),
    'elastic-connect': ('Elastic Connect', 'Lastik ve çivi bulmacası', 'Rubber band puzzle', '#0e4f5c', '#ffffff', 'elastic-connect.mp4', 0, 7),
    'paket-bende': ('Paket Bende', 'Motokurye oyunu', 'Motorcycle courier game', '#f26b21', '#11151c', 'paket-bende.mp4', 0, 6.8),
    'ev-baristasi': ('Ev Baristası', 'Evde kahve dersleri', 'Coffee lessons at home', '#e9c9a8', '#11151c', 'ev-baristasi-1.webp', 0, 0),
    'wakecoach': ('WakeCoach', 'Görev bitmeden susmayan alarm', 'Alarm with wake-up missions', '#2e1f5e', '#ffffff', 'wakecoach.mp4', 0, 7),
    'pos-destek-ajani': ('POS Destek Ajanı', 'Yapay zekâlı müşteri desteği', 'AI support for card terminals', '#10233b', '#ffffff', 'pos-destek-ajani-3.webp', 0, 0),
}
CUBUK = {'wakecoach': 23, 'ev-baristasi': 25, 'pos-destek-ajani': 25}  # üstteki saat ve pil satırının boyu, ekranın kendi zemin rengiyle örtülür
yazi_tipi = lambda i, n: ImageFont.truetype(sys.argv[i], n)

def kart(ad, tr, en, zemin, yazi):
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
    c.text((EN / 2, 22), ad, font=f, fill=yazi, anchor='ma')
    for i, t in enumerate((tr, en)):
        f = yazi_tipi(2, 27 if i == 0 else 24); assert c.textlength(t, font=f) < EN - 40
        renk = tuple(int(yazi[k:k + 2], 16) for k in (1, 3, 5)) + (255 if i == 0 else 205,)
        kat = Image.new('RGBA', W.size); ImageDraw.Draw(kat).text((EN / 2, 90 + i * 33), t, font=f, fill=renk, anchor='ma')
        W.alpha_composite(kat)
    return W

for slug in sys.argv[4:] or KARTLAR:
    ad, tr, en, zemin, yazi, kaynak, bas, sure = KARTLAR[slug]
    K = kart(ad, tr, en, zemin, yazi); cikti = f'{KOK}/resim/{slug}.webp'
    if kaynak.endswith('.mp4'):
        K.save(f'{cikti}.png')
        gor = BOY - UST
        ort = f",drawbox=0:0:iw:{CUBUK[slug]}:0x36285f:fill" if slug in CUBUK else ''
        f = (f'[0:v]fps=30,scale={TEL}:{gor}:force_original_aspect_ratio=increase:flags=lanczos,crop={TEL}:{gor}:(iw-ow)/2:0{ort},format=rgba,pad={EN}:{BOY}:{X}:{UST}:color=black@0[v];'
             f'[v][1:v]overlay=0:0:format=auto,format=yuva420p')
        subprocess.run([sys.argv[3], '-v', 'error', '-y', '-ss', str(bas), '-t', str(sure), '-i', M + kaynak, '-i', f'{cikti}.png', '-filter_complex', f,
                        '-an', '-c:v', 'libwebp_anim', '-q:v', '66', '-compression_level', '4', '-loop', '0', cikti], check=True)
        os.remove(f'{cikti}.png')
    else:
        m = Image.open(M + kaynak).convert('RGBA'); m = m.resize((TEL, round(m.height * TEL / m.width)), Image.LANCZOS)
        m.paste(m.getpixel((TEL // 2, 4)), (0, 0, TEL, CUBUK[slug]))
        W = Image.new('RGBA', K.size); W.paste(m.crop((0, 0, TEL, BOY - UST)), (X, UST)); W.alpha_composite(K)
        W.save(cikti, quality=88)
    print(slug, os.path.getsize(cikti) // 1024, 'KB')
