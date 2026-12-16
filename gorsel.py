"""Çerçeveli kutular. Yalnız metin üretir; renk ve ekrana yazma çağırana ait."""
import textwrap

EN_AZ, EN_COK = 52, 76  # çerçevenin iç genişliği; 80 sütunluk terminale sığar


def kart(baslik, satirlar):
    genislik = min(EN_COK, max([EN_AZ, len(baslik) + 4] + [len(s) + 2 for s in satirlar]))
    govde = []
    for satir in satirlar:
        for parca in textwrap.wrap(satir, genislik - 2) or [""]:
            govde.append(f"│ {parca.ljust(genislik - 2)} │")
    ust = f"─ {baslik} ".ljust(genislik, "─")
    return "\n".join([f"┌{ust}┐", *govde, f"└{'─' * genislik}┘"])


def panel(baslik, hedef, baglanti, envanter_sayisi):
    def satir(sol, sag):
        return f"║ {sol}{sag.rjust(EN_AZ - 2 - len(sol))} ║"

    return "\n".join([
        f"╔{'═' * EN_AZ}╗",
        satir(baslik, f"HEDEF: {hedef}"),
        satir(f"ENVANTER: {envanter_sayisi}", f"BAĞLANTI: {baglanti}"),
        f"╚{'═' * EN_AZ}╝",
    ])
