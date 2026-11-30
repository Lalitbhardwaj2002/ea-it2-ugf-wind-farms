"""Build kaggle_journal.ipynb: the one-click Qwen run of the journal study (Hill of Towie + Kelmarsh), code and data embedded.

    python tools/build_journal_notebook.py

Rebuild after any change to xfmss/, run_experiment.py, check_methods.py or data/journal_benchmark.json.
"""
import base64, io, json, os, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FILES = ["run_experiment.py", "check_methods.py", "requirements.txt", "data/journal_benchmark.json"] + [
    f"xfmss/{f}" for f in sorted(os.listdir(os.path.join(ROOT, "xfmss"))) if f.endswith(".py")]
# explainers of the journal comparison: Inseq gradient and attention methods, LIME, exact and budget KernelSHAP, and the LLM's
# own rationale. Left out: token-level occlusion (one forward pass per token, ~1 min per report; at sentence level it is the
# k = 1 comprehensiveness test), GradientSHAP (fails in float16), ReAGent (>15 min per report), value zeroing (breaks hooks).
METHODS = "saliency,input_x_gradient,integrated_gradients,deeplift,attention,lime,kernelshap_exact,kernelshap_budget,self_rationale"

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in FILES:
        z.write(os.path.join(ROOT, f), f)
code_zip = base64.b64encode(buf.getvalue()).decode()
with open(os.path.join(ROOT, "data", "journal_benchmark.json"), encoding="utf-8") as f:
    n_ratings = 3 * sum(len(p["subsystems"][0]["components"]) for p in json.load(f))

md = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s}
code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}

