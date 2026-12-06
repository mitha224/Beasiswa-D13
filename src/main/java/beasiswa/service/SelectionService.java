package beasiswa.service;

import beasiswa.criteria.Criterion;
import beasiswa.exception.*;
import beasiswa.model.*;
import beasiswa.requirement.Requirement;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Logika bisnis seleksi: verifikasi kelayakan, penilaian, pemeringkatan, rekomendasi. */
public class SelectionService {
    private final List<Application> applications = new ArrayList<>();

    public Application register(Applicant applicant, Scholarship scholarship)
            throws DuplicateApplicationException {
        for (Application a : applications) {
            if (a.getApplicant() == applicant && a.getScholarship() == scholarship) {
                throw new DuplicateApplicationException(
                        applicant.getName() + " sudah terdaftar pada " + scholarship.getName());
            }
        }
        Application app = new Application(applicant, scholarship);
        applications.add(app);
        return app;
    }

    public List<Application> getApplications(Scholarship scholarship) {
        List<Application> result = new ArrayList<>();
        for (Application a : applications) {
            if (a.getScholarship() == scholarship) result.add(a);
        }
        return result;
    }

    public List<Application> getAllApplications() { return Collections.unmodifiableList(applications); }

    /** Memeriksa semua persyaratan; mengumpulkan seluruh alasan jika gagal. */
    public boolean verifyEligibility(Application app) {
        app.clearReasons();
        for (Requirement r : app.getScholarship().getRequirements()) {   // polymorphic call
            if (!r.isMetBy(app.getApplicant())) app.addReason(r.failureMessage(app.getApplicant()));
        }
        boolean ok = app.getReasons().isEmpty();
        app.setStatus(ok ? ApplicationStatus.LAYAK : ApplicationStatus.TIDAK_LAYAK);
        return ok;
    }

    /** Nilai seleksi = jumlah skor tertimbang seluruh kriteria. */
    public double calculateScore(Application app) throws InvalidWeightException {
        app.getScholarship().validateWeights();
        double total = 0;
        for (Criterion c : app.getScholarship().getCriteria()) {          // polymorphic call
            total += c.weightedScore(app.getApplicant());
        }
        total = Math.round(total * 100.0) / 100.0;
        app.setTotalScore(total);
        return total;
    }

    /** Rincian skor per kriteria untuk transparansi. */
    public List<String> scoreBreakdown(Application app) {
        List<String> lines = new ArrayList<>();
        for (Criterion c : app.getScholarship().getCriteria()) {
            lines.add(String.format(java.util.Locale.US, "%-10s skor %6.2f x bobot %4.1f%% = %6.2f",
                    c.getName(), c.rawScore(app.getApplicant()), c.getWeight(),
                    c.weightedScore(app.getApplicant())));
        }
        return lines;
    }

    /** Menjalankan pipeline seleksi lengkap untuk satu beasiswa. */
    public SelectionResult runSelection(Scholarship scholarship) throws ScholarshipException {
        scholarship.validateWeights();
        List<Application> all = getApplications(scholarship);
        if (all.isEmpty()) {
            throw new DataNotFoundException("Belum ada pendaftar pada " + scholarship.getName());
        }

        List<Application> eligible = new ArrayList<>();
        List<Application> ineligible = new ArrayList<>();
        for (Application app : all) {
            app.setRank(0);
            if (verifyEligibility(app)) {
                calculateScore(app);
                eligible.add(app);
            } else {
                app.setTotalScore(0);
                ineligible.add(app);
            }
        }

        Collections.sort(eligible);   // Comparable: skor desc + tie-break

        List<Application> recommended = new ArrayList<>();
        List<Application> waitlist = new ArrayList<>();
        List<Application> notSelected = new ArrayList<>();
        int quota = scholarship.getQuota();
        int waitMax = scholarship.getWaitlistSize();
        int rank = 1;
        for (Application app : eligible) {
            app.setRank(rank);
            if (rank <= quota) {
                app.setStatus(ApplicationStatus.DIREKOMENDASIKAN);
                recommended.add(app);
            } else if (rank <= quota + waitMax) {
                app.setStatus(ApplicationStatus.CADANGAN);
                waitlist.add(app);
            } else {
                app.setStatus(ApplicationStatus.TIDAK_LOLOS);
                notSelected.add(app);
            }
            rank++;
        }
        return new SelectionResult(scholarship, recommended, waitlist, notSelected, ineligible);
    }
}
