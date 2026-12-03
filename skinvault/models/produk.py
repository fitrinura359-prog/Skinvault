from abc import ABC, abstractmethod
from datetime import date, timedelta

from exceptions import RoutineConflictError


class ProdukSkincare(ABC):
    """Abstract Base Class untuk seluruh kategori produk skincare."""

    def __init__(
        self,
        kode: str,
        nama: str,
        merek: str,
        harga: float,
        volume_ml: float,
        pao_bulan: int,
        bobot_tekstur: int,  # 1: Cair/Toner, 2: Serum, 3: Gel/Krim, 4: Sunscreen
        bahan_aktif: list[str],
        tanggal_buka: date | None = None,
        sisa_ml: float | None = None,
        lolos_patch_test: bool = False,
    ):
        if pao_bulan <= 0:
            raise ValueError("Masa PAO (bulan) harus lebih dari 0.")
        self.kode = kode.strip().upper()
        self.nama = nama.strip()
        self.merek = merek.strip()
        self.harga = harga          # divalidasi oleh setter
        self.volume_ml = volume_ml  # divalidasi oleh setter
        self.__sisa_ml = float(volume_ml if sisa_ml is None else sisa_ml)
        if self.__sisa_ml < 0:
            raise ValueError("Sisa volume tidak boleh negatif.")
        self.pao_bulan = int(pao_bulan)
        self.bobot_tekstur = int(bobot_tekstur)
        self.bahan_aktif = [b.strip() for b in bahan_aktif if b.strip()]
        self.__tanggal_buka = tanggal_buka
        self.lolos_patch_test = bool(lolos_patch_test)

    # --- ENCAPSULATION ---
    @property
    def harga(self) -> float:
        return self.__harga

    @harga.setter
    def harga(self, nilai: float) -> None:
        if nilai < 0:
            raise ValueError("Harga produk tidak boleh negatif.")
        self.__harga = float(nilai)

    @property
    def volume_ml(self) -> float:
        return self.__volume_ml

    @volume_ml.setter
    def volume_ml(self, nilai: float) -> None:
        if nilai <= 0:
            raise ValueError("Volume bersih produk harus lebih dari 0 ml.")
        self.__volume_ml = float(nilai)

    @property
    def sisa_ml(self) -> float:
        return self.__sisa_ml

    @property
    def tanggal_buka(self) -> date | None:
        return self.__tanggal_buka

    # --- PAO & PATCH TEST ---
    def buka_kemasan(self, tanggal: date | None = None) -> None:
        if self.__tanggal_buka is None:
            self.__tanggal_buka = tanggal or date.today()

    def sisa_hari_pao(self, hari_ini: date | None = None) -> int | None:
        if self.__tanggal_buka is None:
            return None
        batas_pao = self.__tanggal_buka + timedelta(days=self.pao_bulan * 30)
        return (batas_pao - (hari_ini or date.today())).days

    def status_kelayakan(self, hari_ini: date | None = None) -> str:
        if self.__sisa_ml <= 0:
            return "Habis"
        sisa_hari = self.sisa_hari_pao(hari_ini)
        if sisa_hari is None:
            return "Segel (Belum Dibuka)"
        if sisa_hari < 0:
            return "Kedaluwarsa (Lewat PAO)"
        if sisa_hari <= 14:
            return "Segera Habis Masa Pakai"
        return "Aman"

    def sedang_patch_test(self, hari_ini: date | None = None) -> bool:
        """True jika produk baru dibuka < 3 hari. Otomatis lolos setelah 3 hari."""
        if self.lolos_patch_test or self.__tanggal_buka is None:
            return False
        if ((hari_ini or date.today()) - self.__tanggal_buka).days >= 3:
            self.lolos_patch_test = True
            return False
        return True

    # --- STOK & BIAYA ---
    def pakai_produk(self, takaran_ml: float = 1.0) -> None:
        if takaran_ml <= 0:
            raise ValueError("Takaran pemakaian harus lebih dari 0 ml.")
        self.__sisa_ml = round(max(0.0, self.__sisa_ml - takaran_ml), 2)

    def hitung_cost_per_use(self, takaran_ml: float = 1.0) -> float:
        return round(self.__harga * takaran_ml / self.__volume_ml, 2)

    def estimasi_tanggal_habis(
        self, frekuensi: int = 7, takaran_ml: float = 1.0, hari_ini: date | None = None
    ) -> date | None:
        if self.__sisa_ml <= 0 or frekuensi <= 0 or takaran_ml <= 0:
            return None
        sisa_hari = int(self.__sisa_ml / takaran_ml * 7 / frekuensi)
        return (hari_ini or date.today()) + timedelta(days=sisa_hari)

    # --- ABSTRACTION & POLYMORPHISM ---
    def get_kategori(self) -> str:
        return type(self).__name__

    @abstractmethod
    def validasi_rutinitas(self, waktu: str, produk: list["ProdukSkincare"]) -> None:
        """Lempar RoutineConflictError jika produk tidak boleh dipakai pada rutinitas ini."""

    def to_dict(self) -> dict:
        return {
            "kategori": self.get_kategori(),
            "kode": self.kode,
            "nama": self.nama,
            "merek": self.merek,
            "harga": self.__harga,
            "volume_ml": self.__volume_ml,
            "sisa_ml": self.__sisa_ml,
            "pao_bulan": self.pao_bulan,
            "bobot_tekstur": self.bobot_tekstur,
            "bahan_aktif": self.bahan_aktif,
            "tanggal_buka": self.__tanggal_buka.isoformat() if self.__tanggal_buka else None,
            "lolos_patch_test": self.lolos_patch_test,
        }


# --- INHERITANCE ---
class Hydrator(ProdukSkincare):
    def validasi_rutinitas(self, waktu: str, produk: list[ProdukSkincare]) -> None:
        return


class BahanAktifKeras(ProdukSkincare):
    """Induk Exfoliator & Retinoid: hanya malam hari, dan tidak boleh digabung
    dengan produk bahan aktif keras lain dalam satu sesi."""

    def validasi_rutinitas(self, waktu: str, produk: list[ProdukSkincare]) -> None:
        if waktu.strip().lower() == "pagi":
            raise RoutineConflictError(
                f"[{self.nama}] ({self.get_kategori()}) hanya boleh digunakan pada malam hari."
            )
        for item in produk:
            if isinstance(item, BahanAktifKeras) and item.kode != self.kode:
                raise RoutineConflictError(
                    f"Bentrok Bahan Aktif: [{self.nama}] ({self.get_kategori()}) tidak boleh "
                    f"digabung dengan [{item.nama}] ({item.get_kategori()})."
                )


class Exfoliator(BahanAktifKeras):
    pass


class Retinoid(BahanAktifKeras):
    pass


class Sunscreen(ProdukSkincare):
    def __init__(self, *, spf: int = 50, **kwargs):
        if spf <= 0:
            raise ValueError("Nilai SPF harus lebih dari 0.")
        kwargs["bobot_tekstur"] = 4  # selalu langkah layering terakhir
        super().__init__(**kwargs)
        self.spf = int(spf)

    def validasi_rutinitas(self, waktu: str, produk: list[ProdukSkincare]) -> None:
        if waktu.strip().lower() != "pagi":
            raise RoutineConflictError(
                f"[{self.nama}] (Sunscreen SPF {self.spf}) hanya digunakan pada rutinitas pagi hari."
            )

    def to_dict(self) -> dict:
        return {**super().to_dict(), "spf": self.spf}
