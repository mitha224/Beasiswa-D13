package beasiswa.requirement;

import beasiswa.model.Applicant;

/** Persyaratan beasiswa (abstraksi). Tiap subclass menentukan aturan sendiri. */
public abstract class Requirement {
    private final String name;

    protected Requirement(String name) { this.name = name; }

    public String getName() { return name; }

    /** @return true jika pendaftar memenuhi persyaratan ini. */
    public abstract boolean isMetBy(Applicant applicant);

    /** Pesan alasan jika tidak terpenuhi. */
    public abstract String failureMessage(Applicant applicant);

    /** Deskripsi aturan untuk ditampilkan. */
    public abstract String describe();

    @Override
    public String toString() { return describe(); }
}
