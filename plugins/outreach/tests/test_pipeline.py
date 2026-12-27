"""Rule-check and safety tests for pipeline.py. Free, no model calls: python3 -m unittest discover plugins/outreach/tests"""
import csv, json, subprocess, sys, tempfile, unittest
from pathlib import Path

PIPELINE = Path(__file__).parents[1] / "scripts" / "pipeline.py"
ICP = "Clinics"
GOOD = {
    "research_notes": [{"fact": "Runs 6 clinics in two cities", "source_url": "https://example.com/about"}], "hook": "specific",
    "subject": "Northside bookings",
    "email_1": "Hi Dana,\n\nSaw that Northside runs 6 clinics now. Do bookings slip away after hours?\n\nWe can get every missed call returned the same day. Worth exploring?",
    "email_2": "Hi Dana,\n\nWe did this for Harbor Dental, who now return 150 missed calls a week.\n\nHappy to send a one page outline.",
    "email_3": "Hi Dana,\n\nRescheduling is often the other headache.\n\nCould we find a time for a short call next week?",
    "email_4": "Hi Dana,\n\nIs someone else looking after this?\n\nIf so, point me their way and I'll leave you be.",
}


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.w = Path(self.tmp.name)
        (self.w / "outreach.json").write_text(json.dumps({"icps": [ICP], "email_status": {"send": ["valid"]}, "writer": {}}))
        (self.w / "clients.md").write_text("- **Harbor Dental** (5 sites). **Measured:** 150 missed calls returned a week.\n")
        (self.w / "leads").mkdir()
        header = self.run_("schema").strip().split(",")
        with open(self.w / "leads" / f"{ICP}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, header); w.writeheader()
            for email, status in [("dana@northside.example", "valid"), ("lee@westside.example", "catch-all"), ("sam@eastside.example", "")]:
                w.writerow({"Email": email, "First Name": email.split("@")[0].title(), "Company": "Northside", "Email status": status})

    def run_(self, *args):
        r = subprocess.run([sys.executable, str(PIPELINE), "-w", str(self.w), *args], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def write(self, **changes):
        self.run_("batch", "--icp", ICP)
        out = self.w / "writer/runs/out/dana-northside-example.json"
        out.write_text(json.dumps({**GOOD, **changes}))
        return self.run_("check")

    def test_clean_sequence_passes(self):
        self.assertIn("clean 1", self.write())

    def test_only_verified_addresses_are_batched(self):
        self.assertIn("1 leads in 1 batches", self.run_("batch", "--icp", ICP))

    def test_invented_number_fails(self):
        self.assertIn("unsourced number 40%", self.write(email_2=GOOD["email_2"].replace("150 missed calls", "40% more bookings")))

    def test_part_of_a_real_number_does_not_pass(self):
        self.assertIn("unsourced number 15", self.write(email_2=GOOD["email_2"].replace("150 missed calls", "15 lost patients")))

    def test_copy_rules(self):
        for field, text, expect in [
            ("email_1", GOOD["email_1"] + " https://x.example", "e1 link"),
            ("email_1", GOOD["email_1"].replace("Worth exploring?", "Open to a quick call?"), "e1 asks for a call"),
            ("email_2", GOOD["email_2"].replace("Harbor Dental", "a dental group"), "e2 names no client"),
            ("email_3", GOOD["email_3"].replace("headache.", "headache — really."), "e3 dash"),
            ("email_4", GOOD["email_4"].replace("Dana", "Lee"), "e4 greeting name"),
            ("email_4", GOOD["email_4"] + "\n\nSam", "e4 sign-off"),
            ("research_notes", [], "no research notes")]:
            with self.subTest(expect):
                self.assertIn(expect, self.write(**{field: text}))

    def test_uploaded_and_unverified_leads_are_never_exported(self):
        self.write(); self.run_("collect")
        self.assertIn("1 leads ->", self.run_("export", "--icp", ICP))
        sent = next((self.w / "sent/csv").glob("*.csv"))
        self.run_("mark-uploaded", str(sent))
        self.assertIn("nothing to export", self.run_("export", "--icp", ICP))


if __name__ == "__main__":
    unittest.main()
