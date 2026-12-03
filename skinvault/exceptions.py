class SkinVaultError(Exception):
    """Base exception untuk pelanggaran aturan bisnis SkinVault."""

    @property
    def message(self) -> str:
        return str(self)


class IngredientBlacklistError(SkinVaultError):
    """Produk mengandung bahan yang masuk daftar pantangan pengguna."""


class RoutineConflictError(SkinVaultError):
    """Bentrok bahan aktif, salah waktu pemakaian, atau pelanggaran Patch Test 72 jam."""


class ExpiredProductError(SkinVaultError):
    """Produk sudah melewati batas PAO."""
