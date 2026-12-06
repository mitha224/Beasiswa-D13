package beasiswa.model;

import beasiswa.criteria.*;
import beasiswa.exception.*;
import beasiswa.requirement.*;

/** Beasiswa Kurang Mampu: menekankan kondisi ekonomi. */
public class NeedBasedScholarship extends Scholarship {
    public static final long INCOME_LIMIT = 4_000_000L;

    public NeedBasedScholarship(String id, String name, int quota)
            throws InvalidDataException, InvalidWeightException {
        super(id, name, quota);
        addRequirement(new MinGpaRequirement(2.75));
        addRequirement(new MaxIncomeRequirement(INCOME_LIMIT));
        addRequirement(new DocumentRequirement(DocumentType.KTM));
        addRequirement(new DocumentRequirement(DocumentType.TRANSKRIP));
        addRequirement(new DocumentRequirement(DocumentType.SKTM));
        addCriterion(new EconomicCriterion(50, INCOME_LIMIT));
        addCriterion(new AcademicCriterion(30));
        addCriterion(new AchievementCriterion(10));
        addCriterion(new OrganizationCriterion(10));
    }

    @Override public String getType() { return "Kurang Mampu"; }

    @Override public int getWaitlistSize() { return (int) Math.ceil(getQuota() * 0.3); }
}
