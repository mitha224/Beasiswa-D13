package beasiswa.service;

import beasiswa.exception.ScholarshipException;
import beasiswa.model.*;
import java.util.ArrayList;
import java.util.List;

/** Data contoh untuk demo dan pengujian. */
public final class SampleData {
    private SampleData() { }

    private static Applicant mk(int n, String name, String major, int sem, double gpa, long income, int org,
                                boolean docsVerified, boolean sktm, String... achievements)
            throws ScholarshipException {
        String id = String.format("P%03d", n);
        String nim = String.format("2271050%03d", n);
        Applicant a = new Applicant(id, name, name.split(" ")[0].toLowerCase() + n + "@student.unsil.ac.id",
                nim, major, sem, gpa, income, org);
        a.submitDocument(DocumentType.KTM);
        a.submitDocument(DocumentType.TRANSKRIP);
        if (sktm) a.submitDocument(DocumentType.SKTM);
        if (docsVerified) {
            a.markDocumentVerified(DocumentType.KTM);
            a.markDocumentVerified(DocumentType.TRANSKRIP);
            if (sktm) a.markDocumentVerified(DocumentType.SKTM);
        }
        for (String s : achievements) {
            String[] p = s.split("=");
            a.addAchievement(new Achievement(p[0], AchievementLevel.valueOf(p[1])));
        }
        return a;
    }

    public static List<Applicant> applicants() throws ScholarshipException {
        List<Applicant> l = new ArrayList<>();
        String inf = "Informatika";
        l.add(mk(1, "Aulia Rahmawati", inf, 5, 3.92, 3_500_000, 2, true, true, "Juara 1 Hackathon=NASIONAL", "Lomba Web=PROVINSI"));
        l.add(mk(2, "Budi Santoso", inf, 5, 3.75, 2_000_000, 1, true, true, "Juara 2 LKTI=PROVINSI"));
        l.add(mk(3, "Citra Lestari", "Sistem Informasi", 3, 3.60, 6_500_000, 3, true, false, "Finalis ICPC=NASIONAL", "Lomba Poster=KOTA"));
        l.add(mk(4, "Dimas Prakoso", inf, 7, 3.45, 1_500_000, 2, true, true, "Juara 3 Futsal=KOTA"));
        l.add(mk(5, "Eka Putri", "Teknik Elektro", 5, 3.88, 7_500_000, 4, true, false, "Gold Medal Robotik=INTERNASIONAL"));
        l.add(mk(6, "Fajar Nugraha", inf, 3, 3.10, 1_200_000, 0, true, true));
        l.add(mk(7, "Gita Permata", "Teknik Sipil", 5, 3.30, 3_000_000, 1, true, true, "Juara Harapan=SEKOLAH"));
        l.add(mk(8, "Hendra Wijaya", inf, 5, 3.70, 9_000_000, 2, true, false, "Juara 1 Debat=PROVINSI"));
        l.add(mk(9, "Intan Maharani", "Sistem Informasi", 1, 3.80, 2_500_000, 1, true, true));
        l.add(mk(10, "Joko Susilo", "Teknik Mesin", 5, 3.20, 3_900_000, 3, false, true, "Juara 2 Karya Tulis=KOTA"));
        l.add(mk(11, "Kartika Sari", inf, 5, 3.20, 1_800_000, 2, true, true, "Juara 1 Pidato=KOTA"));
        l.add(mk(12, "Lukman Hakim", "Teknik Sipil", 7, 2.60, 1_000_000, 1, true, true));
        l.add(mk(13, "Maya Anggraini", inf, 5, 3.20, 1_800_000, 2, true, true, "Juara 1 Pidato=KOTA"));
        l.add(mk(14, "Nanda Pratama", "Teknik Elektro", 3, 3.55, 4_500_000, 1, true, true, "Peserta PIMNAS=NASIONAL"));
        l.add(mk(15, "Oki Firmansyah", "Teknik Mesin", 5, 3.00, 2_200_000, 1, true, false));
        l.add(mk(16, "Putri Ayu", "Sistem Informasi", 5, 3.40, 2_800_000, 2, true, true, "Juara 2 UI/UX=PROVINSI"));
        return l;
    }

    public static Scholarship[] scholarships() throws ScholarshipException {
        return new Scholarship[] {
                new AcademicExcellenceScholarship("BPA", "Beasiswa Prestasi Akademik", 3),
                new NeedBasedScholarship("BKM", "Beasiswa Kurang Mampu", 4)
        };
    }
}
