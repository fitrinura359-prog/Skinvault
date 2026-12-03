import json
from datetime import date

from exceptions import ExpiredProductError, IngredientBlacklistError, RoutineConflictError
from models.produk import BahanAktifKeras, Exfoliator, Hydrator, ProdukSkincare, Retinoid, Sunscreen
from models.user_profile import UserProfile

KELAS_PRODUK = {k.__name__: k for k in (Hydrator, Exfoliator, Retinoid, Sunscreen)}
STATUS_PERLU_RESTOCK = {
    "Habis": "Tinggi",
    "Kedaluwarsa (Lewat PAO)": "Tinggi",
    "Segera Habis Masa Pakai": "Sedang",
}

class SkinVaultManager:
    """Service / Controller utama aplikasi SkinVault."""

    def __init__(self, user: UserProfile, file_path: str = "data_skinvault.json"):
        self.user = user
        self.file_path = file_path
        self.inventaris: dict[str, ProdukSkincare] = {}

    def tambah_produk(self, produk: ProdukSkincare, abaikan: bool = False) -> list[str]:
        if produk.kode in self.inventaris:
            raise ValueError(f"Kode produk '{produk.kode}' sudah terdaftar di inventaris.")
        terlarang = self.user.cek_bahan_terlarang(produk.bahan_aktif)
        if terlarang and not abaikan:
            raise IngredientBlacklistError(
                f"Produk [{produk.nama}] mengandung bahan pantangan pengguna: {', '.join(terlarang)}."
            )
        self.inventaris[produk.kode] = produk
        return terlarang

    def hapus_produk(self, kode: str) -> None:
        self.inventaris.pop(kode.strip().upper(), None)

    def susun_rutinitas(
        self, waktu: str, kode: list[str], hari_ini: date | None = None
    ) -> list[ProdukSkincare]:
        hari_ini = hari_ini or date.today()
        if not kode:
            raise RoutineConflictError("Pilih minimal satu produk untuk menyusun rutinitas.")

        terpilih = []
        for k in kode:
            k = k.strip().upper()
            if k not in self.inventaris:
                raise KeyError(f"Produk dengan kode '{k}' tidak ditemukan.")
            terpilih.append(self.inventaris[k])

        # Cek PAO & stok
        for p in terpilih:
            status = p.status_kelayakan(hari_ini)
            if status == "Kedaluwarsa (Lewat PAO)":
                raise ExpiredProductError(
                    f"Produk [{p.nama}] sudah melewati batas PAO dan tidak aman digunakan!"
                )
            if status == "Habis":
                raise RoutineConflictError(
                    f"Stok [{p.nama}] sudah habis (0 ml). Masukkan ke daftar restock."
                )

        # Patch test < 3 hari tidak boleh digabung dengan bahan aktif keras
        if len(terpilih) > 1 and any(isinstance(p, BahanAktifKeras) for p in terpilih):
            for p in terpilih:
                if p.sedang_patch_test(hari_ini):
                    raise RoutineConflictError(
                        f"Mode Patch Test 72 Jam: [{p.nama}] baru dibuka < 3 hari, "
                        f"dilarang digabung dengan produk Exfoliator/Retinoid."
                    )

        # Validasi polimorfik tiap produk
        for p in terpilih:
            p.validasi_rutinitas(waktu, terpilih)

        # Urutkan dari tekstur paling cair (1) ke paling pekat (4)
        return sorted(terpilih, key=lambda p: p.bobot_tekstur)

    def catat_pemakaian_rutinitas(self, daftar: list[ProdukSkincare], takaran_ml: float = 1.0) -> None:
        for p in daftar:
            p.buka_kemasan()  # tidak berefek jika sudah dibuka
            p.pakai_produk(takaran_ml)

    def get_daftar_restock(self, hari_ini: date | None = None) -> dict:
        items = [
            {
                "kode": p.kode,
                "nama": p.nama,
                "merek": p.merek,
                "kategori": p.get_kategori(),
                "status": status,
                "prioritas": STATUS_PERLU_RESTOCK[status],
                "harga": p.harga,
            }
            for p in self.inventaris.values()
            if (status := p.status_kelayakan(hari_ini)) in STATUS_PERLU_RESTOCK
        ]
        items.sort(key=lambda x: x["prioritas"] != "Tinggi")  # Tinggi dulu
        return {"items": items, "total_anggaran": sum(i["harga"] for i in items)}

    def simpan_ke_json(self) -> None:
        payload = {
            "user": {
                "nama": self.user.nama,
                "jenis_kulit": self.user.jenis_kulit,
                "bahan_pantangan": self.user.bahan_pantangan,
            },
            "inventaris": [p.to_dict() for p in self.inventaris.values()],
        }
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    @classmethod
    def muat_dari_json(cls, file_path: str = "data_skinvault.json") -> "SkinVaultManager":
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        manager = cls(UserProfile(**data["user"]), file_path)
        for item in data.get("inventaris", []):
            kelas = KELAS_PRODUK[item.pop("kategori")]
            tgl = item.get("tanggal_buka")
            item["tanggal_buka"] = date.fromisoformat(tgl) if tgl else None
            produk = kelas(**item)
            manager.inventaris[produk.kode] = produk
        return manager
