class Ilac:
    def __init__(self, hasta, ad, etken, stok, gunluk_doz):
        self.hasta = hasta
        self.ad = ad
        self.etken = etken.strip().lower()
        self.__stok = int(stok)  # Kapsülleme (private nitelik)
        self.gunluk_doz = max(1, int(gunluk_doz))

    def get_stok(self):
        return self.__stok

    def tur(self):
        return "İlaç"

    def kalan_gun(self):
        return self.__stok // self.gunluk_doz

    def durum_mesaji(self):
        gun = self.kalan_gun()
        if gun <= 3:
            return f"Kritik Stok Uyarısı ({gun} gün)"
        return f"Düzenli Takip ({gun} gün)"


class Tablet(Ilac):
    def tur(self):
        return "Tablet"


class Surup(Ilac):
    def tur(self):
        return "Şurup"


class Igne(Ilac):
    def tur(self):
        return "İğne"


def ilac_olustur(tur_adi, hasta, ad, etken, stok, doz):
    siniflar = {"Tablet": Tablet, "Şurup": Surup, "İğne": Igne}
    sinif = siniflar.get(tur_adi, Ilac)
    return sinif(hasta, ad, etken, stok, doz)