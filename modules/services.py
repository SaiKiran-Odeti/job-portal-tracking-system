"""Business logic: rules, searching, reports. No input()/print() of menus here."""
from datetime import date

from .models import (Job, Candidate, Application, OPEN, CLOSED, APPLICATION_STATUSES,
                    APPLIED, SHORTLISTED, INTERVIEW, SELECTED, REJECTED)

# Allowed status changes. Selected and Rejected are final.
TRANSITIONS = {
    APPLIED: (SHORTLISTED, REJECTED),
    SHORTLISTED: (INTERVIEW, REJECTED),
    INTERVIEW: (SELECTED, REJECTED),
    SELECTED: (),
    REJECTED: (),
}


class PortalError(Exception):
    """A business-rule violation (shown to the user, not a bug)."""


def _contains(text, query):
    return query.lower() in text.lower()


class PortalService:
    def __init__(self, storage):
        self._storage = storage
        self.jobs = {}
        self.candidates = {}
        self.applications = {}
        self._load()

    # ---------- persistence ----------
    def _load(self):
        for filename, cls, target, key in (
                ("jobs.json", Job, self.jobs, "job_id"),
                ("candidates.json", Candidate, self.candidates, "candidate_id"),
                ("applications.json", Application, self.applications, "application_id")):
            for record in self._storage.load(filename):
                try:
                    obj = cls.from_dict(record)
                    target[getattr(obj, key)] = obj
                except (KeyError, ValueError, TypeError):
                    print(f"Warning: skipped an invalid record in {filename}.")

    def save(self):
        self._storage.save("jobs.json", [j.to_dict() for j in self.jobs.values()])
        self._storage.save("candidates.json", [c.to_dict() for c in self.candidates.values()])
        self._storage.save("applications.json", [a.to_dict() for a in self.applications.values()])

    @staticmethod
    def _next_id(prefix, existing_ids):
        numbers = [int(i[len(prefix):]) for i in existing_ids if i[len(prefix):].isdigit()]
        return f"{prefix}{max(numbers, default=0) + 1:03d}"

    # ---------- lookups ----------
    def get_job(self, job_id):
        job = self.jobs.get(job_id.strip().upper())
        if job is None:
            raise PortalError(f"Job '{job_id}' not found.")
        return job

    def get_candidate(self, candidate_id):
        cand = self.candidates.get(candidate_id.strip().upper())
        if cand is None:
            raise PortalError(f"Candidate '{candidate_id}' not found.")
        return cand

    def get_application(self, application_id):
        app = self.applications.get(application_id.strip().upper())
        if app is None:
            raise PortalError(f"Application '{application_id}' not found.")
        return app

    # ---------- jobs ----------
    @staticmethod
    def _check_salary(smin, smax):
        if smin > smax:
            raise PortalError("Minimum salary cannot be greater than maximum salary.")

    def add_job(self, title, company, location, skills, min_experience, salary_min, salary_max):
        self._check_salary(salary_min, salary_max)
        job_id = self._next_id("J", self.jobs)
        job = Job(job_id, title, company, location, skills, min_experience, salary_min, salary_max)
        self.jobs[job_id] = job
        self.save()
        return job

    def update_job(self, job_id, title=None, company=None, location=None, skills=None,
                   min_experience=None, salary_min=None, salary_max=None):
        job = self.get_job(job_id)
        if not job.is_open:
            raise PortalError("Closed jobs cannot be edited.")
        new_min = job.salary_min if salary_min is None else salary_min
        new_max = job.salary_max if salary_max is None else salary_max
        self._check_salary(new_min, new_max)
        job.title = title or job.title
        job.company = company or job.company
        job.location = location or job.location
        job.skills = skills or job.skills
        if min_experience is not None:
            job.min_experience = min_experience
        job.salary_min, job.salary_max = new_min, new_max
        self.save()
        return job

    def close_job(self, job_id):
        job = self.get_job(job_id)
        if not job.is_open:
            raise PortalError("Job is already closed.")
        job.status = CLOSED
        self.save()
        return job

    def search_jobs(self, title=None, location=None, skill=None):
        results = []
        for job in self.jobs.values():
            if title and not _contains(job.title, title):
                continue
            if location and not _contains(job.location, location):
                continue
            if skill and not any(_contains(s, skill) for s in job.skills):
                continue
            results.append(job)
        return results

    # ---------- candidates ----------
    def register_candidate(self, name, email, mobile, skills, experience):
        if any(c.email == email for c in self.candidates.values()):
            raise PortalError("A candidate with this email already exists.")
        if any(c.mobile == mobile for c in self.candidates.values()):
            raise PortalError("A candidate with this mobile number already exists.")
        cid = self._next_id("C", self.candidates)
        cand = Candidate(cid, name, email, mobile, skills, experience)
        self.candidates[cid] = cand
        self.save()
        return cand

    def update_candidate(self, candidate_id, name=None, email=None, mobile=None,
                         skills=None, experience=None):
        cand = self.get_candidate(candidate_id)
        for other in self.candidates.values():
            if other is cand:
                continue
            if email and other.email == email:
                raise PortalError("Another candidate already uses this email.")
            if mobile and other.mobile == mobile:
                raise PortalError("Another candidate already uses this mobile number.")
        cand.name = name or cand.name
        cand.email = email or cand.email
        cand.mobile = mobile or cand.mobile
        cand.skills = skills or cand.skills
        if experience is not None:
            cand.experience = experience
        self.save()
        return cand

    def search_candidates(self, name=None, skill=None):
        results = []
        for cand in self.candidates.values():
            if name and not _contains(cand.name, name):
                continue
            if skill and not any(_contains(s, skill) for s in cand.skills):
                continue
            results.append(cand)
        return results

    # ---------- applications ----------
    def apply(self, candidate_id, job_id):
        cand = self.get_candidate(candidate_id)
        job = self.get_job(job_id)
        if not job.is_open:
            raise PortalError("This job is closed and not accepting applications.")
        if any(a.candidate_id == cand.candidate_id and a.job_id == job.job_id
               for a in self.applications.values()):
            raise PortalError("This candidate has already applied for this job.")
        app_id = self._next_id("A", self.applications)
        app = Application(app_id, cand.candidate_id, job.job_id, date.today().isoformat())
        self.applications[app_id] = app
        self.save()
        return app

    def update_application_status(self, application_id, new_status):
        app = self.get_application(application_id)
        if new_status not in APPLICATION_STATUSES:
            raise PortalError("Invalid status.")
        if new_status not in TRANSITIONS[app.status]:
            allowed = ", ".join(TRANSITIONS[app.status]) or "none (final status)"
            raise PortalError(f"Cannot move from '{app.status}' to '{new_status}'. Allowed: {allowed}")
        app.status = new_status
        self.save()
        return app

    def applications_for_candidate(self, candidate_id):
        cand = self.get_candidate(candidate_id)
        return [a for a in self.applications.values() if a.candidate_id == cand.candidate_id]

    def search_applications(self, status=None, job_id=None, candidate_id=None):
        results = []
        for app in self.applications.values():
            if status and app.status != status:
                continue
            if job_id and app.job_id != job_id.strip().upper():
                continue
            if candidate_id and app.candidate_id != candidate_id.strip().upper():
                continue
            results.append(app)
        return results

    def application_names(self, app):
        """Look up current names, so edits to jobs/candidates are always reflected."""
        cand = self.candidates.get(app.candidate_id)
        job = self.jobs.get(app.job_id)
        return (cand.name if cand else "(deleted)",
                f"{job.title} @ {job.company}" if job else "(deleted)")

    # ---------- reports ----------
    def jobs_by_status(self, status):
        return [j for j in self.jobs.values() if j.status == status]

    def applications_per_job(self):
        counts = {job_id: 0 for job_id in self.jobs}
        for app in self.applications.values():
            counts[app.job_id] = counts.get(app.job_id, 0) + 1
        return counts

    def status_summary(self):
        summary = {s: 0 for s in APPLICATION_STATUSES}
        for app in self.applications.values():
            summary[app.status] += 1
        return summary
