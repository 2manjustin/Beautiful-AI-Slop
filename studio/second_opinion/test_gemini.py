"""Tests with a stand-in for Google. No network. Run: python3 studio/second_opinion/test_gemini.py"""
import contextlib, io, json, os, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini

SEEN, ANSWERS = [], []


class Google(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        SEEN.append((self.path, self.headers["x-goog-api-key"], json.loads(self.rfile.read(n)) if n else None))
        code, body = ANSWERS.pop(0)
        self.send_response(code); self.end_headers(); self.wfile.write(json.dumps(body).encode())
    do_GET = do_POST
    log_message = lambda *a: None


def good(text, why="STOP"):
    return 200, {"candidates": [{"finishReason": why, "content": {"role": "model", "parts": [{"text": "hidden", "thought": True}, {"text": text, "thoughtSignature": "sig"}]}}]}


class T(unittest.TestCase):
    def setUp(self):
        SEEN.clear(); ANSWERS.clear()
        self.srv = HTTPServer(("127.0.0.1", 0), Google); threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.dir = tempfile.TemporaryDirectory()
        os.environ.update(GEMINI_TALKS=self.dir.name, GEMINI_API_KEY="k-test", no_proxy="127.0.0.1")
        gemini.API = f"http://127.0.0.1:{self.srv.server_port}/"
        gemini.time.sleep = lambda s: None
        self.s = {**gemini.settings(), "scripts_may_be_sent": True, "paid_ok": False, "model": "gemini-3.8-flash"}
        gemini.settings = lambda: self.s
        self.script = os.path.join(self.dir.name, "s.md")
        with open(self.script, "w") as f: f.write("MOM: Dishes.")

    def tearDown(self):
        self.srv.shutdown(); self.srv.server_close(); self.dir.cleanup()

    def run_it(self, *a):
        o, e = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e): code = gemini.main(list(a))
        return code, o.getvalue() + e.getvalue()

    def test_talk(self):
        ANSWERS.extend([good("Weak hook."), good("Fair point.")])
        code, out = self.run_it("review", self.script, "--name", "ep1"); self.assertEqual(code, 0, out)
        self.assertIn("Weak hook.", out); self.assertNotIn("hidden", out)
        self.assertEqual(self.run_it("reply", "ep1", "I disagree")[0], 0)
        turns = SEEN[1][2]["contents"]
        self.assertEqual([t["role"] for t in turns], ["user", "model", "user"])
        self.assertEqual(turns[1]["parts"][1]["thoughtSignature"], "sig")
        self.assertIn("ten gates", SEEN[1][2]["systemInstruction"]["parts"][0]["text"])
        self.assertEqual(self.run_it("review", self.script, "--name", "ep1")[0], 1)     # never overwrites a talk

    def test_locks(self):
        self.s["scripts_may_be_sent"] = False
        for a in (("review", self.script, "--name", "x"), ("ask", "x", "hi"), ("reply", "x", "hi")): self.assertEqual(self.run_it(*a)[0], 1)
        self.s.update(scripts_may_be_sent=True, model="gemini-3.1-pro-preview")
        self.assertEqual(self.run_it("ask", "x", "hi")[0], 1)
        self.assertEqual(SEEN, [])

    def test_cut_off_answer_is_not_saved(self):
        ANSWERS.append(good("half", "MAX_TOKENS"))
        self.assertEqual(self.run_it("ask", "x", "hi")[0], 1)
        self.assertFalse(os.path.exists(gemini.talk_path("x")))

    def test_busy_then_good_and_key_hidden(self):
        ANSWERS.extend([(503, {}), good("ok")]); self.assertEqual(self.run_it("ask", "x", "hi")[0], 0)
        ANSWERS.append((400, {"error": {"message": "bad key k-test"}}))
        code, out = self.run_it("ask", "y", "hi"); self.assertEqual(code, 1); self.assertNotIn("k-test", out)

    def test_check(self):
        ANSWERS.append((200, {"models": [{"name": "models/gemini-3.8-flash", "supportedGenerationMethods": ["generateContent"]}]}))
        code, out = self.run_it("check"); self.assertEqual(code, 0); self.assertIn("available", out)

    def test_names(self):
        self.assertEqual(self.run_it("show", "../x")[0], 1)


if __name__ == "__main__": unittest.main()
