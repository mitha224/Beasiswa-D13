package beasiswa.model;

import beasiswa.exception.InvalidDataException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Optional;

/** Mahasiswa pendaftar beasiswa. Semua atribut private (Encapsulation). */
public class Applicant extends Person {
    private final String nim;
    private String major;
    private int semester;
    private double gpa;
    private long monthlyParentIncome;
    private int organizationCount;
    private final List<Achievement> achievements = new ArrayList<>();
    private final List<Document> documents = new ArrayList<>();

    public Applicant(String id, String name, String email, String nim, String major,
                     int semester, double gpa, long monthlyParentIncome, int organizationCount)
            throws InvalidDataException {
        super(id, name, email);
        if (nim == null || !nim.matches("\\d{6,15}")) {
            throw new InvalidDataException("NIM harus 6-15 digit angka: " + nim);
        }
        this.nim = nim;
        setMajor(major);
        setSemester(semester);
        setGpa(gpa);
        setMonthlyParentIncome(monthlyParentIncome);
        setOrganizationCount(organizationCount);
    }

    @Override
    public String getRole() { return "Pendaftar"; }

    // ---- getters / validated setters ----
    public String getNim() { return nim; }
    public String getMajor() { return major; }
    public int getSemester() { return semester; }
    public double getGpa() { return gpa; }
    public long getMonthlyParentIncome() { return monthlyParentIncome; }
    public int getOrganizationCount() { return organizationCount; }

    public void setMajor(String major) throws InvalidDataException {
        if (major == null || major.isBlank()) throw new InvalidDataException("Program studi tidak boleh kosong");
        this.major = major.trim();
    }

    public void setSemester(int semester) throws InvalidDataException {
        if (semester < 1 || semester > 14) throw new InvalidDataException("Semester harus 1-14: " + semester);
        this.semester = semester;
    }

    public void setGpa(double gpa) throws InvalidDataException {
        if (gpa < 0.0 || gpa > 4.0) throw new InvalidDataException("IPK harus di antara 0.00 dan 4.00: " + gpa);
        this.gpa = gpa;
    }

    public void setMonthlyParentIncome(long income) throws InvalidDataException {
        if (income < 0) throw new InvalidDataException("Penghasilan tidak boleh negatif");
        this.monthlyParentIncome = income;
    }

    public void setOrganizationCount(int count) throws InvalidDataException {
        if (count < 0) throw new InvalidDataException("Jumlah organisasi tidak boleh negatif");
        this.organizationCount = count;
    }

    // ---- achievements ----
    public void addAchievement(Achievement a) { achievements.add(a); }

    public List<Achievement> getAchievements() { return Collections.unmodifiableList(achievements); }

    public int getTotalAchievementPoints() {
        int sum = 0;
        for (Achievement a : achievements) sum += a.getPoints();
        return sum;
    }

    // ---- documents ----
    public void submitDocument(DocumentType type) {
        if (findDocument(type).isEmpty()) documents.add(new Document(type, false));
    }

    /** Dipanggil oleh Reviewer. */
    public void markDocumentVerified(DocumentType type) throws InvalidDataException {
        Document d = findDocument(type).orElseThrow(
                () -> new InvalidDataException(getName() + " belum mengunggah dokumen " + type));
        d.markVerified();
    }

    public void restoreDocument(DocumentType type, boolean verified) {
        if (findDocument(type).isEmpty()) documents.add(new Document(type, verified));
    }

    public List<Document> getDocuments() { return Collections.unmodifiableList(documents); }

    public Optional<Document> findDocument(DocumentType type) {
        return documents.stream().filter(d -> d.getType() == type).findFirst();
    }

    public boolean hasVerifiedDocument(DocumentType type) {
        return findDocument(type).map(Document::isVerified).orElse(false);
    }
}
