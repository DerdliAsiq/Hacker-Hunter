"""Arayüzden bağımsız oyun oturumu.

Motorun işlerinden kayıtla ilgili olanları burada yapar, ekran işlerini çağırana bırakır.
Tam ekran arayüz ve testler aynı bu katmanı kullanır.
"""
import motor
import senaryo


def oyna(bolum, alt_bolum):
    """senaryo.oyna gibi sürülür; oyun sonuna ulaşılırsa kaydı siler ve True döndürür.

    Ek olarak ("envanter", ogeler) verir: başta bir kez ve her eklemeden sonra.
    """
    oyun = senaryo.oyna(bolum, alt_bolum)
    yanit = None
    yield "envanter", motor.kayit_yukle()["envanter"]
    while True:
        yield from _bildirimler()
        try:
            ad, *degerler = oyun.send(yanit)
        except StopIteration as bitis:
            if bitis.value:
                motor.yeni_oyun_baslat()  # yoksa "Devam Et" son seçimi yeniden oynatır
            return bitis.value
        yanit = None
        if ad == "kaydet":
            motor.kaydet(*degerler)
        elif ad == "envanter":
            motor.envantere_ekle(*degerler)
            yield "envanter", motor.kayit_yukle()["envanter"]
        elif ad == "envanter_listesi":
            yanit = motor.kayit_yukle()["envanter"]
        else:
            yanit = yield (ad, *degerler)


def _bildirimler():
    for metin, renk in motor.bildirimleri_al():
        yield "yaz", metin, renk
