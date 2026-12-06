package beasiswa.model;

/** Dokumen yang diunggah pendaftar; dapat diverifikasi oleh verifikator. */
public class Document {
    private final DocumentType type;
    private boolean verified;

    public Document(DocumentType type, boolean verified) {
        this.type = type;
        this.verified = verified;
    }

    public DocumentType getType() { return type; }
    public boolean isVerified() { return verified; }
    void markVerified() { this.verified = true; }   // package-private: hanya lewat Applicant/Reviewer
}
