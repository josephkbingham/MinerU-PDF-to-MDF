# MinerU PDF to Markdown

Small Python scaffold for converting PDFs to Markdown with MinerU. It defaults to the PDF already present in this workspace:

```bash
pdf-to-md "Magnetics Design Handbook - Lloyd H Dixon Jr.pdf" -o outputs
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -r requirements-gpu-cu126.txt
```

This project pins PyTorch to CUDA 12.6 because this container reports an NVIDIA
565 driver with CUDA 12.7 support. Installing MinerU without the requirements
file may pull a newer CUDA 13 PyTorch wheel that cannot use this driver.

Confirm GPU access with:

```bash
python - <<'PY'
import torch
print(torch.__version__)
print(torch.version.cuda)
print(torch.cuda.is_available())
print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else "no cuda")
PY
```

If this is the first MinerU install on the machine, download the MinerU models expected by your installed version. Recent MinerU releases provide:

```bash
mineru-models-download -s modelscope -m pipeline
```

## Convert a PDF

```bash
pdf-to-md "Magnetics Design Handbook - Lloyd H Dixon Jr.pdf" -o outputs
```

For multiple books, write each conversion to a separate output root:

```bash
pdf-to-md "book-one.pdf" -o outputs/book-one -m txt -- -b pipeline -l en
pdf-to-md "book-two.pdf" -o outputs/book-two -m txt -- -b pipeline -l en
```

Generated PDFs, Markdown, JSON, and image assets are local artifacts and are not
tracked by git. Keep only content you have rights to redistribute in public
repositories.

You can pass a different input PDF:

```bash
pdf-to-md inputs/example.pdf -o outputs
```

Pass extra MinerU CLI flags after `--`:

```bash
pdf-to-md inputs/example.pdf -o outputs -- --lang en
```

The wrapper auto-detects either the modern `mineru` CLI or the older `magic-pdf` CLI.

## Direct Development Run

Before installing the package, run the CLI from source with:

```bash
PYTHONPATH=src python -m pdf_to_md_mineru --help
```
