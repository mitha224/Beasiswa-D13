package beasiswa.storage;

import beasiswa.exception.StorageException;
import beasiswa.model.Applicant;
import beasiswa.model.Application;
import java.util.Collection;
import java.util.List;

/** Abstraksi penyimpanan data; dapat diganti implementasinya (CSV, memori, dst). */
public interface DataRepository {
    List<Applicant> loadApplicants() throws StorageException;

    void saveApplicants(Collection<Applicant> applicants) throws StorageException;

    void saveResult(String scholarshipName, List<Application> applications) throws StorageException;
}
