"""Tam ekran arayüz (Textual): akan günlük, harita ve envanter panelleri, tıklanabilir komutlar."""
import asyncio

from rich.text import Text
from textual.app import App
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.content import Content
from textual.markup import escape
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Static

import motor
import oturum
from motor import BEYAZ, CYAN, KALIN, KIRMIZI, SARI, MAGENTA

EN_KUCUK = (80, 24)
HIZ_ADLARI = {"normal": "Normal", "hizli": "Hızlı", "aninda": "Anında"}
LOGO = """\
 █ █ █ █▀▀ █ █   ▄▀█ █▄ █ ▀█▀ █▀▀
 ▀▄▀ █ █▄█ █ █▄▄ █▀█ █ ▀█  █  ██▄
          N E T W O R K"""


def acilis():
    """Açılış ekranı; motorun ürettiği işlerle aynı biçimde."""
    yield "temizle",
    for metin, bekleme in (
        ("PhoenixBIOS 4.0 Release 6.1\nCopyright 1985-2026 Phoenix Technologies Ltd.\n", 0.3),
        ("CPU: Sanal x86-64 İşlemci 3.2 GHz\nMemory Test: 16384 MB OK\n", 0.3),
        ("GPU: Generic VGA - Initialized\nStorage 0: 512GB SSD - OK\n", 0.5),
    ):
        yield "yaz", metin, BEYAZ, 0.005
        yield "bekle", bekleme
    yield "cubuk", "Network Stack Booting", 1.5
    yield "cubuk", "Decrypting Root File System", 1.2
    yield "yaz", "\nLoading Bootloader...", SARI
    yield "bekle", 0.8


def hiz_etiketi():
    return f"Hız: {HIZ_ADLARI[motor.hiz]}"


class Dugme(Button, can_focus=False):
    """Tıklanınca odağı almaz; yazmaya komut satırında devam edilir."""

    def __init__(self, etiket, **ayarlar):
        super().__init__(Content(etiket), compact=True, **ayarlar)


class YanPanel(Static):
    """Sağdaki kutu; tıklanınca büyür."""

    def on_click(self):
        self.app.push_screen(Buyutec(self.border_title, self.content))


class Buyutec(ModalScreen):
    BINDINGS = [("escape", "dismiss", "Kapat")]

    def __init__(self, baslik, icerik):
        super().__init__()
        self.baslik, self.icerik = baslik, icerik

    def compose(self):
        with Vertical(classes="kutu") as kutu:
            kutu.border_title = self.baslik
            with VerticalScroll():
                yield Static(self.icerik, markup=False)
            yield Button("Kapat", id="kapat", compact=True)

    def on_button_pressed(self):
        self.dismiss()


class Menu(ModalScreen):
    """Ana menü; 'yeni', 'devam' veya 'cikis' döndürür."""

    BINDINGS = [("1", "sec('yeni')"), ("2", "sec('devam')"), ("3", "sec('cikis')"), ("4", "hiz")]

    def compose(self):
        kayit = motor.kayit_yukle()
        self.devam_var = (kayit["bolum"], kayit["alt_bolum"]) > (1, 1)
        with Vertical(classes="kutu"):
            yield Static(Text(LOGO, style="bold cyan"))
            for metin, _ in motor.bildirimleri_al():
                yield Static(Text(metin, style="red"))
            yield Button(Content("[1] Yeni Operasyon Başlat"), id="yeni", compact=True)
            if self.devam_var:
                nokta = f"Bölüm {kayit['bolum']}.{kayit['alt_bolum']}"
                yield Button(Content(f"[2] Operasyona Devam Et ({nokta})"), id="devam", compact=True)
            yield Button(Content("[3] Sistemden Çıkış"), id="cikis", compact=True)
            yield Button(Content(f"[4] {hiz_etiketi()}"), id="hiz", compact=True)

    def action_sec(self, secim):
        if secim != "devam" or self.devam_var:
            self.dismiss(secim)

    def action_hiz(self):
        self.app.hizi_degistir()
        self.query_one("#hiz", Button).label = Content(f"[4] {hiz_etiketi()}")

    def on_button_pressed(self, olay):
        if olay.button.id == "hiz":
            self.action_hiz()
        else:
            self.action_sec(olay.button.id)


