package beasiswa.criteria;

import beasiswa.exception.InvalidWeightException;
import beasiswa.model.Applicant;

/** Skor akademik = IPK / 4.00 x 100. */
public class AcademicCriterion extends Criterion {
    public AcademicCriterion(double weight) throws InvalidWeightException { super("Akademik", weight); }

    @Override public double rawScore(Applicant a) { return a.getGpa() / 4.0 * 100.0; }
}
