package beasiswa.model;

import beasiswa.exception.InvalidDataException;

/** Prestasi yang pernah diraih pendaftar. */
public class Achievement {
    private final String title;
    private final AchievementLevel level;

    public Achievement(String title, AchievementLevel level) throws InvalidDataException {
        if (title == null || title.isBlank()) {
            throw new InvalidDataException("Judul prestasi tidak boleh kosong");
        }
        if (level == null) {
            throw new InvalidDataException("Tingkat prestasi wajib diisi");
        }
        this.title = title.trim();
        this.level = level;
    }

    public String getTitle() { return title; }
    public AchievementLevel getLevel() { return level; }
    public int getPoints() { return level.getPoints(); }

    @Override
    public String toString() { return title + " (" + level.getLabel() + ")"; }
}
