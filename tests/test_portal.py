import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.services import PortalService, PortalError
from modules.storage import Storage
from modules.validators import parse_skills, EMAIL_RE, MOBILE_RE


class ValidatorTests(unittest.TestCase):
    def test_skills_parsed_and_deduplicated(self):
        self.assertEqual(parse_skills("Python, SQL , python"), ["python", "sql"])

    def test_skills_special_names(self):
        self.assertEqual(parse_skills("C++, C#, node.js"), ["c++", "c#", "node.js"])

    def test_empty_skills_rejected(self):
        with self.assertRaises(ValueError):
            parse_skills(" , ")

    def test_invalid_skill_rejected(self):
        with self.assertRaises(ValueError):
            parse_skills("python, @@@")

    def test_email(self):
        self.assertTrue(EMAIL_RE.match("a.b@x.com"))
        for bad in ("abc", "a@b", "@x.com", "a b@x.com"):
            self.assertFalse(EMAIL_RE.match(bad))

    def test_mobile(self):
        self.assertTrue(MOBILE_RE.match("9876543210"))
        for bad in ("12345", "1234567890", "98765432101", "98765abcde"):
            self.assertFalse(MOBILE_RE.match(bad))


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.svc = PortalService(Storage(self.dir))
        self.job = self.svc.add_job("Python Dev", "Acme", "Hyderabad",
                                    ["python", "sql"], 2, 500000, 900000)
        self.cand = self.svc.register_candidate("Ravi", "ravi@x.com", "9876543210",
                                                ["python"], 3)

    def test_ids_are_unique_and_sequential(self):
        job2 = self.svc.add_job("QA", "Acme", "Pune", ["testing"], 1, 1, 2)
        self.assertEqual((self.job.job_id, job2.job_id), ("J001", "J002"))

    def test_salary_range_validation(self):
        with self.assertRaises(PortalError):
            self.svc.add_job("X", "Y", "Z", ["a"], 0, 900, 100)

    def test_duplicate_email_and_mobile_rejected(self):
        with self.assertRaises(PortalError):
            self.svc.register_candidate("Other", "ravi@x.com", "9123456780", ["sql"], 1)
        with self.assertRaises(PortalError):
            self.svc.register_candidate("Other", "o@x.com", "9876543210", ["sql"], 1)

    def test_apply_success(self):
        app = self.svc.apply("C001", "J001")
        self.assertEqual(app.status, "Applied")

    def test_duplicate_application_rejected(self):
        self.svc.apply("C001", "J001")
        with self.assertRaises(PortalError):
            self.svc.apply("C001", "J001")

    def test_apply_unknown_candidate_or_job(self):
        with self.assertRaises(PortalError):
            self.svc.apply("C999", "J001")
        with self.assertRaises(PortalError):
            self.svc.apply("C001", "J999")

    def test_closed_job_rejects_applications(self):
        self.svc.close_job("J001")
        with self.assertRaises(PortalError):
            self.svc.apply("C001", "J001")

    def test_closed_job_cannot_be_edited_or_closed_twice(self):
        self.svc.close_job("J001")
        with self.assertRaises(PortalError):
            self.svc.update_job("J001", title="New")
        with self.assertRaises(PortalError):
            self.svc.close_job("J001")

    def test_status_transitions(self):
        app = self.svc.apply("C001", "J001")
        with self.assertRaises(PortalError):
            self.svc.update_application_status(app.application_id, "Selected")
        self.svc.update_application_status(app.application_id, "Shortlisted")
        self.svc.update_application_status(app.application_id, "Interview Scheduled")
        self.svc.update_application_status(app.application_id, "Selected")
        with self.assertRaises(PortalError):  # final status
            self.svc.update_application_status(app.application_id, "Rejected")

    def test_invalid_status_value_rejected(self):
        app = self.svc.apply("C001", "J001")
        with self.assertRaises(PortalError):
            self.svc.update_application_status(app.application_id, "Maybe")

    def test_search_jobs_and_candidates(self):
        self.assertEqual(len(self.svc.search_jobs(title="python")), 1)
        self.assertEqual(len(self.svc.search_jobs(location="pune")), 0)
        self.assertEqual(len(self.svc.search_jobs(skill="sql")), 1)
        self.assertEqual(len(self.svc.search_candidates(name="rav")), 1)
        self.assertEqual(len(self.svc.search_candidates(skill="java")), 0)

    def test_reports(self):
        self.svc.add_job("QA", "Acme", "Pune", ["testing"], 1, 1, 2)
        self.svc.apply("C001", "J001")
        self.svc.close_job("J002")
        self.assertEqual(self.svc.applications_per_job(), {"J001": 1, "J002": 0})
        self.assertEqual(len(self.svc.jobs_by_status("Open")), 1)
        self.assertEqual(len(self.svc.jobs_by_status("Closed")), 1)
        self.assertEqual(self.svc.status_summary()["Applied"], 1)

    def test_edits_are_reflected_in_applications(self):
        app = self.svc.apply("C001", "J001")
        self.svc.update_candidate("C001", name="Ravi Kumar")
        self.svc.update_job("J001", title="Senior Python Dev")
        name, job = self.svc.application_names(app)
        self.assertEqual(name, "Ravi Kumar")
        self.assertIn("Senior Python Dev", job)

    def test_persistence_after_restart(self):
        self.svc.apply("C001", "J001")
        again = PortalService(Storage(self.dir))
        self.assertEqual((len(again.jobs), len(again.candidates), len(again.applications)),
                         (1, 1, 1))
        new_job = again.add_job("QA", "Acme", "Pune", ["testing"], 1, 1, 2)
        self.assertEqual(new_job.job_id, "J002")  # IDs continue after restart


class StorageTests(unittest.TestCase):
    def test_missing_and_empty_file(self):
        d = tempfile.mkdtemp()
        st = Storage(d)
        self.assertEqual(st.load("nothing.json"), [])
        open(os.path.join(d, "empty.json"), "w").close()
        self.assertEqual(st.load("empty.json"), [])

    def test_corrupt_file_is_backed_up(self):
        d = tempfile.mkdtemp()
        path = os.path.join(d, "jobs.json")
        with open(path, "w") as f:
            f.write("{not valid json")
        self.assertEqual(Storage(d).load("jobs.json"), [])
        self.assertTrue(os.path.exists(path + ".corrupt"))


if __name__ == "__main__":
    unittest.main()
