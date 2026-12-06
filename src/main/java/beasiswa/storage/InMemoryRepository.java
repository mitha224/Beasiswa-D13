package beasiswa.storage;

import beasiswa.model.Applicant;
import beasiswa.model.Application;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

/** Implementasi sementara di memori (dipakai untuk pengujian). */
public class InMemoryRepository implements DataRepository {
    private final List<Applicant> store = new ArrayList<>();
    private int resultSaves = 0;

    @Override public List<Applicant> loadApplicants() { return new ArrayList<>(store); }

    @Override public void saveApplicants(Collection<Applicant> applicants) {
        store.clear();
        store.addAll(applicants);
    }

    @Override public void saveResult(String scholarshipName, List<Application> applications) { resultSaves++; }

    public int getResultSaves() { return resultSaves; }
}
