package beasiswa;

import beasiswa.criteria.*;
import beasiswa.exception.*;
import beasiswa.model.*;
import beasiswa.requirement.*;
import beasiswa.service.*;
import beasiswa.storage.*;
import java.nio.file.*;
import java.util.*;

/** Runner pengujian sederhana tanpa dependensi eksternal. Exit code 1 jika ada yang gagal. */
public class AllTests {
    interface TestBody { void run() throws Exception; }

    private static int passed = 0, failed = 0;

    static void test(String id, String desc, TestBody body) {
        try {
            body.run();
            passed++;
            System.out.printf("%-6s PASS  %s%n", id, desc);
        } catch (Throwable t) {
            failed++;
            System.out.printf("%-6s FAIL  %s -> %s%n", id, desc, t);
        }
    }

    static void check(boolean cond, String msg) { if (!cond) throw new AssertionError(msg); }
    static void near(double exp, double act) { check(Math.abs(exp - act) < 0.01, "diharapkan " + exp + " tetapi " + act); }

    @SuppressWarnings("unchecked")
    static <T extends Throwable> void expect(Class<T> type, TestBody body) {
        try { body.run(); } catch (Throwable t) {
            if (type.isInstance(t)) return;
            throw new AssertionError("exception salah: " + t);
        }
        throw new AssertionError("exception " + type.getSimpleName() + " tidak dilempar");
    }

    static Applicant applicant(String id, String nim, double gpa, long income, int sem) throws Exception {
        Applicant a = new Applicant(id, "Nama " + id, id.toLowerCase() + "@mail.com", nim, "Informatika", sem, gpa, income, 1);
        a.submitDocument(DocumentType.KTM);
        a.submitDocument(DocumentType.TRANSKRIP);
        a.markDocumentVerified(DocumentType.KTM);
        a.markDocumentVerified(DocumentType.TRANSKRIP);
        return a;
    }

