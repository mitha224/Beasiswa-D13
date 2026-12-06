package beasiswa.criteria;

import beasiswa.exception.InvalidWeightException;
import beasiswa.model.Applicant;

/** Kriteria penilaian berbobot (abstraksi). Skor mentah 0-100, dikalikan bobot (%). */
public abstract class Criterion {
    private final String name;
    private double weight;   // dalam persen

    protected Criterion(String name, double weight) throws InvalidWeightException {
        this.name = name;
        setWeight(weight);
    }

    /** Skor mentah 0-100; dihitung berbeda oleh tiap subclass (Polymorphism). */
    public abstract double rawScore(Applicant applicant);

    public final double weightedScore(Applicant applicant) {
        double raw = Math.max(0, Math.min(100, rawScore(applicant)));
        return raw * weight / 100.0;
    }

    public String getName() { return name; }
    public double getWeight() { return weight; }

    public void setWeight(double weight) throws InvalidWeightException {
        if (weight < 0 || weight > 100) {
            throw new InvalidWeightException("Bobot " + name + " harus 0-100 (diberikan " + weight + ")");
        }
        this.weight = weight;
    }
}
