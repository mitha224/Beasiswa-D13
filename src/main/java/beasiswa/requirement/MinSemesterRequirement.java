package beasiswa.requirement;

import beasiswa.model.Applicant;

public class MinSemesterRequirement extends Requirement {
    private final int minSemester;

    public MinSemesterRequirement(int minSemester) {
        super("Semester minimum");
        this.minSemester = minSemester;
    }

    @Override public boolean isMetBy(Applicant a) { return a.getSemester() >= minSemester; }

    @Override public String failureMessage(Applicant a) {
        return "Semester " + a.getSemester() + " belum mencapai semester " + minSemester;
    }

    @Override public String describe() { return "Minimal semester " + minSemester; }
}
