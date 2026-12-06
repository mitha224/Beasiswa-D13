package beasiswa.model;

/** Tingkat prestasi beserta poin dasarnya. */
public enum AchievementLevel {
    SEKOLAH("Sekolah/Prodi", 5),
    KOTA("Kota/Kabupaten", 10),
    PROVINSI("Provinsi", 20),
    NASIONAL("Nasional", 35),
    INTERNASIONAL("Internasional", 50);

    private final String label;
    private final int points;

    AchievementLevel(String label, int points) {
        this.label = label;
        this.points = points;
    }

    public String getLabel() { return label; }
    public int getPoints() { return points; }
}
