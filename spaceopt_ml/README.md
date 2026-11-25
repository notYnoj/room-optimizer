# spaceopt_ml: the heavy ML, outside Isaac Sim

These scripts need PyTorch + your GPU, so they run in a **normal Python environment**,
not inside Isaac Sim. They talk to Isaac Sim only through files in `projects/<name>/`.

(Named `spaceopt_ml`, not `ml`, because this folder is on Isaac Sim's Python path:
a generic name like `ml` could clash with some other package.)

## Setup (once)
```
cd C:\isaacsim\extsUser\ynoj.space_optimizer
python -m venv .venv
.venv\Scripts\activate
pip install -r spaceopt_ml\requirements.txt
```
Install the CUDA build of PyTorch from pytorch.org first if pip picks the CPU one.

## Run (always from the extension folder, so `import spaceopt` works)
```
python -m spaceopt_ml.labeler.cosmos_label --project projects\my_dorm
python -m spaceopt_ml.embed.radio_embed     --project projects\my_dorm
python -m spaceopt_ml.train.train_taste     --project projects\my_dorm
```

## Cosmos Reason 2
- Weights are gated on Hugging Face: accept the license on the model page first.
- vLLM (the easy server) runs on Linux, so on Windows run it inside WSL2:
  `vllm serve nvidia/Cosmos-Reason2-2B` then point `--base-url` at http://localhost:8000/v1
- The 8B is also hosted on build.nvidia.com if your GPU is too small.
