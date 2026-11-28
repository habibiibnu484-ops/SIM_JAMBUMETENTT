-- Struktur tabel pusat mengikuti panduan Neon + Google Colab Jambu Mete NTT.
-- Jalankan di project db_PUSAT_JAMBU_METE apabila tabel belum dibuat.
CREATE TABLE IF NOT EXISTS jambu_mete_pusat (
    kode_wilayah VARCHAR(5) NOT NULL,
    nama_wilayah VARCHAR(50) NOT NULL,
    tahun INT NOT NULL,
    luas_tm_ha DECIMAL(12,2),
    luas_tbm_ha DECIMAL(12,2),
    luas_tt_tr_ha DECIMAL(12,2),
    produksi_ton DECIMAL(14,3),
    produktivitas_kg_ha DECIMAL(10,2),
    produktivitas_hitung DECIMAL(10,2),
    status_data VARCHAR(20),
    updated_at TIMESTAMPTZ,
    PRIMARY KEY (kode_wilayah, tahun)
);

CREATE INDEX IF NOT EXISTS idx_jambu_mete_pusat_tahun
    ON jambu_mete_pusat (tahun);
CREATE INDEX IF NOT EXISTS idx_jambu_mete_pusat_nama
    ON jambu_mete_pusat (nama_wilayah);

-- Opsional: jalankan setelah sinkronisasi Colab untuk mengisi kolom hitung/status.
UPDATE jambu_mete_pusat
SET produktivitas_hitung = ROUND((produksi_ton * 1000 / NULLIF(luas_tm_ha, 0))::numeric, 2),
    status_data = CASE
        WHEN produksi_ton IS NOT NULL
         AND produktivitas_kg_ha IS NOT NULL
         AND luas_tm_ha IS NOT NULL
         AND luas_tbm_ha IS NOT NULL
         AND luas_tt_tr_ha IS NOT NULL
        THEN 'LENGKAP'
        ELSE 'BELUM LENGKAP'
    END;
