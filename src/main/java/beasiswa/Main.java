package beasiswa;

import beasiswa.exception.ScholarshipException;
import beasiswa.model.Reviewer;
import beasiswa.service.SampleData;
import beasiswa.service.ScholarshipSystem;
import beasiswa.model.Scholarship;
import beasiswa.model.Applicant;
import beasiswa.storage.CsvDataRepository;
import beasiswa.ui.ConsoleApp;
import java.nio.file.Path;
import java.util.Scanner;

/** Titik masuk aplikasi. Argumen: [--demo] [direktori-data]. */
public class Main {
    public static void main(String[] args) {
        boolean demo = args.length > 0 && args[0].equals("--demo");
        String dir = args.length > 1 ? args[1] : (args.length == 1 && !demo ? args[0] : "data");
        try {
            ScholarshipSystem system = new ScholarshipSystem(new CsvDataRepository(Path.of(dir)),
                    new Reviewer("V01", "Verifikator Utama", "verifikator@unsil.ac.id"));
            system.load();
            if (system.getApplicants().isEmpty()) {
                for (Applicant a : SampleData.applicants()) system.addApplicant(a);
                system.save();
            }
            for (Scholarship s : SampleData.scholarships()) system.addScholarship(s);

            if (demo) {
                runDemo(system);
            } else {
                new ConsoleApp(system, new Scanner(System.in), System.out).run();
            }
        } catch (ScholarshipException e) {
            System.err.println("Aplikasi gagal dijalankan: " + e.getMessage());
            System.exit(1);
        }
    }

    private static void runDemo(ScholarshipSystem system) throws ScholarshipException {
        ConsoleApp ui = new ConsoleApp(system, new Scanner(System.in), System.out);
        for (Applicant a : system.getApplicants()) {
            system.register(a.getId(), "BPA");
            system.register(a.getId(), "BKM");
        }
        ui.printResult(system.runSelection("BPA"));
        ui.printResult(system.runSelection("BKM"));
        system.exportResult("BPA");
        system.exportResult("BKM");
    }
}
