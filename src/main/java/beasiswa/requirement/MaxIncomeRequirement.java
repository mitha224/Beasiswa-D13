package beasiswa.requirement;

import beasiswa.model.Applicant;

public class MaxIncomeRequirement extends Requirement {
    private final long maxIncome;

    public MaxIncomeRequirement(long maxIncome) {
        super("Penghasilan maksimum");
        this.maxIncome = maxIncome;
    }

    @Override public boolean isMetBy(Applicant a) { return a.getMonthlyParentIncome() <= maxIncome; }

    @Override public String failureMessage(Applicant a) {
        return "Penghasilan orang tua Rp" + a.getMonthlyParentIncome() + " melebihi batas Rp" + maxIncome;
    }

    @Override public String describe() { return "Penghasilan orang tua maksimal Rp" + maxIncome + "/bulan"; }
}
