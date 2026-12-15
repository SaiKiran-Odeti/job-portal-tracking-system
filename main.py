"""Console UI for the Job Portal & Application Tracking System."""
import os

from modules.models import APPLICATION_STATUSES, OPEN, CLOSED
from modules.services import PortalService, PortalError
from modules.storage import Storage
from modules.validators import (ask_text, ask_int, ask_email, ask_mobile, ask_skills, ask_choice)


# ---------- display helpers ----------
def show_jobs(jobs):
    if not jobs:
        print("  No jobs found.")
        return
    for j in jobs:
        print(f"  {j.job_id} | {j.title} | {j.company} | {j.location} | "
              f"Skills: {', '.join(j.skills)} | Exp: {j.min_experience}+ yrs | "
              f"Salary: {j.salary_range} | {j.status}")


def show_candidates(candidates):
    if not candidates:
        print("  No candidates found.")
        return
    for c in candidates:
        print(f"  {c.candidate_id} | {c.name} | {c.email} | {c.mobile} | "
              f"Skills: {', '.join(c.skills)} | Exp: {c.experience} yrs")


def show_applications(service, apps):
    if not apps:
        print("  No applications found.")
        return
    for a in apps:
        cand_name, job_desc = service.application_names(a)
        print(f"  {a.application_id} | {a.candidate_id} {cand_name} -> {a.job_id} {job_desc} | "
              f"{a.application_date} | {a.status}")


def pick_status(prompt="Choose status:"):
    print(prompt)
    for i, s in enumerate(APPLICATION_STATUSES, 1):
        print(f"  {i}. {s}")
    choice = ask_choice("Option: ", [str(i) for i in range(1, len(APPLICATION_STATUSES) + 1)])
    return APPLICATION_STATUSES[int(choice) - 1]


# ---------- job menu ----------
def job_menu(service):
    while True:
        print("\n--- JOB MANAGEMENT ---\n1. Add job\n2. View jobs\n3. Search jobs\n"
              "4. Update job\n5. Close job\n0. Back")
        choice = ask_choice("Option: ", ["0", "1", "2", "3", "4", "5"])
        try:
            if choice == "0":
                return
            elif choice == "1":
                title = ask_text("Job title: ")
                company = ask_text("Company: ")
                location = ask_text("Location: ")
                skills = ask_skills("Required skills (comma separated): ")
                exp = ask_int("Minimum experience (years): ", 0, 60)
                smin = ask_int("Minimum salary: ", 0)
                smax = ask_int("Maximum salary: ", 0)
                job = service.add_job(title, company, location, skills, exp, smin, smax)
                print(f"Job added with ID {job.job_id}.")
            elif choice == "2":
                show_jobs(list(service.jobs.values()))
            elif choice == "3":
                print("Leave a field blank to ignore it.")
                title = ask_text("Title contains: ", optional=True)
                location = ask_text("Location contains: ", optional=True)
                skill = ask_text("Skill contains: ", optional=True)
                show_jobs(service.search_jobs(title, location, skill))
            elif choice == "4":
                job = service.get_job(ask_text("Job ID: "))
                show_jobs([job])
                print("Press Enter to keep the current value.")
                service.update_job(
                    job.job_id,
                    title=ask_text("New title: ", True),
                    company=ask_text("New company: ", True),
                    location=ask_text("New location: ", True),
                    skills=ask_skills("New skills: ", True),
                    min_experience=ask_int("New min experience: ", 0, 60, True),
                    salary_min=ask_int("New min salary: ", 0, optional=True),
                    salary_max=ask_int("New max salary: ", 0, optional=True))
                print("Job updated.")
            elif choice == "5":
                job = service.close_job(ask_text("Job ID to close: "))
                print(f"Job {job.job_id} closed.")
        except PortalError as err:
            print(f"Error: {err}")


