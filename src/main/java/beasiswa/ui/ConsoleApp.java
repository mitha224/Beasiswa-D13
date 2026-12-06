package beasiswa.ui;

import beasiswa.exception.ScholarshipException;
import beasiswa.model.*;
import beasiswa.service.*;
import java.io.PrintStream;
import java.util.List;
import java.util.Locale;
import java.util.Scanner;

/** Antarmuka berbasis teks (console). */
public class ConsoleApp {
    private final ScholarshipSystem system;
    private final Scanner in;
    private final PrintStream out;

    public ConsoleApp(ScholarshipSystem system, Scanner in, PrintStream out) {
        this.system = system;
        this.in = in;
        this.out = out;
    }

    public void run() {
        boolean running = true;
        while (running) {
            printMenu();
            String choice = ask("Pilih menu");
            try {
                switch (choice) {
                    case "1": listApplicants(); break;
                    case "2": addApplicant(); break;
                    case "3": addAchievement(); break;
                    case "4": submitAndVerify(); break;
                    case "5": register(); break;
                    case "6": setWeights(); break;
                    case "7": runSelection(); break;
                    case "8": export(); break;
                    case "9": showScholarships(); break;
                    case "10": showBreakdown(); break;
                    case "0": running = false; break;
                    default: out.println("! Menu tidak dikenal");
                }
            } catch (ScholarshipException e) {
                out.println("! Gagal: " + e.getMessage());
            } catch (NumberFormatException e) {
                out.println("! Input angka tidak valid: " + e.getMessage());
            } catch (IllegalArgumentException e) {
                out.println("! Pilihan tidak valid: " + e.getMessage());
            }
        }
        try {
            system.save();
            out.println("Data tersimpan. Sampai jumpa!");
        } catch (ScholarshipException e) {
            out.println("! Data gagal disimpan: " + e.getMessage());
        }
    }

    private void printMenu() {
        out.println();
        out.println("=== SMART SCHOLARSHIP SELECTION SYSTEM ===");
        out.println("1. Lihat daftar pendaftar        6. Atur bobot kriteria");
        out.println("2. Tambah pendaftar              7. Jalankan seleksi & peringkat");
        out.println("3. Tambah prestasi pendaftar     8. Ekspor hasil (CSV)");
        out.println("4. Unggah/verifikasi dokumen     9. Lihat program beasiswa");
        out.println("5. Daftarkan ke beasiswa        10. Rincian skor pendaftar");
        out.println("0. Simpan & keluar");
    }

    private String ask(String label) {
        out.print(label + ": ");
        out.flush();
        return in.hasNextLine() ? in.nextLine().trim() : "0";
    }

    private void listApplicants() {
        out.println(String.format("%-6s %-20s %-13s %-17s %3s %5s %10s %3s", "ID", "Nama", "NIM", "Prodi", "Smt", "IPK", "Penghasilan", "Org"));
        for (Applicant a : system.getApplicants()) {
            out.println(String.format(Locale.US, "%-6s %-20s %-13s %-17s %3d %5.2f %11d %3d",
                    a.getId(), a.getName(), a.getNim(), a.getMajor(), a.getSemester(), a.getGpa(),
                    a.getMonthlyParentIncome(), a.getOrganizationCount()));
        }
    }

    private void addApplicant() throws ScholarshipException {
        String id = ask("ID");
        Applicant a = new Applicant(id, ask("Nama"), ask("Email"), ask("NIM"), ask("Program studi"),
                Integer.parseInt(ask("Semester")), Double.parseDouble(ask("IPK")),
                Long.parseLong(ask("Penghasilan orang tua/bulan")), Integer.parseInt(ask("Jumlah organisasi")));
        system.addApplicant(a);
        out.println("Pendaftar ditambahkan: " + a);
    }

    private void addAchievement() throws ScholarshipException {
        Applicant a = system.findApplicant(ask("ID pendaftar"));
        String title = ask("Judul prestasi");
        String level = ask("Tingkat (SEKOLAH/KOTA/PROVINSI/NASIONAL/INTERNASIONAL)").toUpperCase();
        a.addAchievement(new Achievement(title, AchievementLevel.valueOf(level)));
        out.println("Total poin prestasi " + a.getName() + ": " + a.getTotalAchievementPoints());
    }