class VigilanteApp(App):
    TITLE = "Vigilante: Network"
    BINDINGS = [
        Binding("ctrl+c", "quit", "Çıkış", priority=True),
        Binding("escape", "menu", "Menü"),
    ]
    CSS = """
    #oyun { height: 1fr; }
    #durum { height: 1; padding: 0 1; background: $panel; }
    #govde { height: 1fr; }
    #gunluk { width: 1fr; border: round $primary; padding: 0 1; }
    #gunluk Static { height: auto; }
    .kart { border: round $secondary; padding: 0 1; }
    #yan { width: 32; }
    YanPanel { border: round $primary; }
    #harita { height: 2fr; }
    #envanter { height: 1fr; }
    #parcalar { height: auto; }
    .satir { height: 1; }
    Dugme { min-width: 0; margin-right: 1; }
    #giris { height: 1; margin-top: 1; }
    #istem { width: auto; margin-right: 1; }
    #komut { width: 1fr; }
    #kucuk { display: none; }
    .kucuk #oyun { display: none; }
    .kucuk #kucuk { display: block; width: 1fr; height: 1fr; content-align: center middle; }
    Menu, Buyutec { align: center middle; }
    .kutu { width: 64; height: auto; max-height: 90%; border: round $primary; padding: 1 2; background: $surface; }
    .kutu Button { width: 1fr; margin-top: 1; }
    .kutu VerticalScroll { height: auto; max-height: 14; }
    """

    bekliyor = None  # "girdi", "enter" veya None
    gelecek = None
    gorev = None

    def compose(self):
        with Vertical(id="oyun"):
            yield Static("", id="durum", markup=False)
            with Horizontal(id="govde"):
                yield VerticalScroll(id="gunluk", can_focus=False)
                with Vertical(id="yan"):
                    yield YanPanel("", id="harita", markup=False)
                    yield YanPanel("", id="envanter", markup=False)
            yield Vertical(id="parcalar")
            with Horizontal(id="giris"):
                yield Static("", id="istem", markup=False)
                yield Input(id="komut", compact=True)
            with Horizontal(classes="satir"):
                yield Dugme("Gönder", id="gonder")
                yield Dugme("Sil", id="sil")
                yield Dugme("İpucu", id="ipucu", disabled=True)
                yield Dugme(hiz_etiketi(), id="hizb")
                yield Dugme("Menü", id="menu")
        yield Static(f"Pencereyi büyüt: en az {EN_KUCUK[0]}×{EN_KUCUK[1]} gerekiyor.", id="kucuk")

    def on_mount(self):
        self.query_one("#harita").border_title = "AĞ HARİTASI"
        self.query_one("#envanter").border_title = "ENVANTER"
        self.gunluk = self.query_one("#gunluk", VerticalScroll)
        self.komut = self.query_one("#komut", Input)
        self.komut.focus()
        self.run_worker(self.ana_dongu())

    def on_resize(self, olay):
        kucuk = olay.size.width < EN_KUCUK[0] or olay.size.height < EN_KUCUK[1]
        self.screen_stack[0].set_class(kucuk, "kucuk")

    # --- Akış ---

    async def ana_dongu(self):
        await self.surdur(acilis())
        while True:
            secim = await self.push_screen_wait(Menu())
            if secim == "cikis":
                break
            if secim == "yeni":
                motor.yeni_oyun_baslat()
                nokta = (1, 1)
            else:
                kayit = motor.kayit_yukle()
                nokta = (kayit["bolum"], kayit["alt_bolum"])
            self.gorev = asyncio.create_task(self.oyna(*nokta))
            try:
                await asyncio.wait([self.gorev])  # "Menü" görevi iptal eder
            finally:
                self.gorev.cancel()
            await self.sifirla()
        self.exit()

    async def sifirla(self):
        await self.is_temizle()
        await self.parcalari_diz([])
        for secici in ("#durum", "#istem", "#harita", "#envanter"):
            self.query_exactly_one_main(secici).update("")
        self.komut.value = ""
        self.query_exactly_one_main("#envanter").border_title = "ENVANTER"
        self.query_exactly_one_main("#ipucu").disabled = True
        self.query_exactly_one_main("#gonder").label = Content("Gönder")

    def query_exactly_one_main(self, secici):
        """Menü veya büyüteç açıkken de oyun ekranındaki parçayı bulur."""
        return self.screen_stack[0].query_one(secici)

    async def oyna(self, bolum, alt_bolum):
        try:
            await self.sifirla()
            if await self.surdur(oturum.oyna(bolum, alt_bolum)):
                await self.is_temizle()
                serit = "=" * 45
                await self.is_yaz(f"{serit}\n VIGILANTE PROTOKOLÜ BAŞARIYLA TAMAMLANDI\n{serit}", MAGENTA, 0.01)
                await self.is_enter()
        except Exception as e:
            await self.is_yaz(f"\n[!] KRİTİK ÇÖKME: {e}", KIRMIZI)
            await self.is_yaz("[!] Sistem bağlantısı zorla kesildi.", SARI)
            await self.is_enter()

    async def surdur(self, oyun):
        """Motorun ürettiği işleri ekrana uygular; motorun dönüş değerini verir."""
        yanit = None
        while True:
            try:
                ad, *degerler = oyun.send(yanit)
            except StopIteration as bitis:
                return bitis.value
            yanit = await getattr(self, f"is_{ad}")(*degerler)

    # --- Motorun işleri ---

    async def ekle(self, icerik, **ayarlar):
        parca = Static(icerik, markup=False, **ayarlar)
        await self.gunluk.mount(parca)
        self.gunluk.scroll_end(animate=False)
        return parca

    async def is_temizle(self):
        await self.gunluk.remove_children()

    async def is_bas(self, metin):
        await self.ekle(Text.from_ansi(f"{metin}{BEYAZ}"))

    async def is_yaz(self, metin, renk=BEYAZ, gecikme=0.02):
        tam = Text.from_ansi(f"{renk}{metin}{BEYAZ}")
        satir = await self.ekle("")
        aralik = motor.sure(gecikme)
        if aralik:
            for i in range(1, len(tam)):
                satir.update(tam[:i])
                self.gunluk.scroll_end(animate=False)
                await asyncio.sleep(aralik)
        satir.update(tam)
        self.gunluk.scroll_end(animate=False)

    async def is_cubuk(self, mesaj, saniye=2):
        satir = await self.ekle("")
        for i in range(21):
            satir.update(Text.from_ansi(f"{SARI}{mesaj} [{'#' * i}{' ' * (20 - i)}]{BEYAZ}"))
            await asyncio.sleep(motor.sure(saniye / 20) if i < 20 else 0)
        satir.update(Text.from_ansi(f"{SARI}{mesaj} [{'#' * 20}] TAMAMLANDI{BEYAZ}"))

    async def is_bekle(self, saniye):
        await asyncio.sleep(motor.sure(saniye))

    async def is_kart(self, baslik, satirlar, renk):
        kart = await self.ekle(Text.from_ansi(renk + "\n".join(satirlar) + BEYAZ), classes="kart")
        kart.border_title = escape(baslik)
        self.gunluk.scroll_end(animate=False)

    async def is_panel(self, bilgi):
        self.query_exactly_one_main("#durum").update(Text.from_ansi(
            f"{KALIN}{CYAN}{bilgi['baslik']}{BEYAZ}   HEDEF: {bilgi['hedef']}   BAĞLANTI: {bilgi['baglanti']}"
        ))

    async def is_harita(self, satirlar):
        self.query_exactly_one_main("#harita").update(Text("\n".join(satirlar)))

    async def is_envanter(self, ogeler):
        panel = self.query_exactly_one_main("#envanter")
        panel.border_title = f"ENVANTER ({len(ogeler)})"
        panel.update(Text("\n".join(f"• {oge}" for oge in ogeler) or "Henüz ipucu toplanmadı."))

    async def is_enter(self):
        await self.is_yaz("\n[Devam etmek için ENTER'a bas]...", CYAN, 0)
        gonder = self.query_exactly_one_main("#gonder")
        gonder.label = Content("Devam")
        await self.yanit_bekle("enter")
        gonder.label = Content("Gönder")
        await self.is_temizle()

    async def is_girdi(self, istem, parcalar, ham):
        self.query_exactly_one_main("#istem").update(Text.from_ansi(istem.replace("\n", "")))
        await self.parcalari_diz(parcalar)
        ipucu = self.query_exactly_one_main("#ipucu")
        ipucu.disabled = ham  # parola isteminde "ipucu" parola sayılır
        komut = await self.yanit_bekle("girdi")
        ipucu.disabled = True
        await self.parcalari_diz([])
        self.query_exactly_one_main("#istem").update("")
        if komut or ham:
            await self.ekle(Text.from_ansi(f"{istem}{komut}{BEYAZ}"))
        return komut

    async def yanit_bekle(self, tur):
        self.gelecek = asyncio.get_running_loop().create_future()
        self.bekliyor = tur
        try:
            return await self.gelecek
        finally:
            self.bekliyor = None

    def cevapla(self, deger):
        if self.bekliyor and not self.gelecek.done():
            self.bekliyor = None
            self.gelecek.set_result(deger)

    async def parcalari_diz(self, parcalar):
        """Komut parçalarını pencereye sığan satırlara böler."""
        alan = self.query_exactly_one_main("#parcalar")
        await alan.remove_children()
        satirlar, dolu = [], 0
        for parca in parcalar:
            en = Content(parca).cell_length + 3  # kenar boşlukları ve ara
            if not satirlar or dolu + en > self.size.width:
                satirlar.append([])
                dolu = 0
            dugme = Dugme(parca, classes="parca", variant="primary")
            dugme.parca = parca
            satirlar[-1].append(dugme)
            dolu += en
        for satir in satirlar:
            await alan.mount(Horizontal(*satir, classes="satir"))

    # --- Oyuncu ---

    def gonder(self):
        if self.bekliyor == "enter":
            self.cevapla("")
        elif self.bekliyor == "girdi":
            komut, self.komut.value = self.komut.value, ""
            self.cevapla(komut)

    def on_input_submitted(self):
        self.gonder()

    def on_button_pressed(self, olay):
        dugme = olay.button
        if hasattr(dugme, "parca"):
            self.komut.value = f"{self.komut.value.rstrip()} {dugme.parca}".lstrip()
            self.komut.cursor_position = len(self.komut.value)
        elif dugme.id == "gonder":
            self.gonder()
        elif dugme.id == "sil":
            self.komut.value = ""
        elif dugme.id == "ipucu" and self.bekliyor == "girdi":
            self.cevapla("ipucu")  # yazılanı silmez
        elif dugme.id == "hizb":
            self.hizi_degistir()
        elif dugme.id == "menu":
            self.action_menu()
        self.komut.focus()

    def hizi_degistir(self):
        motor.hiz_degistir()
        for metin, _ in motor.bildirimleri_al():
            self.notify(metin, severity="error", markup=False)
        self.query_exactly_one_main("#hizb").label = Content(hiz_etiketi())

    def action_menu(self):
        if self.gorev and not self.gorev.done():
            self.gorev.cancel()
