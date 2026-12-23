"""Kawałek mapki w rogu ekranu dla sektora Pogodna, w stylu mapka.py (2 px/m). Wykonywany przez pogodna_wypal.py."""
from PIL import Image as Im_, ImageDraw as Dr_, ImageFilter as Fi_
MS, SS_ = 2, 2; mx0, my0, mx1, my1 = MAPA; mq = lambda p: ((p[0] - mx0) * MS * SS_, (my1 - p[1]) * MS * SS_); KM_ = dict(tlo=(37, 41, 44), pole=(92, 84, 44), ziel=(50, 76, 48), dro=(126, 128, 134), dom=(196, 186, 174), dom5=(255, 190, 92), obr=(14, 16, 20), nap=(255, 255, 255)); FONT_ = arg('--font', '')
mi_ = Im_.new('RGB', (int((mx1 - mx0) * MS * SS_), int((my1 - my0) * MS * SS_)), KM_['tlo']); dm = Dr_.Draw(mi_)
def wiel(G_, c):
    for p in getattr(G_, 'geoms', [G_]):
        if p.geom_type == 'Polygon' and not p.is_empty: dm.polygon([mq(k) for k in p.exterior.coords], fill=c)
wiel(POLE, KM_['pole']); wiel(PAS, KM_['ziel'])
for k in ('dro',):
    for l_, w_m in [(l, 5) for l in BOCZ] + [(l, 3) for l in SERW] + [(o.l, w) for o, w in ((WIE, 4), (WIO, 4.6), (POG, 5), (LIS, 6.4), (PUL, 8))]:
        dm.line([mq(p) for p in l_.coords], fill=KM_[k], width=int(w_m * MS * SS_), joint='curve'); [dm.ellipse([mq(p)[0] - w_m * MS, mq(p)[1] - w_m * MS, mq(p)[0] + w_m * MS, mq(p)[1] + w_m * MS], fill=KM_[k]) for p in l_.coords]
for i_, k in NR.items(): dm.polygon([mq(p) for p in BUD[k].exterior.coords], fill=KM_['dom5'] if i_ == 1496 else KM_['dom'], outline=(110, 100, 92))
mi_ = mi_.resize((mi_.width // SS_, mi_.height // SS_), Im_.LANCZOS)
from PIL import ImageFont as Fo_
def nap(t, x, y, kat, r=18):
    f = Fo_.truetype(str(FONT_), r) if FONT_ else Fo_.load_default(r); b = f.getbbox(t); im = Im_.new('L', (b[2] + 12, b[3] + 12), 0); Dr_.Draw(im).text((6, 6), t, font=f, fill=255, stroke_width=0); ob_ = Im_.new('L', im.size, 0); Dr_.Draw(ob_).text((6, 6), t, font=f, fill=255, stroke_width=3)
    for m_, c in ((ob_, KM_['obr']), (im, KM_['nap'])): m_ = m_.rotate(kat, expand=True, resample=Im_.BICUBIC); mi_.paste(Im_.new('RGB', m_.size, c), (int((x - mx0) * MS - m_.width / 2), int((my1 - y) * MS - m_.height / 2)), m_)
for y in (200, 560, 900): nap('Pułtuska', PUL.pt(tP(y))[0], y, 90)
nap('Pogodna', -300, 1244, -19 + 0); nap('Wiosenna', -355, 1345, 88); nap('Słoneczna', -285, 1190, -18); KM_['nap'] = (255, 214, 120); nap('Dziadkowie', -348, 1233, 0); nap('Kukurydza', -425, 1350, 0)
mi_.save(A / 'pogodna-mapka.webp', quality=86, method=6); print('mapka', mi_.size, (A / 'pogodna-mapka.webp').stat().st_size // 1024, 'KB')
