# TES Automated Certificate Generator

A Python project that reads a CSV registration list, skips blank/incomplete rows,
removes duplicate emails (ignoring case and spaces), generates individual PNG
certificates, and combines them into one PDF.

## Run it

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install dependencies:

   `python -m pip install -r requirements.txt`

4. Edit `registrations.csv` with your real/test participant data. Keep these headers:
   `name,email,year,branch`
5. Edit event details near the top of `generate_certificates.py`.
6. Run:

   `python generate_certificates.py`

## Output

- `output/certificates/` — one PNG per valid participant
- `output/TES_Certificates.pdf` — all certificates in one PDF
- `output/summary.txt` — processing summary

## Before submission

- Use only names/emails you are permitted to process.
- Check spelling and event details.
- Open the PNGs and PDF to inspect layout.
- Test with a long name and duplicate emails.
