
import subprocess
import sys

MODULES = {
    "1": ("LinkedIn Post Collection", "linkedin_search.py"),
    "2": ("Recruiter Approval", "approve_recruiters.py"),
    "3": ("Email Outreach", "email_outreach.py"),
    "4": ("Follow-up Tracker", "followup_tracker.py"),
    "5": ("Analytics Report", "analytics.py"),
    "6": ("Gmail Reply Detection", "imap_reply_detector.py"),
    "7": ("HTML Analytics Dashboard", "dashboard.py"),
}

def main():
    while True:
        print("\n====================================")
        print("     C2C RECRUITMENT AUTOMATION")
        print("====================================")
        print("1. Collect LinkedIn Posts")
        print("2. Review and Approve Recruiters")
        print("3. Send Recruiter Emails")
        print("4. Check Follow-up Due Dates")
        print("5. View Analytics")
        print("6. Check Recruiter Replies")
        print("7. Generate HTML Dashboard")
        print("8. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "8":
            print("Thank you for using C2C Automation!")
            break

        if choice in MODULES:
            name, script = MODULES[choice]
            print(f"\nStarting {name}...\n")

            result = subprocess.run(
                [sys.executable, script],
                check=False
            )

            if result.returncode == 0:
                print(f"\n{name} completed.")
            else:
                print(f"\n{name} stopped with an error.")

            input("\nPress Enter to return to the main menu.")

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
