package beasiswa.criteria;

import beasiswa.exception.InvalidWeightException;
import beasiswa.model.Applicant;

/** Skor ekonomi: makin rendah penghasilan orang tua makin tinggi skor (linier). */
public class EconomicCriterion extends Criterion {
    private static final long FLOOR = 1_000_000L;     // <= 1 juta => 100
    private final long ceiling;                       // >= ceiling => 0

    public EconomicCriterion(double weight, long ceiling) throws InvalidWeightException {
        super("Ekonomi", weight);
        this.ceiling = Math.max(ceiling, FLOOR + 1);
    }

    @Override public double rawScore(Applicant a) {
        long inc = a.getMonthlyParentIncome();
        if (inc <= FLOOR) return 100.0;
        if (inc >= ceiling) return 0.0;
        return 100.0 * (ceiling - inc) / (double) (ceiling - FLOOR);
    }
}
