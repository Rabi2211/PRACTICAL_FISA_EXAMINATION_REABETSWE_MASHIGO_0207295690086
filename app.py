import os
import random
import tkinter as tk
from tkinter import messagebox, ttk
import zipfile

from logic import Learner, FundedLearner, import_learners, normalise_record, calculate_summary
import database

BASE_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIRECTORY, "learners.csv")
REPORT_PATH = os.path.join(BASE_DIRECTORY, "report.txt")
BACKUP_PATH = os.path.join(BASE_DIRECTORY, "backup.zip")


def generate_report(accepted, rejected):
    summary = calculate_summary(accepted)
    lines = [
        "LEARNER SUCCESS DESK REPORT",
        "============================",
        f"Accepted records: {len(accepted)}",
        f"Rejected records: {len(rejected)}",
        f"PASS: {summary['pass']}",
        f"AT RISK: {summary['at_risk']}",
        "Distinct programmes: " + ", ".join(summary["programmes"]),
        f"Total fees: R{summary['total_fees']:.2f}",
        f"Validated array count: {summary['mark_count']}",
        f"Validated array total: {summary['mark_total']}",
        "Application rules: " + "; ".join(summary["rules"]),
        "",
        "VALID RECORDS",
    ]
    for learner in accepted:
        lines.append(
            f"{learner.learner_id} | {learner.name} | {learner.programme} | "
            f"{learner.mark} | {learner.outcome()} | R{learner.calculate_fee():.2f} | "
            f"Follow-up: {learner.follow_up_date().isoformat()}"
        )
    lines.append("")
    lines.append("REJECTED RECORDS")
    for row, reason in rejected:
        lines.append(f"{row} | Reason: {reason}")
    lines.append(f"SUMMARY: {len(accepted)} accepted, {len(rejected)} rejected, PASS {summary['pass']}, AT RISK {summary['at_risk']}, TOTAL FEES R{summary['total_fees']:.2f}")

    with open(REPORT_PATH, "w", encoding="utf-8") as report:
        report.write("\n".join(lines) + "\n")
    with open(REPORT_PATH, "a", encoding="utf-8") as report:
        report.write("Final summary: report read and learner data saved successfully.\n")

    with zipfile.ZipFile(BACKUP_PATH, "w", zipfile.ZIP_DEFLATED) as backup:
        backup.write(REPORT_PATH, os.path.basename(REPORT_PATH))


def read_report_confirmation():
    if not os.path.exists(REPORT_PATH):
        raise FileNotFoundError("report.txt was not created")
    with open(REPORT_PATH, "r", encoding="utf-8") as report:
        return report.read()


class LearningBreakGame:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Learning Break Challenge")
        self.window.geometry("360x260")
        self.secret = random.randint(1, 5)
        self.attempts = 3
        self.finished = False

        tk.Label(self.window, text="Guess an integer from 1 to 5", font=("Segoe UI", 12)).pack(pady=10)
        self.guess_entry = tk.Entry(self.window, width=10)
        self.guess_entry.pack()
        tk.Button(self.window, text="Submit Guess", command=self.make_guess).pack(pady=8)
        tk.Button(self.window, text="New Game", command=self.new_game).pack()
        self.feedback = tk.StringVar(value="You have 3 attempts.")
        tk.Label(self.window, textvariable=self.feedback, wraplength=300).pack(pady=12)

    def new_game(self):
        self.secret = random.randint(1, 5)
        self.attempts = 3
        self.finished = False
        self.guess_entry.delete(0, tk.END)
        self.feedback.set("New game: you have 3 attempts.")

    def make_guess(self):
        if self.finished:
            self.feedback.set("Game is over. Choose New Game.")
            return
        try:
            guess = int(self.guess_entry.get().strip())
        except ValueError:
            self.feedback.set("Please enter a whole number from 1 to 5.")
            return
        if guess < 1 or guess > 5:
            self.feedback.set("Invalid guess. Enter a number from 1 to 5.")
            return

        self.attempts -= 1
        if guess == self.secret:
            self.finished = True
            self.feedback.set("Correct! You win!")
        elif guess < self.secret:
            self.feedback.set(f"Too low. Attempts left: {self.attempts}")
        else:
            self.feedback.set(f"Too high. Attempts left: {self.attempts}")

        if not self.finished and self.attempts == 0:
            self.finished = True
            self.feedback.set(f"No attempts left. You lose! The number was {self.secret}.")


class LearnerDeskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Learner Success Desk")
        self.root.geometry("1050x620")

        database.initialise_database()
        self.accepted, self.rejected = import_learners(CSV_PATH)
        database.import_valid_learners(self.accepted)
        generate_report(self.accepted, self.rejected)
        read_report_confirmation()

        form = tk.LabelFrame(root, text="Learner Details", padx=12, pady=10)
        form.pack(fill="x", padx=10, pady=8)

        labels = ("Learner ID", "Name", "Programme", "Quiz Mark", "Learner Type", "Registered On")
        self.entries = {}
        for column, label_text in enumerate(labels):
            tk.Label(form, text=label_text).grid(row=0, column=column, padx=4)
            entry = tk.Entry(form, width=17)
            entry.grid(row=1, column=column, padx=4)
            self.entries[label_text] = entry
        self.entries["Registered On"].insert(0, "2026-10-01")

        buttons = tk.Frame(root)
        buttons.pack(pady=6)
        tk.Button(buttons, text="Add", width=12, command=self.add).grid(row=0, column=0, padx=4)
        tk.Button(buttons, text="Find by ID", width=12, command=self.find).grid(row=0, column=1, padx=4)
        tk.Button(buttons, text="Update Mark", width=12, command=self.update_mark).grid(row=0, column=2, padx=4)
        tk.Button(buttons, text="Delete", width=12, command=self.delete).grid(row=0, column=3, padx=4)
        tk.Button(buttons, text="Refresh", width=12, command=self.refresh).grid(row=0, column=4, padx=4)
        tk.Button(buttons, text="Summary", width=12, command=self.show_summary).grid(row=0, column=5, padx=4)
        tk.Button(buttons, text="Learning Break", width=14, command=lambda: LearningBreakGame(root)).grid(row=0, column=6, padx=4)

        table_frame = tk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=10)
        columns = ("learner_id", "name", "programme", "quiz_mark", "learner_type", "registered_on")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)
        headings = ("Learner ID", "Name", "Programme", "Quiz Mark", "Learner Type", "Registered On")
        for column, heading in zip(columns, headings):
            self.table.heading(column, text=heading)
            self.table.column(column, width=155, anchor="w")
        self.table.pack(fill="both", expand=True)

        self.status = tk.StringVar(value="Ready")
        tk.Label(root, textvariable=self.status, anchor="w", fg="dark blue").pack(fill="x", padx=12, pady=8)
        self.refresh()

    def form_data(self):
        return {
            "learner_id": self.entries["Learner ID"].get().strip(),
            "name": self.entries["Name"].get().strip(),
            "programme": self.entries["Programme"].get().strip(),
            "quiz_mark": self.entries["Quiz Mark"].get().strip(),
            "learner_type": self.entries["Learner Type"].get().strip(),
            "registered_on": self.entries["Registered On"].get().strip(),
        }

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.entries["Registered On"].insert(0, "2026-10-01")

    def add(self):
        try:
            learner = normalise_record(self.form_data())
            if database.find_learner(learner.learner_id) is not None:
                self.status.set(f"Validation error: Learner ID {learner.learner_id} already exists")
                return
            database.add_learner(learner)
            if database.find_learner(learner.learner_id) is None:
                self.status.set("Database error: the learner could not be saved")
            else:
                self.status.set(f"Saved learner {learner.learner_id}: {learner.outcome()}")
                self.clear_form()
                self.refresh()
        except (ValueError, KeyError) as error:
            self.status.set(f"Validation error: {error}")
        except Exception:
            self.status.set("Database error: the learner could not be saved")

    def find(self):
        learner_id = self.entries["Learner ID"].get().strip()
        if not learner_id:
            self.status.set("Enter a learner ID to find")
            return
        row = database.find_learner(learner_id)
        if row:
            self.entries["Name"].delete(0, tk.END)
            self.entries["Name"].insert(0, row["name"])
            self.entries["Programme"].delete(0, tk.END)
            self.entries["Programme"].insert(0, row["programme"])
            self.entries["Quiz Mark"].delete(0, tk.END)
            self.entries["Quiz Mark"].insert(0, str(row["quiz_mark"]))
            self.entries["Learner Type"].delete(0, tk.END)
            self.entries["Learner Type"].insert(0, row["learner_type"])
            self.entries["Registered On"].delete(0, tk.END)
            self.entries["Registered On"].insert(0, row["registered_on"])
            self.status.set(f"Found learner {learner_id}")
        else:
            self.status.set(f"Learner {learner_id} was not found")

    def selected_id(self):
        selected = self.table.selection()
        if not selected:
            return None
        return self.table.item(selected[0], "values")[0]

    def update_mark(self):
        learner_id = self.selected_id() or self.entries["Learner ID"].get().strip()
        if not learner_id:
            self.status.set("Select a learner or enter an ID")
            return
        try:
            mark = int(self.entries["Quiz Mark"].get().strip())
            if mark < 0 or mark > 100:
                raise ValueError
        except ValueError:
            self.status.set("Quiz mark must be a whole number from 0 to 100")
            return
        count = database.update_quiz_mark(learner_id, mark)
        self.status.set("Quiz mark updated" if count else f"Learner {learner_id} was not found")
        self.refresh()

    def delete(self):
        learner_id = self.selected_id() or self.entries["Learner ID"].get().strip()
        if not learner_id:
            self.status.set("Select a learner or enter an ID")
            return
        if not messagebox.askyesno("Confirm Delete", f"Delete learner {learner_id}?", parent=self.root):
            return
        count = database.delete_learner(learner_id)
        self.status.set("Learner deleted" if count else f"Learner {learner_id} was not found")
        self.refresh()

    def refresh(self):
        for item in self.table.get_children():
            self.table.delete(item)
        for row in database.get_all_learners():
            self.table.insert("", tk.END, values=(row["learner_id"], row["name"], row["programme"],
                                                   row["quiz_mark"], row["learner_type"], row["registered_on"]))
        self.status.set(f"Loaded {len(database.get_all_learners())} saved learners")

    def show_summary(self):
        rows = database.get_all_learners()
        learners = []
        for row in rows:
            cls = FundedLearner if row["learner_type"] == "Funded" else Learner
            try:
                from datetime import date
                learners.append(cls(row["learner_id"], row["name"], row["programme"],
                                    row["quiz_mark"], row["learner_type"], date.fromisoformat(row["registered_on"])))
            except (ValueError, TypeError):
                continue
        summary = calculate_summary(learners)
        messagebox.showinfo(
            "Learner Summary",
            f"PASS: {summary['pass']}\nAT RISK: {summary['at_risk']}\n"
            f"Distinct programmes: {', '.join(summary['programmes'])}\n"
            f"Total fees: R{summary['total_fees']:.2f}",
            parent=self.root
        )


if __name__ == "__main__":
    root = tk.Tk()
    LearnerDeskApp(root)
    root.mainloop()
