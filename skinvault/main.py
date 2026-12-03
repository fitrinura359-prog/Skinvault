from datetime import date
from pathlib import Path
from tkinter import messagebox

import customtkinter as ctk

from exceptions import IngredientBlacklistError, SkinVaultError
from models.user_profile import UserProfile
from services.manager import KELAS_PRODUK, SkinVaultManager

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

FILE_DATA = "data_skinvault.json"
TEKSTUR = ["1 - Cair / Toner", "2 - Serum", "3 - Gel / Krim", "4 - Sunscreen"]

class SkinVaultApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SkinVault — Manajemen Inventaris & Keamanan Rutinitas Skincare")
        self.geometry("1160x730")
        self.minsize(1020, 660)

        self.manager = self._muat_data()
        self.rutinitas_terakhir = []
        self.checkbox_produk: dict[str, ctk.BooleanVar] = {}

        header = ctk.CTkFrame(self, height=64, corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text="SkinVault — Sistem Manajemen & Keamanan Rutinitas Skincare",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(side="left", padx=20, pady=15)
        self.lbl_user = ctk.CTkLabel(header, text="", font=ctk.CTkFont(size=13))
        self.lbl_user.pack(side="right", padx=20)

        tabs = ctk.CTkTabview(self)
        tabs.pack(fill="both", expand=True, padx=16, pady=12)
        self._tab_inventaris(tabs.add("1. Inventaris & PAO"))
        self._tab_rutinitas(tabs.add("2. Smart Layering & Validasi"))
        self._tab_restock(tabs.add("3. Auto-Restock & Anggaran"))
        self._tab_profil(tabs.add("4. Profil Kulit & Blacklist"))

        self._refresh()

    # DATA 
    @staticmethod
    def _muat_data() -> SkinVaultManager:
        if Path(FILE_DATA).exists():
            try:
                return SkinVaultManager.muat_dari_json(FILE_DATA)
            except Exception:
                pass
        user = UserProfile("Fitri Nur Aini", "Sensitif", ["centella asiatica", "alcohol denat", "fragrance"])
        return SkinVaultManager(user, FILE_DATA)

    def _simpan_dan_refresh(self):
        self.manager.simpan_ke_json()
        self._refresh()

    # HELPER UI 
    @staticmethod
    def _judul(parent, teks):
        ctk.CTkLabel(parent, text=teks, font=ctk.CTkFont(size=15, weight="bold")).pack(pady=(12, 8))

    @staticmethod
    def _input(parent, label) -> ctk.CTkEntry:
        ctk.CTkLabel(parent, text=label, anchor="w").pack(fill="x", padx=14)
        entry = ctk.CTkEntry(parent)
        entry.pack(fill="x", padx=14, pady=(0, 5))
        return entry

    @staticmethod
    def _textbox(parent, **pack) -> ctk.CTkTextbox:
        box = ctk.CTkTextbox(parent, font=ctk.CTkFont(size=13))
        box.pack(fill="both", expand=True, **pack)
        return box

    @staticmethod
    def _set_teks(box: ctk.CTkTextbox, teks: str):
        box.delete("1.0", "end")
        box.insert("1.0", teks)

    # INVENTARIS 
    def _tab_inventaris(self, tab):
        wadah = ctk.CTkFrame(tab, fg_color="transparent")
        wadah.pack(fill="both", expand=True, padx=8, pady=8)

        form = ctk.CTkScrollableFrame(wadah, width=340)
        form.pack(side="left", fill="y", padx=(0, 12))
        self._judul(form, "Tambah Produk Baru")

        self.ent_kode = self._input(form, "Kode Produk (mis. P07):")
        self.ent_nama = self._input(form, "Nama Produk:")
        self.ent_merek = self._input(form, "Merek:")

        ctk.CTkLabel(form, text="Kategori Produk:", anchor="w").pack(fill="x", padx=14)
        self.cb_kategori = ctk.CTkComboBox(form, values=list(KELAS_PRODUK), command=self._on_kategori)
        self.cb_kategori.pack(fill="x", padx=14, pady=(0, 6))

        ctk.CTkLabel(form, text="Bobot Tekstur (1=Cair .. 4=Sunscreen):", anchor="w").pack(fill="x", padx=14)
        self.cb_tekstur = ctk.CTkComboBox(form, values=TEKSTUR)
        self.cb_tekstur.pack(fill="x", padx=14, pady=(0, 6))

        self.ent_spf = self._input(form, "Nilai SPF (Khusus Sunscreen, mis. 50):")
        self.ent_spf.insert(0, "50")
        self.ent_spf.configure(state="disabled")

        self.ent_harga = self._input(form, "Harga (Rp):")
        self.ent_vol = self._input(form, "Volume Bersih (ml):")
        self.ent_pao = self._input(form, "Masa PAO (Bulan):")
        self.ent_bahan = self._input(form, "Bahan Aktif (pisahkan koma):")
        self.entri_teks = [self.ent_kode, self.ent_nama, self.ent_merek, self.ent_harga,
                           self.ent_vol, self.ent_pao, self.ent_bahan]

        self.var_buka = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            form, text="Buka kemasan hari ini (mulai Patch Test 72 jam)", variable=self.var_buka
        ).pack(anchor="w", padx=14, pady=6)
        ctk.CTkButton(form, text="+ Simpan ke Inventaris", command=self._aksi_tambah_produk).pack(
            fill="x", padx=14, pady=10
        )

        kanan = ctk.CTkFrame(wadah)
        kanan.pack(side="right", fill="both", expand=True)

        bar = ctk.CTkFrame(kanan, fg_color="transparent")
        bar.pack(fill="x", padx=12, pady=(10, 4))
        ctk.CTkLabel(
            bar, text="Daftar Koleksi Skincare, Status PAO & Cost-Per-Use",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).pack(side="left")
        self.cb_frekuensi = ctk.CTkComboBox(
            bar, width=80, values=["2", "3", "5", "7", "14"], command=lambda _: self._refresh()
        )
        self.cb_frekuensi.set("7")
        self.cb_frekuensi.pack(side="right")
        ctk.CTkLabel(bar, text="Frekuensi Pakai/Minggu:").pack(side="right", padx=(0, 6))

        self.scroll_inv = ctk.CTkScrollableFrame(kanan)
        self.scroll_inv.pack(fill="both", expand=True, padx=10, pady=8)

    def _on_kategori(self, pilihan: str):
        sunscreen = pilihan == "Sunscreen"
        if sunscreen:
            self.cb_tekstur.set(TEKSTUR[3])
        self.cb_tekstur.configure(state="disabled" if sunscreen else "normal")
        self.ent_spf.configure(state="normal" if sunscreen else "disabled")

    def _aksi_tambah_produk(self):
        try:
            kategori = self.cb_kategori.get()
            kwargs = dict(
                kode=self.ent_kode.get(),
                nama=self.ent_nama.get(),
                merek=self.ent_merek.get(),
                harga=float(self.ent_harga.get()),
                volume_ml=float(self.ent_vol.get()),
                pao_bulan=int(self.ent_pao.get()),
                bobot_tekstur=int(self.cb_tekstur.get()[0]),
                bahan_aktif=self.ent_bahan.get().split(","),
                tanggal_buka=date.today() if self.var_buka.get() else None,
            )
            if not all(kwargs[k].strip() for k in ("kode", "nama", "merek")):
                raise ValueError("Kode, Nama, dan Merek produk wajib diisi.")
            if kategori == "Sunscreen":
                kwargs["spf"] = int(self.ent_spf.get() or 50)
            produk = KELAS_PRODUK[kategori](**kwargs)

            try:
                self.manager.tambah_produk(produk)
            except IngredientBlacklistError as err:
                if not messagebox.askyesno(
                    "Peringatan Bahan Pantangan!",
                    f"{err.message}\n\nApakah Anda tetap ingin menyimpan produk ini?",
                ):
                    return
                self.manager.tambah_produk(produk, abaikan=True)

            self._simpan_dan_refresh()
            for ent in self.entri_teks:
                ent.delete(0, "end")
            messagebox.showinfo("Berhasil", f"Produk [{produk.nama}] berhasil ditambahkan.")
        except Exception as e:
            messagebox.showerror("Input Tidak Valid", str(e))

    # SMART LAYERING 
    def _tab_rutinitas(self, tab):
        wadah = ctk.CTkFrame(tab, fg_color="transparent")
        wadah.pack(fill="both", expand=True, padx=8, pady=8)

        kiri = ctk.CTkFrame(wadah, width=380)
        kiri.pack(side="left", fill="y", padx=(0, 12))
        kiri.pack_propagate(False)
        self._judul(kiri, "Pilih Jadwal & Produk")

        self.var_waktu = ctk.StringVar(value="Pagi")
        ctk.CTkSegmentedButton(kiri, values=["Pagi", "Malam"], variable=self.var_waktu).pack(
            fill="x", padx=16, pady=6
        )
        ctk.CTkLabel(kiri, text="Centang produk yang akan dipakai:", anchor="w").pack(
            fill="x", padx=16, pady=(8, 4)
        )
        self.scroll_pilih = ctk.CTkScrollableFrame(kiri)
        self.scroll_pilih.pack(fill="both", expand=True, padx=14, pady=6)

        ctk.CTkButton(kiri, text="Validasi & Susun Urutan Layering", command=self._aksi_susun).pack(
            fill="x", padx=16, pady=(6, 4)
        )
        ctk.CTkButton(
            kiri, text="Gunakan Rutinitas (Potong Stok 1 ml)",
            fg_color="#2E7D32", hover_color="#1B5E20", command=self._aksi_pakai,
        ).pack(fill="x", padx=16, pady=(4, 14))

        kanan = ctk.CTkFrame(wadah)
        kanan.pack(side="right", fill="both", expand=True)
        self._judul(kanan, "Panduan Urutan Layering Tervalidasi")
        self.txt_rutin = self._textbox(kanan, padx=14, pady=(0, 14))

    def _aksi_susun(self):
        waktu = self.var_waktu.get()
        kode = [k for k, var in self.checkbox_produk.items() if var.get()]
        try:
            urutan = self.manager.susun_rutinitas(waktu, kode)
        except SkinVaultError as err:
            self.rutinitas_terakhir = []
            self._set_teks(self.txt_rutin, f"[PERINGATAN KEAMANAN RUTINITAS]\n\n{err.message}")
            messagebox.showwarning("Rutinitas Diblokir", err.message)
            return
        except Exception as err:
            self.rutinitas_terakhir = []
            self._set_teks(self.txt_rutin, "")
            messagebox.showerror("Error", str(err))
            return

        self.rutinitas_terakhir = urutan
        lines = [
            f"=== RUTINITAS {waktu.upper()} TERVALIDASI ===",
            "Status: AMAN (Lolos cek PAO, Patch Test 72 Jam & Kompatibilitas Bahan)\n",
        ]
        for i, p in enumerate(urutan, start=1):
            sisa = p.sisa_hari_pao()
            lines.append(
                f"Step {i} [Tekstur Bobot {p.bobot_tekstur}]: {p.merek} - {p.nama} ({p.get_kategori()})\n"
                f"   • Sisa Volume : {p.sisa_ml:.1f} / {p.volume_ml:.0f} ml\n"
                f"   • Status PAO  : {p.status_kelayakan()} ({f'Sisa {sisa} hari' if sisa is not None else 'Baru dibuka'})\n"
                f"   • Cost/Use    : Rp {p.hitung_cost_per_use():,.0f} / pemakaian\n"
            )
        total = sum(p.hitung_cost_per_use() for p in urutan)
        lines.append(f"Total Estimasi Biaya Sesi Ini: Rp {total:,.0f}")
        self._set_teks(self.txt_rutin, "\n".join(lines))

    def _aksi_pakai(self):
        if not self.rutinitas_terakhir:
            messagebox.showinfo("Info", "Silakan klik 'Validasi & Susun Urutan Layering' terlebih dahulu.")
            return
        self.manager.catat_pemakaian_rutinitas(self.rutinitas_terakhir)
        self._simpan_dan_refresh()
        self._aksi_susun()
        messagebox.showinfo("Tercatat", "Pemakaian berhasil dicatat dan sisa volume diperbarui.")

    # TAB 3 & 4
    def _tab_restock(self, tab):
        self._judul(tab, "Daftar Prioritas Belanja Ulang (Auto-Restock Planner)")
        self.txt_restock = self._textbox(tab, padx=16, pady=10)

    def _tab_profil(self, tab):
        frame = ctk.CTkFrame(tab)
        frame.pack(fill="both", expand=True, padx=16, pady=12)
        self._judul(frame, "Pengaturan Profil Sensitivitas Kulit & Daftar Bahan Pantangan")

        baris = ctk.CTkFrame(frame, fg_color="transparent")
        baris.pack(fill="x", padx=20, pady=6)
        self.ent_pantangan = ctk.CTkEntry(
            baris, placeholder_text="Masukkan nama kandungan pemicu alergi (mis. niacinamide, retinol)..."
        )
        self.ent_pantangan.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(baris, text="+ Tambah Pantangan", width=160, command=self._aksi_tambah_pantangan).pack(
            side="right"
        )
        self.txt_profil = self._textbox(frame, padx=20, pady=14)

    def _aksi_tambah_pantangan(self):
        bahan = self.ent_pantangan.get().strip()
        if bahan:
            self.manager.user.tambah_pantangan(bahan)
            self.ent_pantangan.delete(0, "end")
            self._simpan_dan_refresh()

    # REFRESH TAMPILAN 
    def _refresh(self):
        u = self.manager.user
        self.lbl_user.configure(text=f"Pengguna: {u.nama} | Jenis Kulit: {u.jenis_kulit}")
        self._refresh_inventaris()
        self._refresh_checkbox()

        restock = self.manager.get_daftar_restock()
        if restock["items"]:
            lines = ["=== REKOMENDASI BELANJA ULANG ===\n"]
            lines += [
                f"• [Prioritas {i['prioritas']}] {i['merek']} {i['nama']} ({i['kategori']})\n"
                f"  Alasan : {i['status']}\n"
                f"  Harga  : Rp {i['harga']:,.0f}\n"
                for i in restock["items"]
            ]
            lines.append(f"\nTOTAL ESTIMASI ANGGARAN: Rp {restock['total_anggaran']:,.0f}")
            self._set_teks(self.txt_restock, "\n".join(lines))
        else:
            self._set_teks(self.txt_restock, "Semua produk dalam kondisi Aman dan stok mencukupi.")

        pantangan = "\n".join(f"  {i}. {b}" for i, b in enumerate(u.bahan_pantangan, start=1))
        self._set_teks(
            self.txt_profil,
            f"Nama Pengguna : {u.nama}\nJenis Kulit   : {u.jenis_kulit}\n\n"
            f"Daftar Kandungan Pantangan (Ingredient Blacklist):\n{pantangan or '  (Belum ada)'}",
        )

    def _refresh_inventaris(self):
        for w in self.scroll_inv.winfo_children():
            w.destroy()
        frek = int(self.cb_frekuensi.get())

        for p in self.manager.inventaris.values():
            card = ctk.CTkFrame(self.scroll_inv)
            card.pack(fill="x", padx=6, pady=5)

            sisa = p.sisa_hari_pao()
            if p.tanggal_buka is None:
                patch = "Menunggu Buka Kemasan"
            elif p.sedang_patch_test():
                patch = "Masa Patch Test (<3 hari)"
            else:
                patch = "Lolos Patch Test"
            habis = p.estimasi_tanggal_habis(frekuensi=frek)
            kategori = f"{p.get_kategori()} SPF {p.spf}" if hasattr(p, "spf") else p.get_kategori()

            teks = (
                f"[{p.kode}] {p.merek} — {p.nama} ({kategori})\n"
                f"Status: {p.status_kelayakan()} | Sisa PAO: {f'{sisa} hari' if sisa is not None else 'Belum dibuka'} | {patch}\n"
                f"Stok: {p.sisa_ml:.1f}/{p.volume_ml:.0f} ml | Cost/Use: Rp {p.hitung_cost_per_use():,.0f} | "
                f"Est. Habis ({frek}x/mgg): {habis.isoformat() if habis else '-'}"
            )
            ctk.CTkLabel(card, text=teks, justify="left", anchor="w").pack(side="left", padx=12, pady=8)

            tombol = ctk.CTkFrame(card, fg_color="transparent")
            tombol.pack(side="right", padx=10)
            if p.tanggal_buka is None:
                self._tombol(tombol, "Buka Kemasan", lambda p=p: self._ubah(p.buka_kemasan), "#0277BD", "#01579B")
            elif not p.lolos_patch_test:
                self._tombol(tombol, "Luluskan Patch Test", lambda p=p: self._ubah(setattr, p, "lolos_patch_test", True))
            self._tombol(tombol, "Hapus", lambda k=p.kode: self._ubah(self.manager.hapus_produk, k), "#C62828", "#8E0000")

    @staticmethod
    def _tombol(parent, teks, perintah, warna=None, hover=None):
        opsi = {"fg_color": warna, "hover_color": hover} if warna else {}
        ctk.CTkButton(parent, text=teks, width=130, command=perintah, **opsi).pack(pady=2)

    def _ubah(self, aksi, *args):
        """Jalankan aksi perubahan data, lalu simpan & refresh tampilan."""
        aksi(*args)
        self._simpan_dan_refresh()

    def _refresh_checkbox(self):
        for w in self.scroll_pilih.winfo_children():
            w.destroy()
        self.checkbox_produk.clear()
        for p in self.manager.inventaris.values():
            var = ctk.BooleanVar(value=False)
            self.checkbox_produk[p.kode] = var
            ctk.CTkCheckBox(
                self.scroll_pilih, text=f"[{p.kode}] {p.nama} ({p.get_kategori()})", variable=var
            ).pack(anchor="w", padx=8, pady=4)

if __name__ == "__main__":
    SkinVaultApp().mainloop()