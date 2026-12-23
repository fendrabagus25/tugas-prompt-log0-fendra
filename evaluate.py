"""Nilai output mentah di outputs/ lalu susun LAPORAN.md."""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).parent
KEYS = ["timestamp", "level", "service", "error_code", "retryable"]
LEVELS = {"DEBUG", "INFO", "WARN", "ERROR", "FATAL"}
NAMES = {"v1": "V1 Zero-shot", "v2": "V2 +Struktur & skema", "v3": "V3 +Role & few-shot", "v4": "V4 +Verifikasi & temp 0.0"}

def score(raw, expected):
    """Kembalikan (lolos_json, sesuai_skema, jumlah_field_benar). Output tidak dibersihkan."""
    try:
        obj = json.loads(raw)
    except ValueError:
        return False, False, 0
    if not isinstance(obj, dict):
        return True, False, 0
    schema = (set(obj) == set(KEYS)
              and all(obj[k] is None or isinstance(obj[k], str) for k in ("timestamp", "service", "error_code"))
              and isinstance(obj["level"], str) and obj["level"] in LEVELS
              and isinstance(obj["retryable"], bool))
    correct = sum(k in obj and type(obj[k]) is type(expected[k]) and obj[k] == expected[k] for k in KEYS)
    return True, schema, correct

def main():
    samples = json.loads((ROOT / "data/samples.json").read_text(encoding="utf-8"))
    missing = [f"outputs/{v}/{s['id']}.txt" for v in NAMES for s in samples
               if not (ROOT / "outputs" / v / f"{s['id']}.txt").exists()]
    if missing:
        sys.exit("Output belum lengkap, jalankan run.py dulu. Belum ada:\n" + "\n".join(missing))
    info_file = ROOT / "outputs/info.json"
    info = json.loads(info_file.read_text()) if info_file.exists() else {"model": "(isi manual)", "waktu": "(isi manual)"}

    n, total = len(samples), len(samples) * len(KEYS)
    results, detail = {}, []
    for v in NAMES:
        rows = []
        for s in samples:
            raw = (ROOT / "outputs" / v / f"{s['id']}.txt").read_text(encoding="utf-8").strip()
            r = score(raw, s["expected"])
            rows.append(r)
            detail.append(f"### {v.upper()} - {s['id']}\n\nlolos json.loads: {'ya' if r[0] else 'tidak'}; "
                          f"skema: {'ya' if r[1] else 'tidak'}; field benar: {r[2]}/5\n\n~~~~text\n{raw}\n~~~~\n")
        results[v] = (sum(r[0] for r in rows), sum(r[1] for r in rows),
                      sum(r[2] == 5 and r[1] for r in rows), sum(r[2] for r in rows))

    table = ["| Versi | Lolos json.loads | Sesuai skema | Benar penuh | Akurasi field |", "|---|---|---|---|---|"]
    for v, (p, sc, full, f) in results.items():
        table.append(f"| {NAMES[v]} | {p}/{n} | {sc}/{n} | {full}/{n} | {f}/{total} ({f / total:.0%}) |")

    vs = list(NAMES)
    gains = {f"{a.upper()} ke {b.upper()}": results[b][3] - results[a][3] for a, b in zip(vs, vs[1:])}
    best = max(gains.values())
    if best > 0:
        winners = " dan ".join(k for k, g in gains.items() if g == best)
        main_point = f"Peningkatan akurasi field terbesar terjadi pada {winners} (+{best} dari {total} field)."
    else:
        main_point = "Tidak ada tahap yang menaikkan akurasi field pada pengujian ini."
    steps = ", ".join(f"{v.upper()} {results[v][3] / total:.0%}" for v in vs)
    conclusion = (f"Pengujian memakai model {info['model']} pada {n} sampel log. Akurasi field tiap versi: {steps}. "
                  f"{main_point} Jumlah output lolos json.loads berubah dari {results['v1'][0]}/{n} pada V1 menjadi "
                  f"{results['v4'][0]}/{n} pada V4. Karena sampel hanya {n} dan V1-V3 memakai temperature default, "
                  "selisih kecil dapat berubah pada pengujian ulang. V4 mengubah aturan dan temperature sekaligus, "
                  "sehingga pengaruh keduanya tidak dapat dipisahkan.")

    parts = ["# Laporan Praktikum Kecerdasan Buatan: Iterasi Prompt (Kasus A)",
             "Nama: Fendra Bagus Setiawan  \nNIM: 312310678  \nTeknik Informatika, Universitas Pelita Bangsa",
             f"Model: {info['model']}  \nWaktu pengujian: {info['waktu']}",
             "## 1. Sampel input uji",
             "Sumber: log ZooKeeper dari LogHub (https://github.com/logpai/loghub). Jawaban acuan disusun manual."]
    for s in samples:
        parts.append(f"**{s['id']} ({s['jenis']}, {s['sumber']})**\n\n~~~~text\n{s['log']}\n~~~~\n\nJawaban acuan: `{json.dumps(s['expected'])}`")
    parts.append("## 2. Teks prompt")
    for v in vs:
        parts.append(f"### {NAMES[v]}\n\n~~~~text\n{(ROOT / f'prompts/{v}.txt').read_text(encoding='utf-8').strip()}\n~~~~")
    parts += ["## 3. Output mentah LLM", *detail,
              "## 4. Tabel perbandingan", "\n".join(table),
              "Benar penuh = sesuai skema dan kelima nilai sama dengan acuan.",
              "## 5. Kesimpulan", conclusion]
    (ROOT / "LAPORAN.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print("\n".join(table), "\n\n" + conclusion, "\n\nTersimpan: LAPORAN.md")

if __name__ == "__main__":
    main()
