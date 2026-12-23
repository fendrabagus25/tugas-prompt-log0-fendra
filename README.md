# Iterasi Prompt: Log Server ke JSON (Kasus A)

## Cara menjalankan
1. Pasang Python 3.9+ dan Ollama (https://ollama.com).
2. `ollama pull qwen3.5:9b`
3. `python run.py --model qwen3.5:9b`  (tangkap layar terminalnya)
4. `python evaluate.py`  (menghasilkan LAPORAN.md)

## Tanpa Ollama (web chat)
Tempel tiap prompt (ganti `{LOG}` dengan isi log) ke chat BARU, lalu simpan jawaban apa adanya
ke `outputs/v1/S1.txt` dan seterusnya (20 file). Jalankan `python evaluate.py`, lalu isi nama model di laporan.
Temperature tidak bisa diatur di web chat, jadi tulis hal itu di laporan.

## Isi
- `data/samples.json`: 5 baris asli dari Zookeeper_2k.log, LogHub (3 normal, 2 edge case) dan jawaban acuan
- `prompts/`: V1-V4
- `outputs/`: output mentah
