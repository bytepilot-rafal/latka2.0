"""Mapka sektora w kolorach mapki miasta (wykonywany przez sektor.py): 1 px na metr dla dużych sektorów."""
from PIL import Image as Im_, ImageDraw as Dr_, ImageFont as Fo_
MS, SS_ = 1, 3; mx0, my0, mx1, my1 = MAPA; mq = lambda p: ((p[0] - mx0) * MS * SS_, (my1 - p[1]) * MS * SS_); mi_ = Im_.new('RGB', (int((mx1 - mx0) * MS * SS_), int((my1 - my0) * MS * SS_)), (37, 41, 44)); dm = Dr_.Draw(mi_)
def wiel(P_, kol, obr=None):
    for h in getattr(P_, 'geoms', [P_]):
        if h.geom_type == 'Polygon' and not h.is_empty: dm.polygon([mq(p) for p in h.exterior.coords], fill=kol, outline=obr)
for p in D['las']: wiel(Polygon(p).buffer(0), (40, 58, 42))
wiel(RZEKA, (30, 62, 92))
for G_, k in NAWY: wiel(G_.buffer(.4), {1: (150, 152, 156), 2: (120, 112, 106), 3: (170, 160, 146), 4: (150, 96, 80), 6: (30, 62, 92)}[k])
for b in BUD: wiel(b, (92, 86, 82), (120, 110, 102))
mi_ = mi_.resize((mi_.width // SS_, mi_.height // SS_), Im_.LANCZOS)
for t, x, y, kat, r in NAPISY:
    f = _f(r); b = f.getbbox(t); im = Im_.new('L', (b[2] + 12, b[3] + 12), 0); Dr_.Draw(im).text((6, 6), t, font=f, fill=255); ob_ = Im_.new('L', im.size, 0); Dr_.Draw(ob_).text((6, 6), t, font=f, fill=255, stroke_width=2)
    for m_, c in ((ob_, (24, 26, 28)), (im, (255, 214, 120) if t in ('Hotel Narvil', 'Cicha Zatoka') else (225, 225, 220))): m_ = m_.rotate(kat, expand=True, resample=Im_.BICUBIC); mi_.paste(Im_.new('RGB', m_.size, c), (int((x - mx0) * MS - m_.width / 2), int((my1 - y) * MS - m_.height / 2)), m_)
mi_.save(A / f'{NAZWA}-mapka.webp', quality=86, method=6); print('mapka', mi_.size)
