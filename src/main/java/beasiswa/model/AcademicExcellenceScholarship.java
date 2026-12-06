package beasiswa.model;

import beasiswa.criteria.*;
import beasiswa.exception.*;
import beasiswa.requirement.*;

/** Beasiswa Prestasi Akademik: menekankan IPK dan prestasi. */
public class AcademicExcellenceScholarship extends Scholarship {
    public AcademicExcellenceScholarship(String id, String name, int quota)
            throws InvalidDataException, InvalidWeightException {
        super(id, name, quota);
        addRequirement(new MinGpaRequirement(3.50));
        addRequirement(new MinSemesterRequirement(3));
        addRequirement(new DocumentRequirement(DocumentType.KTM));
        addRequirement(new DocumentRequirement(DocumentType.TRANSKRIP));
        addCriterion(new AcademicCriterion(50));
        addCriterion(new AchievementCriterion(30));
        addCriterion(new OrganizationCriterion(10));
        addCriterion(new EconomicCriterion(10, 8_000_000));
    }

    @Override public String getType() { return "Prestasi Akademik"; }
}
