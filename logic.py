import csv
from array import array
from datetime import date, timedelta

APPLICATION_RULES = ("Mark range: 0-100", "Funded fee: R250.00", "Standard fee: R500.00")


class Learner:
    def __init__(self, learner_id, name, programme, quiz_mark, learner_type, registered_on):
        self.learner_id = learner_id
        self.name = name
        self.programme = programme
        self.mark = quiz_mark
        self.learner_type = learner_type
        self.registered_on = registered_on

    @property
    def mark(self):
        return self._mark

    @mark.setter
    def mark(self, value):
        if not isinstance(value, int) or not 0 <= value <= 100:
            raise ValueError("Quiz mark must be a whole number from 0 to 100")
        self._mark = value

    def outcome(self):
        return "PASS" if self.mark >= 60 else "AT RISK"

    def calculate_fee(self):
        return 500.00

    def follow_up_date(self):
        return self.registered_on + timedelta(days=14)


class FundedLearner(Learner):
    def calculate_fee(self):
        return 250.00


def normalise_record(row):
    learner_id = str(row.get("learner_id", "")).strip()
    name = str(row.get("name", "")).strip()
    programme = str(row.get("programme", "")).strip()
    learner_type = str(row.get("learner_type", "")).strip().title()
    registered_text = str(row.get("registered_on", "")).strip()

    if not all((learner_id, name, programme, learner_type, registered_text)):
        raise ValueError("Missing required field")
    if learner_type not in ("Standard", "Funded"):
        raise ValueError("Learner type must be Standard or Funded")

    try:
        mark = int(str(row.get("quiz_mark", "")).strip())
    except (ValueError, TypeError):
        raise ValueError("Quiz mark must be a whole number")
    if mark < 0 or mark > 100:
        raise ValueError("Quiz mark must be from 0 to 100")

    try:
        registered_on = date.fromisoformat(registered_text)
    except ValueError:
        raise ValueError("Registration date must use YYYY-MM-DD")

    cls = FundedLearner if learner_type == "Funded" else Learner
    return cls(learner_id, name, programme, mark, learner_type, registered_on)


def import_learners(csv_path):
    accepted = []
    rejected = []
    with open(csv_path, "r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            try:
                accepted.append(normalise_record(row))
            except (ValueError, TypeError, KeyError) as error:
                rejected.append((row, str(error)))
    accepted.sort(key=lambda learner: learner.learner_id)
    return accepted, rejected


def calculate_summary(learners):
    marks = array("i")
    pass_count = 0
    at_risk_count = 0
    programmes = set()
    total_fees = 0.0

    for learner in learners:
        marks.append(learner.mark)
        programmes.add(learner.programme)
        if learner.outcome() == "PASS":
            pass_count += 1
        else:
            at_risk_count += 1
        total_fees += learner.calculate_fee()

    return {
        "pass": pass_count,
        "at_risk": at_risk_count,
        "programmes": sorted(programmes),
        "total_fees": total_fees,
        "mark_count": len(marks),
        "mark_total": sum(marks),
        "rules": APPLICATION_RULES,
    }
