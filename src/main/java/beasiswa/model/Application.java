package beasiswa.model;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Pendaftaran satu pendaftar ke satu beasiswa (Aggregation: Application merujuk
 * Applicant dan Scholarship yang hidup mandiri). Urutan natural = peringkat terbaik dulu.
 */
public class Application implements Comparable<Application> {
    private final Applicant applicant;
    private final Scholarship scholarship;
    private ApplicationStatus status = ApplicationStatus.TERDAFTAR;
    private double totalScore;
    private int rank;   // 0 = belum diperingkat
    private final List<String> reasons = new ArrayList<>();

    public Application(Applicant applicant, Scholarship scholarship) {
        this.applicant = applicant;
        this.scholarship = scholarship;
    }

    public Applicant getApplicant() { return applicant; }
    public Scholarship getScholarship() { return scholarship; }
    public ApplicationStatus getStatus() { return status; }
    public double getTotalScore() { return totalScore; }
    public int getRank() { return rank; }
    public List<String> getReasons() { return Collections.unmodifiableList(reasons); }

    public void setStatus(ApplicationStatus status) { this.status = status; }
    public void setTotalScore(double totalScore) { this.totalScore = totalScore; }
    public void setRank(int rank) { this.rank = rank; }
    public void clearReasons() { reasons.clear(); }
    public void addReason(String r) { reasons.add(r); }

    /** Skor tertinggi dulu; seri -> IPK tertinggi -> penghasilan terendah -> nama. */
    @Override
    public int compareTo(Application o) {
        int c = Double.compare(o.totalScore, totalScore);
        if (c != 0) return c;
        c = Double.compare(o.applicant.getGpa(), applicant.getGpa());
        if (c != 0) return c;
        c = Long.compare(applicant.getMonthlyParentIncome(), o.applicant.getMonthlyParentIncome());
        if (c != 0) return c;
        return applicant.getName().compareToIgnoreCase(o.applicant.getName());
    }
}
