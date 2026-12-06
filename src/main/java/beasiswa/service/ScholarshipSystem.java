package beasiswa.service;

import beasiswa.exception.*;
import beasiswa.model.*;
import beasiswa.storage.DataRepository;
import java.util.*;

/** Facade: titik masuk logika aplikasi bagi UI maupun pengujian. */
public class ScholarshipSystem {
    private final DataRepository repository;
    private final Map<String, Applicant> applicants = new LinkedHashMap<>();
    private final Map<String, Scholarship> scholarships = new LinkedHashMap<>();
    private final SelectionService service = new SelectionService();
    private final Reviewer reviewer;

    public ScholarshipSystem(DataRepository repository, Reviewer reviewer) {
        this.repository = repository;
        this.reviewer = reviewer;
    }

    public void load() throws StorageException {
        for (Applicant a : repository.loadApplicants()) applicants.put(a.getId(), a);
    }

    public void save() throws StorageException { repository.saveApplicants(applicants.values()); }

    public void addApplicant(Applicant a) throws DuplicateApplicationException {
        if (applicants.containsKey(a.getId())) {
            throw new DuplicateApplicationException("ID pendaftar sudah dipakai: " + a.getId());
        }
        for (Applicant x : applicants.values()) {
            if (x.getNim().equals(a.getNim())) {
                throw new DuplicateApplicationException("NIM sudah terdaftar: " + a.getNim());
            }
        }
        applicants.put(a.getId(), a);
    }

    public void removeApplicant(String id) throws DataNotFoundException {
        if (applicants.remove(id) == null) throw new DataNotFoundException("Pendaftar tidak ditemukan: " + id);
    }

    public Applicant findApplicant(String id) throws DataNotFoundException {
        Applicant a = applicants.get(id);
        if (a == null) throw new DataNotFoundException("Pendaftar tidak ditemukan: " + id);
        return a;
    }

    public void addScholarship(Scholarship s) { scholarships.put(s.getId(), s); }

    public Scholarship findScholarship(String id) throws DataNotFoundException {
        Scholarship s = scholarships.get(id);
        if (s == null) throw new DataNotFoundException("Beasiswa tidak ditemukan: " + id);
        return s;
    }

    public Application register(String applicantId, String scholarshipId) throws ScholarshipException {
        return service.register(findApplicant(applicantId), findScholarship(scholarshipId));
    }

    public void verifyDocument(String applicantId, DocumentType type) throws ScholarshipException {
        reviewer.verifyDocument(findApplicant(applicantId), type);
    }

    public SelectionResult runSelection(String scholarshipId) throws ScholarshipException {
        return service.runSelection(findScholarship(scholarshipId));
    }

    public void exportResult(String scholarshipId) throws ScholarshipException {
        Scholarship s = findScholarship(scholarshipId);
        List<Application> apps = new ArrayList<>(service.getApplications(s));
        apps.sort(Comparator.comparingInt((Application a) -> a.getRank() == 0 ? Integer.MAX_VALUE : a.getRank()));
        repository.saveResult(s.getName(), apps);
    }

    public Collection<Applicant> getApplicants() { return Collections.unmodifiableCollection(applicants.values()); }
    public Collection<Scholarship> getScholarships() { return Collections.unmodifiableCollection(scholarships.values()); }
    public SelectionService getService() { return service; }
    public Reviewer getReviewer() { return reviewer; }
}
