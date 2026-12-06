package beasiswa.storage;

import beasiswa.exception.InvalidDataException;
import beasiswa.exception.StorageException;
import beasiswa.model.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

/** Penyimpanan berbasis file CSV: applicants.csv dan hasil_<beasiswa>.csv. */
public class CsvDataRepository implements DataRepository {
    private static final String HEADER =
            "id,name,email,nim,major,semester,gpa,income,org,achievements,documents";
    private final Path dir;

    public CsvDataRepository(Path dir) { this.dir = dir; }

    private static String clean(String s) { return s.replace(",", " ").replace("|", " ").replace("~", " ").replace(":", " "); }

    @Override
    public List<Applicant> loadApplicants() throws StorageException {
        Path file = dir.resolve("applicants.csv");
        if (!Files.exists(file)) return new ArrayList<>();
        List<Applicant> result = new ArrayList<>();
        try {
            List<String> lines = Files.readAllLines(file, StandardCharsets.UTF_8);
            for (int i = 1; i < lines.size(); i++) {
                String line = lines.get(i).trim();
                if (line.isEmpty()) continue;
                try {
                    result.add(parse(line));
                } catch (InvalidDataException | RuntimeException e) {
                    throw new StorageException("Baris " + (i + 1) + " pada applicants.csv tidak valid: " + e.getMessage(), e);
                }
            }
        } catch (IOException e) {
            throw new StorageException("Gagal membaca " + file, e);
        }
        return result;
    }

    private Applicant parse(String line) throws InvalidDataException {
        String[] f = line.split(",", -1);
        if (f.length < 11) throw new InvalidDataException("jumlah kolom " + f.length + " (butuh 11)");
        Applicant a = new Applicant(f[0], f[1], f[2], f[3], f[4], Integer.parseInt(f[5]),
                Double.parseDouble(f[6]), Long.parseLong(f[7]), Integer.parseInt(f[8]));
        if (!f[9].isBlank()) {
            for (String item : f[9].split("\\|")) {
                String[] p = item.split("~");
                a.addAchievement(new Achievement(p[0], AchievementLevel.valueOf(p[1])));
            }
        }
        if (!f[10].isBlank()) {
            for (String item : f[10].split("\\|")) {
                String[] p = item.split(":");
                a.restoreDocument(DocumentType.valueOf(p[0]), "1".equals(p[1]));
            }
        }
        return a;
    }

    @Override
    public void saveApplicants(Collection<Applicant> applicants) throws StorageException {
        List<String> lines = new ArrayList<>();
        lines.add(HEADER);
        for (Applicant a : applicants) {
            StringJoiner ach = new StringJoiner("|");
            for (Achievement x : a.getAchievements()) ach.add(clean(x.getTitle()) + "~" + x.getLevel().name());
            StringJoiner docs = new StringJoiner("|");
            for (Document d : a.getDocuments()) docs.add(d.getType().name() + ":" + (d.isVerified() ? 1 : 0));
            lines.add(String.join(",", a.getId(), clean(a.getName()), a.getEmail(), a.getNim(),
                    clean(a.getMajor()), String.valueOf(a.getSemester()),
                    String.format(Locale.US, "%.2f", a.getGpa()),
                    String.valueOf(a.getMonthlyParentIncome()),
                    String.valueOf(a.getOrganizationCount()), ach.toString(), docs.toString()));
        }
        write(dir.resolve("applicants.csv"), lines);
    }

    @Override
    public void saveResult(String scholarshipName, List<Application> applications) throws StorageException {
        List<String> lines = new ArrayList<>();
        lines.add("rank,nim,name,gpa,income,score,status,reasons");
        for (Application a : applications) {
            lines.add(String.join(",", String.valueOf(a.getRank()), a.getApplicant().getNim(),
                    clean(a.getApplicant().getName()),
                    String.format(Locale.US, "%.2f", a.getApplicant().getGpa()),
                    String.valueOf(a.getApplicant().getMonthlyParentIncome()),
                    String.format(Locale.US, "%.2f", a.getTotalScore()),
                    a.getStatus().getLabel(), clean(String.join("; ", a.getReasons()))));
        }
        String safe = scholarshipName.toLowerCase().replaceAll("[^a-z0-9]+", "_");
        write(dir.resolve("hasil_" + safe + ".csv"), lines);
    }

    private void write(Path file, List<String> lines) throws StorageException {
        try {
            Files.createDirectories(dir);
            Files.write(file, lines, StandardCharsets.UTF_8);
        } catch (IOException e) {
            throw new StorageException("Gagal menulis " + file, e);
        }
    }
}