    public static void main(String[] args) {
        test("TC-01", "Pendaftar valid berhasil dibuat", () -> {
            Applicant a = applicant("A1", "227105001", 3.5, 2_000_000, 5);
            check(a.getRole().equals("Pendaftar") && a.getGpa() == 3.5, "atribut salah");
        });
        test("TC-02", "IPK di luar 0-4 ditolak (InvalidDataException)", () ->
            expect(InvalidDataException.class, () -> applicant("A2", "227105002", 4.5, 1, 5)));
        test("TC-03", "Email tidak valid ditolak", () ->
            expect(InvalidDataException.class, () -> new Applicant("A3", "X", "bukan-email", "227105003", "IF", 3, 3.0, 1, 0)));
        test("TC-04", "Total bobot bukan 100% ditolak saat seleksi", () -> {
            Scholarship s = new AcademicExcellenceScholarship("S", "S", 1);
            s.setWeight("Akademik", 60);
            expect(InvalidWeightException.class, s::validateWeights);
        });
        test("TC-05", "Bobot negatif ditolak", () -> {
            Scholarship s = new AcademicExcellenceScholarship("S", "S", 1);
            expect(InvalidWeightException.class, () -> s.setWeight("Akademik", -5));
        });
        test("TC-06", "Skor akademik IPK 4.00 = 100, IPK 2.00 = 50", () -> {
            Criterion c = new AcademicCriterion(100);
            near(100, c.rawScore(applicant("A6", "227105006", 4.0, 1, 5)));
            near(50, c.rawScore(applicant("A7", "227105007", 2.0, 1, 5)));
        });
        test("TC-07", "Skor ekonomi: <=1 juta = 100, >=batas = 0, tengah linier", () -> {
            Criterion c = new EconomicCriterion(100, 4_000_000);
            near(100, c.rawScore(applicant("B1", "227105011", 3, 900_000, 5)));
            near(0, c.rawScore(applicant("B2", "227105012", 3, 4_000_000, 5)));
            near(50, c.rawScore(applicant("B3", "227105013", 3, 2_500_000, 5)));
        });
        test("TC-08", "Poin prestasi dibatasi maksimum 100", () -> {
            Applicant a = applicant("C1", "227105021", 3.5, 1, 5);
            a.addAchievement(new Achievement("Lomba A", AchievementLevel.INTERNASIONAL));
            a.addAchievement(new Achievement("Lomba B", AchievementLevel.INTERNASIONAL));
            a.addAchievement(new Achievement("Lomba C", AchievementLevel.NASIONAL));
            near(100, new AchievementCriterion(100).rawScore(a));
        });
        test("TC-09", "Pendaftar IPK rendah tidak layak dengan alasan jelas", () -> {
            Scholarship s = new AcademicExcellenceScholarship("S", "S", 1);
            SelectionService svc = new SelectionService();
            Application app = svc.register(applicant("D1", "227105031", 3.0, 1, 5), s);
            check(!svc.verifyEligibility(app), "seharusnya tidak layak");
            check(app.getStatus() == ApplicationStatus.TIDAK_LAYAK, "status salah");
            check(app.getReasons().get(0).contains("IPK"), "alasan tidak menyebut IPK");
        });
        test("TC-10", "Dokumen belum diverifikasi membuat pendaftar tidak layak", () -> {
            Scholarship s = new NeedBasedScholarship("S", "S", 1);
            Applicant a = new Applicant("D2", "N", "d2@mail.com", "227105032", "IF", 5, 3.5, 1_000_000, 0);
            a.submitDocument(DocumentType.KTM);
            a.submitDocument(DocumentType.TRANSKRIP);
            a.submitDocument(DocumentType.SKTM);
            SelectionService svc = new SelectionService();
            Application app = svc.register(a, s);
            check(!svc.verifyEligibility(app), "dokumen belum verifikasi seharusnya gagal");
            new Reviewer("V", "V", "v@mail.com").verifyDocument(a, DocumentType.KTM);
            new Reviewer("V", "V", "v@mail.com").verifyDocument(a, DocumentType.TRANSKRIP);
            new Reviewer("V", "V", "v@mail.com").verifyDocument(a, DocumentType.SKTM);
            check(svc.verifyEligibility(app), "setelah verifikasi seharusnya layak");
        });
        test("TC-11", "Pendaftaran ganda ke beasiswa yang sama ditolak", () -> {
            Scholarship s = new AcademicExcellenceScholarship("S", "S", 1);
            SelectionService svc = new SelectionService();
            Applicant a = applicant("E1", "227105041", 3.8, 1, 5);
            svc.register(a, s);
            expect(DuplicateApplicationException.class, () -> svc.register(a, s));
        });
        test("TC-12", "Pemeringkatan urut nilai tertinggi & sesuai kuota + cadangan", () -> {
            Scholarship s = new AcademicExcellenceScholarship("S", "S", 2);
            SelectionService svc = new SelectionService();
            double[] gpas = {3.9, 3.6, 3.8, 3.7, 3.55};
            for (int i = 0; i < gpas.length; i++) svc.register(applicant("F" + i, "22710505" + i, gpas[i], 3_000_000, 5), s);
            SelectionResult r = svc.runSelection(s);
            check(r.getRecommended().size() == 2, "penerima harus sesuai kuota");
            check(r.getRecommended().get(0).getApplicant().getGpa() == 3.9, "peringkat 1 salah");
            check(r.getRecommended().get(1).getApplicant().getGpa() == 3.8, "peringkat 2 salah");
            check(r.getWaitlist().size() == 1, "cadangan = ceil(20% x 2) = 1");
            check(r.getNotSelected().size() == 2, "sisanya tidak lolos");
        });
        test("TC-13", "Tie-break: nilai sama -> penghasilan lebih rendah menang / nama alfabet", () -> {
            Scholarship s = new NeedBasedScholarship("S", "S", 1);
            SelectionService svc = new SelectionService();
            Applicant x = applicant("G1", "227105061", 3.2, 1_800_000, 5); x.submitDocument(DocumentType.SKTM); x.markDocumentVerified(DocumentType.SKTM);
            Applicant y = applicant("G2", "227105062", 3.2, 1_800_000, 5); y.submitDocument(DocumentType.SKTM); y.markDocumentVerified(DocumentType.SKTM);
            svc.register(y, s); svc.register(x, s);
            SelectionResult r = svc.runSelection(s);
            check(r.getRecommended().get(0).getApplicant() == x, "'Nama G1' harus unggul secara alfabet");
        });
        test("TC-14", "Seleksi tanpa pendaftar memunculkan DataNotFoundException", () -> {
            Scholarship s = new AcademicExcellenceScholarship("S", "S", 1);
            expect(DataNotFoundException.class, () -> new SelectionService().runSelection(s));
        });
        test("TC-15", "Kuota 0 ditolak", () ->
            expect(InvalidDataException.class, () -> new AcademicExcellenceScholarship("S", "S", 0)));
        test("TC-16", "Polimorfisme: tipe & persyaratan berbeda antar jenis beasiswa", () -> {
            Scholarship a = new AcademicExcellenceScholarship("A", "A", 5);
            Scholarship b = new NeedBasedScholarship("B", "B", 5);
            check(!a.getType().equals(b.getType()), "tipe harus berbeda");
            check(a.getRequirements().size() != b.getRequirements().size(), "persyaratan harus berbeda");
            check(a.getWaitlistSize() != b.getWaitlistSize() || a.getQuota() != 0, "waitlist polimorfik");
            Person p1 = applicant("H1", "227105071", 3, 1, 5);
            Person p2 = new Reviewer("V", "V", "v@mail.com");
            check(!p1.getRole().equals(p2.getRole()), "peran Person polimorfik");
        });
        test("TC-17", "Penyimpanan CSV: simpan lalu muat kembali identik", () -> {
            Path dir = Files.createTempDirectory("beasiswa-test");
            CsvDataRepository repo = new CsvDataRepository(dir);
            List<Applicant> src = SampleData.applicants();
            repo.saveApplicants(src);
            List<Applicant> back = repo.loadApplicants();
            check(back.size() == src.size(), "jumlah data berbeda");
            check(back.get(0).getName().equals(src.get(0).getName()), "nama berbeda");
            check(back.get(0).getTotalAchievementPoints() == src.get(0).getTotalAchievementPoints(), "prestasi berbeda");
            check(back.get(9).hasVerifiedDocument(DocumentType.KTM) == src.get(9).hasVerifiedDocument(DocumentType.KTM), "dokumen berbeda");
        });
        test("TC-18", "File CSV rusak memunculkan StorageException", () -> {
            Path dir = Files.createTempDirectory("beasiswa-bad");
            Files.writeString(dir.resolve("applicants.csv"), "header\nP1,Nama,bad-email,123,IF,x,y,z,w,,\n");
            expect(StorageException.class, () -> new CsvDataRepository(dir).loadApplicants());
        });
        test("TC-19", "Facade: alur lengkap daftar -> seleksi -> ekspor (InMemoryRepository)", () -> {
            InMemoryRepository repo = new InMemoryRepository();
            ScholarshipSystem sys = new ScholarshipSystem(repo, new Reviewer("V", "V", "v@mail.com"));
            for (Applicant a : SampleData.applicants()) sys.addApplicant(a);
            for (Scholarship s : SampleData.scholarships()) sys.addScholarship(s);
            for (Applicant a : sys.getApplicants()) sys.register(a.getId(), "BPA");
            SelectionResult r = sys.runSelection("BPA");
            check(r.getRecommended().size() == 3, "kuota BPA = 3");
            check(r.totalApplicants() == 16, "seluruh pendaftar terhitung");
            sys.exportResult("BPA");
            check(repo.getResultSaves() == 1, "ekspor harus tersimpan");
        });
        test("TC-20", "Performa: seleksi 2.000 pendaftar < 2 detik", () -> {
            Scholarship s = new AcademicExcellenceScholarship("S", "S", 100);
            SelectionService svc = new SelectionService();
            Random rnd = new Random(7);
            for (int i = 0; i < 2000; i++) {
                svc.register(applicant("R" + i, String.format("%09d", 100000 + i), 3.5 + rnd.nextDouble() * 0.5,
                        rnd.nextInt(9_000_000), 5), s);
            }
            long t0 = System.nanoTime();
            svc.runSelection(s);
            double sec = (System.nanoTime() - t0) / 1e9;
            check(sec < 2.0, "terlalu lambat: " + sec + " detik");
        });
        test("TC-21", "Bobot default kedua jenis beasiswa sesuai konfigurasi", () -> {
            Scholarship akademik = new AcademicExcellenceScholarship("A", "Akademik", 10);
            Scholarship kurangMampu = new NeedBasedScholarship("B", "Kurang Mampu", 10);

            List<Criterion> kriteriaAkademik = akademik.getCriteria();
            List<Criterion> kriteriaKurangMampu = kurangMampu.getCriteria();

            check(kriteriaAkademik.size() == 4, "kriteria beasiswa akademik harus 4");
            check(kriteriaKurangMampu.size() == 4, "kriteria beasiswa kurang mampu harus 4");

            near(50, kriteriaAkademik.get(0).getWeight());
            near(30, kriteriaAkademik.get(1).getWeight());
            near(10, kriteriaAkademik.get(2).getWeight());
            near(10, kriteriaAkademik.get(3).getWeight());

            near(50, kriteriaKurangMampu.get(0).getWeight());
            near(30, kriteriaKurangMampu.get(1).getWeight());
            near(10, kriteriaKurangMampu.get(2).getWeight());
            near(10, kriteriaKurangMampu.get(3).getWeight());

            near(100, akademik.totalWeight());
            near(100, kurangMampu.totalWeight());

            check(akademik.getWaitlistSize() == 2, "cadangan akademik harus 20%");
            check(kurangMampu.getWaitlistSize() == 3, "cadangan kurang mampu harus 30%");
        });
        System.out.println("---- " + passed + " lulus, " + failed + " gagal, total " + (passed + failed));
        System.exit(failed == 0 ? 0 : 1);
    }
}
