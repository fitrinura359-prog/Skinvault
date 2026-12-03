from dataclasses import dataclass, field

def _norm(teks: str) -> str:
    return teks.strip().lower()

@dataclass
class UserProfile:
    nama: str
    jenis_kulit: str
    bahan_pantangan: list[str] = field(default_factory=list)

    def tambah_pantangan(self, bahan: str) -> None:
        bahan = _norm(bahan)
        if bahan and bahan not in self.bahan_pantangan:
            self.bahan_pantangan.append(bahan)

    def hapus_pantangan(self, bahan: str) -> None:
        bahan = _norm(bahan)
        if bahan in self.bahan_pantangan:
            self.bahan_pantangan.remove(bahan)

    def cek_bahan_terlarang(self, bahan: list[str]) -> list[str]:
        return sorted({_norm(b) for b in self.bahan_pantangan} & {_norm(b) for b in bahan})
