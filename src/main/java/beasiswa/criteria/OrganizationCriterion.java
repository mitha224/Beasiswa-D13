package beasiswa.criteria;

import beasiswa.exception.InvalidWeightException;
import beasiswa.model.Applicant;

/** Skor organisasi: 25 poin per organisasi, maksimum 100. */
public class OrganizationCriterion extends Criterion {
    public OrganizationCriterion(double weight) throws InvalidWeightException { super("Organisasi", weight); }

    @Override public double rawScore(Applicant a) { return Math.min(100, a.getOrganizationCount() * 25); }
}