    private void submitAndVerify() throws ScholarshipException {
        Applicant a = system.findApplicant(ask("ID pendaftar"));
        DocumentType t = DocumentType.valueOf(ask("Jenis dokumen (KTM/TRANSKRIP/SKTM/REKOMENDASI/ESAI)").toUpperCase());
        a.submitDocument(t);
        if (ask("Verifikasi sekarang sebagai verifikator? (y/n)").equalsIgnoreCase("y")) {
            system.verifyDocument(a.getId(), t);
            out.println("Dokumen " + t + " terverifikasi oleh " + system.getReviewer().getName());
        } else {
            out.println("Dokumen " + t + " diunggah (menunggu verifikasi)");
        }
    }

    private void register() throws ScholarshipException {
        Application app = system.register(ask("ID pendaftar"), ask("ID beasiswa (BPA/BKM)").toUpperCase());
        out.println(app.getApplicant().getName() + " terdaftar pada " + app.getScholarship().getName());
    }

    private void setWeights() throws ScholarshipException {
        Scholarship s = system.findScholarship(ask("ID beasiswa").toUpperCase());
        out.println("Bobot saat ini:");
        s.getCriteria().forEach(c -> out.println("  - " + c.getName() + ": " + c.getWeight() + "%"));
        String name = ask("Nama kriteria yang diubah");
        s.setWeight(name, Double.parseDouble(ask("Bobot baru (%)")));
        out.println("Total bobot sekarang: " + s.totalWeight() + "% (harus 100% saat seleksi)");
    }

    private void showScholarships() {
        for (Scholarship s : system.getScholarships()) {
            out.println(s);
            s.getRequirements().forEach(r -> out.println("   syarat : " + r.describe()));
            s.getCriteria().forEach(c -> out.println("   kriteria: " + c.getName() + " " + c.getWeight() + "%"));
        }
    }

    private void runSelection() throws ScholarshipException {
        SelectionResult r = system.runSelection(ask("ID beasiswa (BPA/BKM)").toUpperCase());
        printResult(r);
    }

    public void printResult(SelectionResult r) {
        Scholarship s = r.getScholarship();
        out.println();
        out.println("HASIL SELEKSI: " + s.getName() + " (kuota " + s.getQuota() + ", cadangan " + s.getWaitlistSize() + ")");
        out.println(String.format("%-4s %-20s %5s %10s %7s  %s", "Rank", "Nama", "IPK", "Penghasilan", "Nilai", "Status"));
        print(r.getRecommended());
        print(r.getWaitlist());
        print(r.getNotSelected());
        if (!r.getIneligible().isEmpty()) {
            out.println("-- Tidak layak (" + r.getIneligible().size() + ") --");
            for (Application a : r.getIneligible()) {
                out.println(String.format("  %-20s %s", a.getApplicant().getName(), String.join("; ", a.getReasons())));
            }
        }
    }

    private void print(List<Application> list) {
        for (Application a : list) {
            out.println(String.format(Locale.US, "%-4d %-20s %5.2f %11d %7.2f  %s", a.getRank(), a.getApplicant().getName(),
                    a.getApplicant().getGpa(), a.getApplicant().getMonthlyParentIncome(), a.getTotalScore(),
                    a.getStatus().getLabel()));
        }
    }

    private void showBreakdown() throws ScholarshipException {
        Scholarship s = system.findScholarship(ask("ID beasiswa").toUpperCase());
        Applicant a = system.findApplicant(ask("ID pendaftar"));
        for (Application app : system.getService().getApplications(s)) {
            if (app.getApplicant() == a) {
                out.println("Rincian skor " + a.getName() + " - " + s.getName());
                system.getService().scoreBreakdown(app).forEach(l -> out.println("  " + l));
                out.println(String.format(Locale.US, "  TOTAL NILAI SELEKSI = %.2f", app.getTotalScore()));
                return;
            }
        }
        out.println("! " + a.getName() + " belum terdaftar pada " + s.getName());
    }

    private void export() throws ScholarshipException {
        String id = ask("ID beasiswa").toUpperCase();
        system.exportResult(id);
        out.println("Hasil diekspor ke folder data/");
    }
}
