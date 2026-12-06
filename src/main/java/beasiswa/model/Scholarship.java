package beasiswa.model;

import beasiswa.criteria.Criterion;
import beasiswa.exception.DataNotFoundException;
import beasiswa.exception.InvalidDataException;
import beasiswa.exception.InvalidWeightException;
import beasiswa.requirement.Requirement;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Program beasiswa (abstrak). Memiliki daftar persyaratan dan kriteria (Composition:
 * keduanya dibuat dan dimiliki oleh Scholarship). Subclass menentukan jenis dan konfigurasi bawaan.
 */
public abstract class Scholarship {
    private final String id;
    private final String name;
    private int quota;
    private final List<Requirement> requirements = new ArrayList<>();
    private final List<Criterion> criteria = new ArrayList<>();

    protected Scholarship(String id, String name, int quota) throws InvalidDataException {
        if (id == null || id.isBlank() || name == null || name.isBlank()) {
            throw new InvalidDataException("ID dan nama beasiswa wajib diisi");
        }
        this.id = id;
        this.name = name;
        setQuota(quota);
    }

    public abstract String getType();

    /** Ukuran daftar cadangan; dapat di-override subclass. */
    public int getWaitlistSize() { return (int) Math.ceil(quota * 0.2); }

    public String getId() { return id; }
    public String getName() { return name; }
    public int getQuota() { return quota; }

    public void setQuota(int quota) throws InvalidDataException {
        if (quota <= 0) throw new InvalidDataException("Kuota harus lebih dari 0");
        this.quota = quota;
    }

    protected void addRequirement(Requirement r) { requirements.add(r); }
    protected void addCriterion(Criterion c) { criteria.add(c); }

    public List<Requirement> getRequirements() { return Collections.unmodifiableList(requirements); }
    public List<Criterion> getCriteria() { return Collections.unmodifiableList(criteria); }

    public void setWeight(String criterionName, double weight)
            throws DataNotFoundException, InvalidWeightException {
        for (Criterion c : criteria) {
            if (c.getName().equalsIgnoreCase(criterionName)) {
                c.setWeight(weight);
                return;
            }
        }
        throw new DataNotFoundException("Kriteria tidak ditemukan: " + criterionName);
    }

    public double totalWeight() {
        double sum = 0;
        for (Criterion c : criteria) sum += c.getWeight();
        return sum;
    }

    /** Total bobot harus tepat 100%. */
    public void validateWeights() throws InvalidWeightException {
        if (Math.abs(totalWeight() - 100.0) > 0.001) {
            throw new InvalidWeightException(
                    "Total bobot kriteria harus 100% (saat ini " + totalWeight() + "%)");
        }
    }

    @Override
    public String toString() { return name + " [" + getType() + ", kuota " + quota + "]"; }
}
