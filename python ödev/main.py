import sqlite3
import tkinter as tk
from tkinter import messagebox
from modeller import ilac_olustur
from hesaplamalar import etkilesim_var_mi, uyum_skoru_hesapla

baglanti = sqlite3.connect("ilac_takip.db")
imlec = baglanti.cursor()
imlec.execute("""
CREATE TABLE IF NOT EXISTS kayitlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hasta TEXT, ad TEXT, tur TEXT, etken TEXT, stok INTEGER, doz INTEGER
)
""")
baglanti.commit()


def kaydet_ve_listele():
    hasta = e_hasta.get().strip()
    ad = e_ad.get().strip()
    etken = e_etken.get().strip()
    tur_adi = tur_secimi.get()

    if not hasta or not ad:
        messagebox.showwarning("Eksik Bilgi", "Hasta adı ve ilaç adı giriniz.")
        return
    try:
        stok = int(e_stok.get())
        doz = int(e_doz.get())
    except ValueError:
        messagebox.showerror("Hata", "Stok ve günlük doz sayı olmalıdır.")
        return

    ilac = ilac_olustur(tur_adi, hasta, ad, etken, stok, doz)
    cakisan_ilac = etkilesim_var_mi(imlec, ilac.hasta, ilac.etken)
    uyari = f"\nUyarı: '{cakisan_ilac}' ile aynı etken madde!" if cakisan_ilac else "\nEtkileşim riski yok."

    imlec.execute(
        "INSERT INTO kayitlar (hasta, ad, tur, etken, stok, doz) VALUES (?, ?, ?, ?, ?, ?)",
        (ilac.hasta, ilac.ad, ilac.tur(), ilac.etken, ilac.get_stok(), ilac.gunluk_doz)
    )
    baglanti.commit()
    messagebox.showinfo("Kayıt Tamamlandı", f"{ilac.ad} ({ilac.tur()}) eklendi.{uyari}")
    listeyi_yenile()


def listeyi_yenile():
    liste.delete(0, tk.END)
    imlec.execute("SELECT hasta, ad, tur, etken, stok, doz FROM kayitlar ORDER BY id DESC")
    for hasta, ad, tur_adi, etken, stok, doz in imlec.fetchall():
        nesne = ilac_olustur(tur_adi, hasta, ad, etken, stok, doz)
        skor = uyum_skoru_hesapla(nesne)
        liste.insert(tk.END, f"{nesne.hasta} | {nesne.ad} ({nesne.tur()}) | Stok: {nesne.get_stok()} | {skor}")


pencere = tk.Tk()
pencere.title("Akıllı İlaç ve Reçete Takip")
pencere.geometry("540x380")

tk.Label(pencere, text="Hasta Adı:").grid(row=0, column=0, padx=8, pady=5, sticky="w")
e_hasta = tk.Entry(pencere, width=25); e_hasta.grid(row=0, column=1)

tk.Label(pencere, text="İlaç Adı:").grid(row=1, column=0, padx=8, pady=5, sticky="w")
e_ad = tk.Entry(pencere, width=25); e_ad.grid(row=1, column=1)

tk.Label(pencere, text="Etken Madde:").grid(row=2, column=0, padx=8, pady=5, sticky="w")
e_etken = tk.Entry(pencere, width=25); e_etken.grid(row=2, column=1)

tk.Label(pencere, text="Tür:").grid(row=3, column=0, padx=8, pady=5, sticky="w")
tur_secimi = tk.StringVar(value="Tablet")
tk.OptionMenu(pencere, tur_secimi, "Tablet", "Şurup", "İğne").grid(row=3, column=1, sticky="w")

tk.Label(pencere, text="Kalan Stok:").grid(row=4, column=0, padx=8, pady=5, sticky="w")
e_stok = tk.Entry(pencere, width=25); e_stok.insert(0, "30"); e_stok.grid(row=4, column=1)

tk.Label(pencere, text="Günlük Doz:").grid(row=5, column=0, padx=8, pady=5, sticky="w")
e_doz = tk.Entry(pencere, width=25); e_doz.insert(0, "1"); e_doz.grid(row=5, column=1)

tk.Button(pencere, text="Kaydet", command=kaydet_ve_listele, width=18).grid(row=6, column=1, pady=8)
liste = tk.Listbox(pencere, width=75, height=9)
liste.grid(row=7, column=0, columnspan=2, padx=10, pady=5)

listeyi_yenile()
pencere.mainloop()
baglanti.close()