# ---------- candidate menu ----------
def candidate_menu(service):
    while True:
        print("\n--- CANDIDATE MANAGEMENT ---\n1. Register candidate\n2. View candidates\n"
              "3. Search candidates\n4. Update candidate profile\n0. Back")
        choice = ask_choice("Option: ", ["0", "1", "2", "3", "4"])
        try:
            if choice == "0":
                return
            elif choice == "1":
                name = ask_text("Name: ")
                email = ask_email("Email: ")
                mobile = ask_mobile("Mobile: ")
                skills = ask_skills("Skills (comma separated): ")
                exp = ask_int("Experience (years): ", 0, 60)
                cand = service.register_candidate(name, email, mobile, skills, exp)
                print(f"Candidate registered with ID {cand.candidate_id}.")
            elif choice == "2":
                show_candidates(list(service.candidates.values()))
            elif choice == "3":
                print("Leave a field blank to ignore it.")
                name = ask_text("Name contains: ", optional=True)
                skill = ask_text("Skill contains: ", optional=True)
                show_candidates(service.search_candidates(name, skill))
            elif choice == "4":
                cand = service.get_candidate(ask_text("Candidate ID: "))
                show_candidates([cand])
                print("Press Enter to keep the current value.")
                service.update_candidate(
                    cand.candidate_id,
                    name=ask_text("New name: ", True),
                    email=ask_email("New email: ", True),
                    mobile=ask_mobile("New mobile: ", True),
                    skills=ask_skills("New skills: ", True),
                    experience=ask_int("New experience: ", 0, 60, True))
                print("Profile updated.")
        except PortalError as err:
            print(f"Error: {err}")


# ---------- application menu ----------
def application_menu(service):
    while True:
        print("\n--- APPLICATION MANAGEMENT ---\n1. Apply for job\n2. View all applications\n"
              "3. View candidate applications\n4. Update application status\n"
              "5. Search applications\n0. Back")
        choice = ask_choice("Option: ", ["0", "1", "2", "3", "4", "5"])
        try:
            if choice == "0":
                return
            elif choice == "1":
                cid = ask_text("Candidate ID: ")
                jid = ask_text("Job ID: ")
                app = service.apply(cid, jid)
                print(f"Application submitted. ID: {app.application_id}")
            elif choice == "2":
                show_applications(service, list(service.applications.values()))
            elif choice == "3":
                apps = service.applications_for_candidate(ask_text("Candidate ID: "))
                show_applications(service, apps)
            elif choice == "4":
                app = service.get_application(ask_text("Application ID: "))
                show_applications(service, [app])
                new_status = pick_status("New status:")
                service.update_application_status(app.application_id, new_status)
                print("Status updated.")
            elif choice == "5":
                print("Leave a field blank to ignore it.")
                jid = ask_text("Job ID: ", optional=True)
                cid = ask_text("Candidate ID: ", optional=True)
                use_status = ask_choice("Filter by status? (y/n): ", ["y", "n"])
                status = pick_status() if use_status == "y" else None
                show_applications(service, service.search_applications(status, jid, cid))
        except PortalError as err:
            print(f"Error: {err}")


# ---------- reports ----------
def report_menu(service):
    while True:
        print("\n--- REPORTS ---\n1. Open jobs\n2. Closed jobs\n3. Applications per job\n"
              "4. Candidate application history\n5. Application status summary\n0. Back")
        choice = ask_choice("Option: ", ["0", "1", "2", "3", "4", "5"])
        try:
            if choice == "0":
                return
            elif choice == "1":
                show_jobs(service.jobs_by_status(OPEN))
            elif choice == "2":
                show_jobs(service.jobs_by_status(CLOSED))
            elif choice == "3":
                counts = service.applications_per_job()
                if not counts:
                    print("  No jobs available.")
                for job_id, count in counts.items():
                    job = service.jobs.get(job_id)
                    title = job.title if job else "(deleted)"
                    print(f"  {job_id} | {title} | Applications: {count}")
            elif choice == "4":
                apps = service.applications_for_candidate(ask_text("Candidate ID: "))
                show_applications(service, apps)
            elif choice == "5":
                for status, count in service.status_summary().items():
                    print(f"  {status}: {count}")
        except PortalError as err:
            print(f"Error: {err}")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    service = PortalService(Storage(os.path.join(base_dir, "data")))
    while True:
        print("\n===== JOB PORTAL & APPLICATION TRACKING =====\n1. Jobs\n2. Candidates\n"
              "3. Applications\n4. Reports\n0. Exit")
        choice = ask_choice("Option: ", ["0", "1", "2", "3", "4"])
        if choice == "0":
            print("Goodbye!")
            break
        {"1": job_menu, "2": candidate_menu, "3": application_menu, "4": report_menu}[choice](service)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting. All saved data is safe.")
