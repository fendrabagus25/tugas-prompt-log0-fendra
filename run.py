"""Jalankan V1-V4 pada model Ollama yang sama. Pakai: python run.py --model qwen3.5:9b"""
import argparse, json, pathlib, urllib.request, datetime

ROOT = pathlib.Path(__file__).parent
URL = "http://localhost:11434/api/chat"

def ask(model, prompt, options):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False, "think": False}
    if options:
        body["options"] = options
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["message"]["content"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3.5:9b")
    model = ap.parse_args().model
    samples = json.loads((ROOT / "data/samples.json").read_text(encoding="utf-8"))
    for v in ("v1", "v2", "v3", "v4"):
        template = (ROOT / f"prompts/{v}.txt").read_text(encoding="utf-8")
        options = {"temperature": 0.0} if v == "v4" else None  # V1-V3: parameter default
        out = ROOT / "outputs" / v
        out.mkdir(parents=True, exist_ok=True)
        for s in samples:
            text = ask(model, template.replace("{LOG}", s["log"]), options)
            (out / f"{s['id']}.txt").write_text(text, encoding="utf-8")
            print(f"\n=== {v.upper()} {s['id']} ===\n{text}")
    info = {"model": model, "waktu": datetime.datetime.now().isoformat(timespec="seconds")}
    (ROOT / "outputs/info.json").write_text(json.dumps(info), encoding="utf-8")
    print("\nSelesai. Lanjutkan: python evaluate.py")

if __name__ == "__main__":
    main()
