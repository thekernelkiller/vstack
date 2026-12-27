"""Free tests: the prompt check against each failure cause, and a real local edit. python3 -m unittest discover plugins/video/tests"""
import json, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from lint_prompt import lint

GOOD = re.search(r"```text\n(.*?)```", (ROOT / "references/prompting.md").read_text(), re.S)[1]


class PromptCheck(unittest.TestCase):
    """Each case recreates one cause from the rejected takes by changing one thing in the guide's own template."""

    def test_the_guides_template_is_clean(self):
        self.assertEqual(lint(GOOD, images=2), [])

    def test_each_cause_is_named(self):
        for rule, old, new in [
            ("no-duration", "@duration=11\n", ""),
            ("bad-duration", "@duration=11", "@duration=20"),
            ("no-silent-tail", "@duration=11", "@duration=10"),
            ("too-fast", "[5-9s]", "[5-7s]"),
            ("ellipsis", "late again, of", "late again... of"),
            ("spoken-together", "MAYA throws up her hands, loud", "MAYA and ARUN together, loud"),
            ("same-opening", '"They closed', '"The council closed'),
            ("split-sentence", 'asked for."', 'asked"'),
            ("crowded-slot", 'of course."', 'of course." ARUN: "Yes."'),
            ("slot-order", "[4-5s]", "[3-5s]"),
            ("past-the-end", "[9-11s]", "[9-13s]"),
            ("burned-in-text", "No subtitles. No on-screen text.", "")]:
            with self.subTest(rule):
                self.assertIn(old, GOOD)
                self.assertIn(rule, {f["rule"] for f in lint(GOOD.replace(old, new), images=2)})

    def test_unbound_images(self):
        text = "\n".join(l for l in GOOD.split("\n") if "starting frame" not in l)
        self.assertIn("unbound-images", {f["rule"] for f in lint(text, images=2)})

    def test_bad_prompt_is_never_sent(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "s1.txt"); p.write_text(GOOD.replace("@duration=11\n", ""))
            r = subprocess.run([sys.executable, str(ROOT / "scripts/clip.py"), f"{d}/o.mp4", str(p)], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
            self.assertIn("prompt not sent", r.stderr)


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class Edit(unittest.TestCase):
    def build(self, **extra):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup); d = Path(d.name)
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=360x640:d=5:r=24", "-f", "lavfi", "-i", "sine=d=5", "-shortest", str(d / "a.mp4")], check=True)
        (d / "spec.json").write_text(json.dumps({"video": "a.mp4", "out": "out.mp4", "duration": 4, **extra}))
        subprocess.run([sys.executable, str(ROOT / "scripts/assemble.py"), str(d / "spec.json")], check=True)
        info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(d / "out.mp4")]))
        v = next(s for s in info["streams"] if s["codec_type"] == "video")
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        self.assertAlmostEqual(float(info["format"]["duration"]), 4, delta=0.2)

    def test_plain(self):
        self.build()

    @unittest.skipUnless(shutil.which("swiftc"), "captions need macOS")
    def test_captions(self):
        self.build(captions=[{"text": "The bus is late again", "start": 0.5, "end": 3, "y": 1450}])


if __name__ == "__main__":
    unittest.main()