cells = [
    md(f"""# Journal study: Qwen on Hill of Towie and Kelmarsh

1. In the right panel, open **Settings** and set **Accelerator = GPU T4 x2** and **Internet = On**.
2. Click **Save Version**, choose **Save & Run All (Commit)**, then click Save. You can close the browser.
3. When it finishes, open the version, go to the **Output** tab and download `journal_results.zip`.

It rates {n_ratings // 3} turbine-years (Hill of Towie 2016-2024 and Kelmarsh 2017-2023; the outcome is the next year) in 3 wordings each
({n_ratings} ratings) with Qwen3-4B-Instruct-2507 and explains every rating with nine methods. Expected time: about 10 hours on two T4 GPUs.
Kaggle ends every session at 12 hours and then keeps no output, so the run stops itself at 11.5 hours (counted from the start)
and saves everything finished. If it did not finish, add its `journal_results.zip` as an input (**Add Input**) and run again:
finished ratings are kept and reused.
"""),
    code(f"""# 1. SETTINGS
CANDIDATES = [("Qwen/Qwen3-4B-Instruct-2507", "float16"), ("Qwen/Qwen2.5-3B-Instruct", "float16")]  # first that works is used
METHODS = "{METHODS}"
BENCH = "data/journal_benchmark.json"
RATINGS = {n_ratings}
STOP_AFTER_HOURS = 11.5   # counted from the start of the notebook; Kaggle kills a session at 12 h and then saves nothing
import os, time
NOTEBOOK_START = time.time()
os.environ["XFMSS_RUBRIC"] = "fleet"   # scale guide written for fleet medians, as in the Kelmarsh study
"""),
    code("""# 2. install
!pip install -q "inseq==0.7.1" "shap>=0.48" "transformers>=4.56" accelerate
"""),
    code(f"""# 3. unpack the embedded code and benchmark
import base64, io, zipfile, os
CODE_ZIP = \"\"\"{code_zip}\"\"\"
os.makedirs('/kaggle/working/xfmss', exist_ok=True)
zipfile.ZipFile(io.BytesIO(base64.b64decode(CODE_ZIP))).extractall('/kaggle/working/xfmss')
%cd /kaggle/working/xfmss
"""),
    code("""# 4. GPU check
import torch
assert torch.cuda.is_available(), "No GPU! Settings -> Accelerator -> GPU T4 x2"
N_GPU = torch.cuda.device_count()
print(N_GPU, "x", torch.cuda.get_device_name(0))
"""),
    code("""# 5. model check: the first candidate that gives finite letter probabilities on 24 development reports is used
import gc, json
import numpy as np
from xfmss import benchmark as bm
from xfmss.llm import LLM
bench = bm.load(BENCH)
dev = [p for p in bench if p["split"] == "development"][0]
texts = []
MODEL = DTYPE = None
for name, dtype in CANDIDATES:
    try:
        llm = LLM(name, dtype=getattr(torch, dtype))
        texts = [llm.prompt(c, bm.component_segments(c, v, seed=bm.system_seed(dev["id"])))[0]
                 for c in dev["subsystems"][0]["components"][:8] for v in range(3)]
        p, cov = llm.term_probs(texts)
        ok = bool(np.all(np.isfinite(p)) and np.all(np.isfinite(cov)) and cov.mean() > 0.5)
        print(f"{name} ({dtype}): finite {np.all(np.isfinite(p))}, letter mass {np.nanmean(cov):.3f}, "
              f"answers {''.join('ABCDEFG'[i] for i in np.nanargmax(np.nan_to_num(p), 1))}")
        del llm; gc.collect(); torch.cuda.empty_cache()
        if ok:
            MODEL, DTYPE = name, dtype
            break
    except Exception as e:
        print(f"{name} ({dtype}) failed: {type(e).__name__}: {str(e)[:200]}")
        gc.collect(); torch.cuda.empty_cache()
assert MODEL, "No candidate model gave finite probabilities: stop here and report this output."
TAG = MODEL.split("/")[-1]
os.makedirs("data", exist_ok=True)
open("data/model_choice.txt", "w").write(f"{MODEL}:{DTYPE}")
print("MODEL USED:", MODEL, DTYPE)
"""),
    code("""# 6. pre-flight: each explainer is tested once in its own process; broken ones are left out
!python check_methods.py --model {MODEL} --dtype {DTYPE} --bench {BENCH} --methods {METHODS} --max_seconds 150 --timeout 900
"""),
    code("""# 7. run (one process per GPU; each takes every 2nd rating; every rating is saved as soon as it is done)
import subprocess, time, glob, shutil
os.makedirs("results", exist_ok=True); os.makedirs("logs", exist_ok=True)
for f in glob.glob("/kaggle/input/**/journal_shard*.jsonl", recursive=True):
    shutil.copy(f, "results/"); print("continuing from", f)
n = max(1, N_GPU)
procs = []
for g in range(n):
    cmd = (f"CUDA_VISIBLE_DEVICES={g} python run_experiment.py --model {MODEL} --dtype {DTYPE} --bench {BENCH} "
           f"--methods auto --variants 3 --shard {g}/{n} --out results/journal_shard{g}.jsonl > logs/gpu{g}.log 2>&1")
    procs.append(subprocess.Popen(cmd, shell=True))
    if g < n - 1:
        time.sleep(180)  # stagger model loading so two copies are never in CPU memory at once
t0 = time.time()
while any(p.poll() is None for p in procs):
    time.sleep(60)
    if time.time() - NOTEBOOK_START > STOP_AFTER_HOURS * 3600:
        print("Close to Kaggle's 12-hour limit: stopping so that everything finished is saved.")
        for p in procs:
            p.terminate()
        break
    if int(time.time() - t0) % 900 < 60:
        print(f"{(time.time() - t0) / 60:.0f} min: {sum(sum(1 for _ in open(f)) for f in glob.glob('results/*.jsonl'))} of {RATINGS} ratings done", flush=True)
for f in sorted(glob.glob("logs/*.log")):
    print("==", f); print("".join(open(f).readlines()[-4:]))
"""),
    code("""# 8. package (download from the Output tab, or the link below)
import base64, zipfile
from IPython.display import HTML, display
zp = "/kaggle/working/journal_results.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for pat in ["results/*.jsonl", "logs/*.log", "data/methods_ok_*.json", "data/model_choice.txt"]:
        for f in glob.glob(pat):
            z.write(f)
rows = sum(sum(1 for _ in open(f)) for f in glob.glob("results/*.jsonl"))
print("ratings saved:", rows, "of", RATINGS)
b64 = base64.b64encode(open(zp, "rb").read()).decode()
display(HTML(f'<a download="journal_results.zip" href="data:application/zip;base64,{b64}" style="font-size:16px;font-weight:bold">Download journal_results.zip</a>'))
"""),
]
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
with open(os.path.join(ROOT, "kaggle_journal.ipynb"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(nb, f, indent=1)
print("wrote kaggle_journal.ipynb", f"({len(FILES)} files embedded, {len(code_zip) // 1024} KB, {n_ratings} ratings)")
