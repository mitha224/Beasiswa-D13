package beasiswa.model;

/** Status siklus hidup sebuah pendaftaran beasiswa. */
public enum ApplicationStatus {
    TERDAFTAR("Terdaftar"),
    TIDAK_LAYAK("Tidak Layak"),
    LAYAK("Layak"),
    DIREKOMENDASIKAN("Direkomendasikan"),
    CADANGAN("Cadangan"),
    TIDAK_LOLOS("Tidak Lolos");

    private final String label;

    ApplicationStatus(String label) { this.label = label; }

    public String getLabel() { return label; }
}
