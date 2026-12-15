"""Entity classes: Job, Candidate, Application."""

OPEN = "Open"
CLOSED = "Closed"
JOB_STATUSES = (OPEN, CLOSED)

APPLIED = "Applied"
SHORTLISTED = "Shortlisted"
INTERVIEW = "Interview Scheduled"
SELECTED = "Selected"
REJECTED = "Rejected"
APPLICATION_STATUSES = (APPLIED, SHORTLISTED, INTERVIEW, SELECTED, REJECTED)


class Job:
    def __init__(self, job_id, title, company, location, skills,
                 min_experience, salary_min, salary_max, status=OPEN):
        self.job_id = job_id
        self.title = title
        self.company = company
        self.location = location
        self.skills = list(skills)
        self.min_experience = min_experience
        self.salary_min = salary_min
        self.salary_max = salary_max
        self._status = OPEN
        self.status = status  # goes through the validating setter

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in JOB_STATUSES:
            raise ValueError(f"Invalid job status: {value}")
        self._status = value

    @property
    def is_open(self):
        return self._status == OPEN

    @property
    def salary_range(self):
        return f"{self.salary_min}-{self.salary_max}"

    def to_dict(self):
        return {"job_id": self.job_id, "title": self.title, "company": self.company,
                "location": self.location, "skills": self.skills,
                "min_experience": self.min_experience, "salary_min": self.salary_min,
                "salary_max": self.salary_max, "status": self._status}

    @classmethod
    def from_dict(cls, d):
        return cls(d["job_id"], d["title"], d["company"], d["location"], d["skills"],
                   int(d["min_experience"]), int(d["salary_min"]), int(d["salary_max"]),
                   d["status"])


class Candidate:
    def __init__(self, candidate_id, name, email, mobile, skills, experience):
        self.candidate_id = candidate_id
        self.name = name
        self.email = email
        self.mobile = mobile
        self.skills = list(skills)
        self.experience = experience

    def to_dict(self):
        return {"candidate_id": self.candidate_id, "name": self.name, "email": self.email,
                "mobile": self.mobile, "skills": self.skills, "experience": self.experience}

    @classmethod
    def from_dict(cls, d):
        return cls(d["candidate_id"], d["name"], d["email"], d["mobile"],
                   d["skills"], int(d["experience"]))


class Application:
    def __init__(self, application_id, candidate_id, job_id, application_date, status=APPLIED):
        self.application_id = application_id
        self.candidate_id = candidate_id
        self.job_id = job_id
        self.application_date = application_date
        self._status = APPLIED
        self.status = status

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in APPLICATION_STATUSES:
            raise ValueError(f"Invalid application status: {value}")
        self._status = value

    def to_dict(self):
        return {"application_id": self.application_id, "candidate_id": self.candidate_id,
                "job_id": self.job_id, "application_date": self.application_date,
                "status": self._status}

    @classmethod
    def from_dict(cls, d):
        return cls(d["application_id"], d["candidate_id"], d["job_id"],
                   d["application_date"], d["status"])
