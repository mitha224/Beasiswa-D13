package beasiswa.model;

/** Jenis dokumen persyaratan beasiswa. */
public enum DocumentType {
    KTM("Kartu Tanda Mahasiswa"),
    TRANSKRIP("Transkrip Nilai"),
    SKTM("Surat Keterangan Tidak Mampu / Slip Gaji Orang Tua"),
    REKOMENDASI("Surat Rekomendasi"),
    ESAI("Esai Motivasi");

    private final String label;

    DocumentType(String label) { this.label = label; }

    public String getLabel() { return label; }
}
