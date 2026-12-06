package beasiswa.criteria;

import beasiswa.exception.InvalidWeightException;
import beasiswa.model.Applicant;

/** Skor prestasi = total poin prestasi (maksimum 100 poin = skor 100). */
public class AchievementCriterion extends Criterion {
    public static final int MAX_POINTS = 100;

    public AchievementCriterion(double weight) throws InvalidWeightException { super("Prestasi", weight); }

    @Override public double rawScore(Applicant a) {
        return Math.min(MAX_POINTS, a.getTotalAchievementPoints()) * 100.0 / MAX_POINTS;
    }
}
