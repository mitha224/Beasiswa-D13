package beasiswa.requirement;

import beasiswa.model.Applicant;
import beasiswa.model.DocumentType;

/** Dokumen wajib yang harus sudah diverifikasi oleh verifikator. */
public class DocumentRequirement extends Requirement {
    private final DocumentType type;

    public DocumentRequirement(DocumentType type) {
        super("Dokumen " + type.name());
        this.type = type;
    }

    @Override public boolean isMetBy(Applicant a) { return a.hasVerifiedDocument(type); }

    @Override public String failureMessage(Applicant a) {
        return a.findDocument(type).isPresent()
                ? "Dokumen " + type.name() + " belum diverifikasi"
                : "Dokumen " + type.name() + " belum diunggah";
    }

    @Override public String describe() { return "Dokumen terverifikasi: " + type.getLabel(); }
}
