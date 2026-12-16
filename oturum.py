"""Arayüzden bağımsız oyun oturumu.

Motorun işlerinden kayıtla ilgili olanları burada yapar, ekran işlerini çağırana bırakır.
Terminal arayüzü ve testler aynı bu katmanı kullanır.
"""
import motor
import senaryo


def oyna(bolum, alt_bolum):
    """senaryo.oyna gibi sürülür; oyun sonuna ulaşılırsa kaydı siler ve True döndürür."""
    oyun = senaryo.oyna(bolum, alt_bolum)
    yanit = None
    while True:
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
        elif ad == "envanter_listesi":
            yanit = motor.kayit_yukle()["envanter"]
        else:
            yanit = yield (ad, *degerler)
