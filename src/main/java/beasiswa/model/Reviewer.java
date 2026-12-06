package beasiswa.model;

import beasiswa.exception.InvalidDataException;

/** Verifikator berkas: memeriksa dokumen pendaftar. */
public class Reviewer extends Person {
    public Reviewer(String id, String name, String email) throws InvalidDataException {
        super(id, name, email);
    }

    @Override
    public String getRole() { return "Verifikator"; }

    public void verifyDocument(Applicant applicant, DocumentType type) throws InvalidDataException {
        applicant.markDocumentVerified(type);
    }
}
