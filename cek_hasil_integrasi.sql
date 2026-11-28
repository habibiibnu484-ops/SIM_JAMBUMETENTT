-- 1. Pastikan ada 88 baris (22 wilayah x 4 tahun).
SELECT COUNT(*) AS total_baris,
       COUNT(DISTINCT kode_wilayah) AS jumlah_wilayah,
       MIN(tahun) AS tahun_awal, MAX(tahun) AS tahun_akhir
FROM jambu_mete_pusat;

-- 2. Rekap produksi dan produktivitas tertimbang per tahun.
SELECT tahun,
       SUM(produksi_ton) AS produksi_ton,
       SUM(luas_tm_ha) AS luas_tm_ha,
       ROUND((SUM(produksi_ton) * 1000 / NULLIF(SUM(luas_tm_ha), 0))::numeric, 2)
           AS produktivitas_tertimbang_kg_ha
FROM jambu_mete_pusat
GROUP BY tahun
ORDER BY tahun;

-- 3. Periksa baris yang belum lengkap.
SELECT kode_wilayah, nama_wilayah, tahun
FROM jambu_mete_pusat
WHERE produksi_ton IS NULL
   OR produktivitas_kg_ha IS NULL
   OR luas_tm_ha IS NULL
   OR luas_tbm_ha IS NULL
   OR luas_tt_tr_ha IS NULL
ORDER BY nama_wilayah, tahun;
