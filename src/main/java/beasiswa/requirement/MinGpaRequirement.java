package beasiswa.requirement;

import beasiswa.model.Applicant;
import java.util.Locale;

public class MinGpaRequirement extends Requirement {
    private final double minGpa;

    public MinGpaRequirement(double minGpa) {
        super("IPK minimum");
        this.minGpa = minGpa;
    }

    @Override public boolean isMetBy(Applicant a) { return a.getGpa() >= minGpa; }

    @Override public String failureMessage(Applicant a) {
        return String.format(Locale.US, "IPK %.2f di bawah minimum %.2f", a.getGpa(), minGpa);
    }

    @Override public String describe() { return String.format(Locale.US, "IPK minimal %.2f", minGpa); }
}
