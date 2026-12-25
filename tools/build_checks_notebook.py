"""Build kaggle_twin_checks.ipynb: the deletion test and the neutral twins for the four LLMs of the twin-report audit, code and data embedded.

    python tools/build_journal_neutral.py
    python tools/build_checks_notebook.py

Runs run_twin_checks.py for one LLM after the other, one process per GPU (about 3 to 4 hours on two T4 GPUs), and gives
twin_checks_results.zip. xfmss/ is embedded unchanged and Transformers is pinned to the version of the main runs, so that the full reports
get the same ratings as before. Qwen3-8B is loaded in 4-bit by the hook of build_control_notebooks.py, switched on for its processes only.
"""
import ast, base64, io, json, os, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FILES = ["run_twin_checks.py", "data/journal_benchmark.json", "data/journal_benchmark_misleading.json", "data/journal_benchmark_neutral.json"] + [
    f"xfmss/{f}" for f in sorted(os.listdir(os.path.join(ROOT, "xfmss"))) if f.endswith(".py")]
MODELS = [("Qwen/Qwen3-4B-Instruct-2507", "qwen4b", "--saliency", ""), ("microsoft/Phi-3.5-mini-instruct", "phi", "--saliency", ""),
          ("ibm-granite/granite-3.3-2b-instruct", "granite", "--saliency", ""), ("Qwen/Qwen3-8B", "qwen8b", "", "nf4")]

tree = ast.parse(open(os.path.join(ROOT, "tools", "build_control_notebooks.py"), encoding="utf-8").read())
HOOK = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "HOOK")

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in FILES:
        z.write(os.path.join(ROOT, f), f)
CODE_ZIP = base64.b64encode(buf.getvalue()).decode()

md = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s}
code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}
cells = [
    md("""# Twin-report audit: deletion test and neutral twins (four LLMs)

Settings: **GPU T4 x2**, **Internet on**, then **Save Version** with **Save & Run All (Commit)**. Output: `twin_checks_results.zip`.

For 231 turbine-years in three wordings, each LLM rates the main report, its twin with misleading facts and a neutral twin, each of them in
full and without each single sentence. The comparisons were planned before this run and
revised during it, before any output was downloaded (docstring of `tools/analyze_twin_checks.py`).
Expected time: 3 to 4 hours. The run stops itself after 11 hours, saves everything finished and continues from an attached earlier output."""),
    code(f"""# 1. settings
import os, time
NOTEBOOK_START = time.time()
STOP_AFTER_HOURS = 11
MODELS = {MODELS!r}  # name, file name, option, quantisation
os.environ["XFMSS_RUBRIC"] = "fleet"  # scale guide for fleet medians, as in the main runs
"""),
    code("""# 2. install (Transformers as in the main runs)
!pip install -q "inseq==0.7.1" "shap>=0.48" "transformers==5.20.2" accelerate bitsandbytes
"""),
    code(f"""# 3. unpack the embedded code and reports, install the 4-bit hook (active only where XFMSS_QUANT=nf4 is set)
import base64, io, zipfile, site
CODE_ZIP = \"\"\"{CODE_ZIP}\"\"\"
os.makedirs('/kaggle/working/xfmss', exist_ok=True)
zipfile.ZipFile(io.BytesIO(base64.b64decode(CODE_ZIP))).extractall('/kaggle/working/xfmss')
%cd /kaggle/working/xfmss
HOOK = {HOOK!r}
sp = site.getsitepackages()[0]
open(os.path.join(sp, "xfmss_quant_hook.py"), "w").write(HOOK)
open(os.path.join(sp, "xfmss_quant_hook.pth"), "w").write("import xfmss_quant_hook\\n")
"""),
    code("""# 4. GPU and version check
import subprocess, sys, torch
assert torch.cuda.is_available(), "No GPU! Settings -> Accelerator -> GPU T4 x2"
N_GPU = torch.cuda.device_count()
print(N_GPU, "x", torch.cuda.get_device_name(0))
subprocess.run([sys.executable, "-c", "import transformers as t; print('transformers', t.__version__); "
                "assert t.AutoModelForCausalLM.from_pretrained.__func__.__name__ != '_quant'"], check=True)
subprocess.run([sys.executable, "-c", "import transformers as t; assert t.AutoModelForCausalLM.from_pretrained.__func__.__name__ == '_quant'; "
                "print('4-bit hook active where asked for')"], check=True, env={**os.environ, "XFMSS_QUANT": "nf4"})
"""),
    code("""# 5. run: one LLM after the other, one process per GPU, every finished row saved at once
import glob, shutil
os.makedirs("results", exist_ok=True); os.makedirs("logs", exist_ok=True)
for f in glob.glob("/kaggle/input/**/checks_*_shard*.jsonl", recursive=True):
    shutil.copy(f, "results/"); print("continuing from", f)
late = lambda: time.time() - NOTEBOOK_START > STOP_AFTER_HOURS * 3600
for name, short, option, quant in MODELS:
    if late():
        break
    t0, procs = time.time(), []
    env = {**os.environ, **({"XFMSS_QUANT": quant} if quant else {})}
    for g in range(N_GPU):
        procs.append(subprocess.Popen(f"python run_twin_checks.py --model {name} --dtype float16 {option} --shard {g}/{N_GPU} "
                                      f"--out results/checks_{short}_shard{g}.jsonl > logs/{short}_gpu{g}.log 2>&1",
                                      shell=True, env={**env, "CUDA_VISIBLE_DEVICES": str(g)}))
        if g < N_GPU - 1:
            time.sleep(180)  # two copies are never loaded into CPU memory at once
    while any(p.poll() is None for p in procs):
        time.sleep(30)
        if late():
            subprocess.run("pkill -f run_twin_checks.py", shell=True)
            break
    rows = sum(sum(1 for _ in open(f)) for f in glob.glob(f"results/checks_{short}_shard*.jsonl"))
    print(f"{name}: {rows} of 693 wordings, {(time.time() - t0) / 60:.0f} min, exit codes {[p.poll() for p in procs]}", flush=True)
    for f in sorted(glob.glob(f"logs/{short}_gpu*.log")):
        print("==", f); print("".join(open(f).readlines()[-3:]), flush=True)
    for x in glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--*")):
        shutil.rmtree(x, ignore_errors=True)  # room on the disk for the next LLM
"""),
    code("""# 6. package
zp = "/kaggle/working/twin_checks_results.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob("results/checks_*.jsonl") + glob.glob("logs/*.log")):
        z.write(f)
print("saved:", {os.path.basename(f): sum(1 for _ in open(f)) for f in sorted(glob.glob("results/checks_*.jsonl"))})
"""),
]
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
with open(os.path.join(ROOT, "kaggle_twin_checks.ipynb"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(nb, f, indent=1)
print("wrote kaggle_twin_checks.ipynb")
