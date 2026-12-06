package beasiswa.service;

import beasiswa.model.Application;
import beasiswa.model.Scholarship;
import java.util.Collections;
import java.util.List;

/** Hasil akhir satu putaran seleksi. */
public class SelectionResult {
    private final Scholarship scholarship;
    private final List<Application> recommended;
    private final List<Application> waitlist;
    private final List<Application> notSelected;
    private final List<Application> ineligible;

    public SelectionResult(Scholarship scholarship, List<Application> recommended, List<Application> waitlist,
                           List<Application> notSelected, List<Application> ineligible) {
        this.scholarship = scholarship;
        this.recommended = recommended;
        this.waitlist = waitlist;
        this.notSelected = notSelected;
        this.ineligible = ineligible;
    }

    public Scholarship getScholarship() { return scholarship; }
    public List<Application> getRecommended() { return Collections.unmodifiableList(recommended); }
    public List<Application> getWaitlist() { return Collections.unmodifiableList(waitlist); }
    public List<Application> getNotSelected() { return Collections.unmodifiableList(notSelected); }
    public List<Application> getIneligible() { return Collections.unmodifiableList(ineligible); }
    public int totalApplicants() {
        return recommended.size() + waitlist.size() + notSelected.size() + ineligible.size();
    }
}
