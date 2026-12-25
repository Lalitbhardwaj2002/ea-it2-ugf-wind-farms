"""Build the Kaggle notebooks of the positive control, the larger LLM and the other model families (journal study), code and data embedded.

    python tools/build_journal_misleading.py
    python tools/build_control_notebooks.py

kaggle_misleading.ipynb  Qwen3-4B-Instruct-2507 (16-bit, as in the main run) rates the reports of data/journal_benchmark_misleading.json,
                         whose irrelevant sentences can mislead (0, 1 or 2 per wording), and every explainer that passes the pre-flight
                         explains every rating. Gives misleading_results.zip.
kaggle_larger.ipynb      Qwen3-8B (4-bit NF4, thinking off) rates the original reports and then the misleading reports, explained by
                         KernelSHAP with 32 subsets and the self-rationale (exact Shapley values would take about 2 min per rating in
                         4-bit and the gradient methods are out of reach). Gives larger_results.zip.
The model code (xfmss/, run_experiment.py, check_methods.py) is embedded unchanged. The 4-bit loading is added from outside: a small
hook module and a .pth file in site-packages patch transformers' AutoModelForCausalLM and AutoTokenizer in every Python process
started with XFMSS_QUANT=nf4, so the pre-flight's child processes load the model the same way.
Both notebooks stop at 11.5 hours, save what is finished and continue from an attached earlier output.
"""
import base64, io, json, os, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FILES = ["run_experiment.py", "check_methods.py", "requirements.txt", "data/journal_benchmark.json",
         "data/journal_benchmark_misleading.json"] + [f"xfmss/{f}" for f in sorted(os.listdir(os.path.join(ROOT, "xfmss"))) if f.endswith(".py")]
METHODS_4B = "saliency,input_x_gradient,integrated_gradients,deeplift,attention,lime,kernelshap_exact,kernelshap_budget,self_rationale"
METHODS_8B = "kernelshap_budget,self_rationale"  # exact Shapley would take about 2 min per rating in 4-bit: out of reach

HOOK = '''"""4-bit NF4 loading and Qwen3 thinking off, for every Python process started with XFMSS_QUANT=nf4 (xfmss/ stays unchanged)."""
import os
if os.environ.get("XFMSS_QUANT") == "nf4":
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        _load = AutoModelForCausalLM.from_pretrained.__func__

        def _quant(cls, name, *a, **kw):
            kw.pop("dtype", None); kw.pop("torch_dtype", None)
            q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
            m = _load(cls, name, *a, quantization_config=q, device_map={"": 0}, dtype=torch.float16, **kw)
            m.to = lambda *x, **y: m  # a 4-bit model is placed on the GPU when loaded and cannot be moved
            return m
        AutoModelForCausalLM.from_pretrained = classmethod(_quant)
        _tok = AutoTokenizer.from_pretrained.__func__

        def _nothink(cls, name, *a, **kw):
            t = _tok(cls, name, *a, **kw)
            f = t.apply_chat_template
            t.apply_chat_template = lambda *x, **y: f(*x, **{"enable_thinking": False, **y})
            return t
        AutoTokenizer.from_pretrained = classmethod(_nothink)
    except Exception as e:
        print("xfmss quant hook failed:", type(e).__name__, e)
'''

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in FILES:
        z.write(os.path.join(ROOT, f), f)
CODE_ZIP = base64.b64encode(buf.getvalue()).decode()
N = 3 * sum(len(p["subsystems"][0]["components"]) for p in json.load(open(os.path.join(ROOT, "data", "journal_benchmark.json"), encoding="utf-8")))

md = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s}
code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}


def notebook(title, intro, candidates, methods, max_seconds, runs, zipname, quant):
    """runs: list of (benchmark path, output prefix) done in order by each GPU process"""
    ratings = N * len(runs)
    cells = [
        md(f"""# {title}

1. In the right panel, open **Settings** and set **Accelerator = GPU T4 x2** and **Internet = On**.
2. Click **Save Version**, choose **Save & Run All (Commit)**, then click Save. You can close the browser.
3. When it finishes, open the version, go to the **Output** tab and download `{zipname}`.

{intro} Kaggle ends every session at 12 hours and then keeps no output, so the run stops itself at 11.5 hours (counted from the
start) and saves everything finished. If it did not finish, add its `{zipname}` as an input (**Add Input**) and run again: finished
ratings are kept and reused.
"""),
        code(f"""# 1. SETTINGS
CANDIDATES = {candidates!r}  # first that works is used
METHODS = "{methods}"
RUNS = {runs!r}   # (benchmark, output prefix), in this order on every GPU
BENCH0 = RUNS[0][0]
RATINGS = {ratings}
STOP_AFTER_HOURS = 11.5
import os, time
NOTEBOOK_START = time.time()
os.environ["XFMSS_RUBRIC"] = "fleet"   # scale guide written for fleet medians, as in the main run
"""),
        code("""# 2. install
!pip install -q "inseq==0.7.1" "shap>=0.48" "transformers>=4.56" accelerate""" + (" bitsandbytes" if quant else "") + "\n"),
        code(f"""# 3. unpack the embedded code and benchmarks
import base64, io, zipfile, os
CODE_ZIP = \"\"\"{CODE_ZIP}\"\"\"
os.makedirs('/kaggle/working/xfmss', exist_ok=True)
zipfile.ZipFile(io.BytesIO(base64.b64decode(CODE_ZIP))).extractall('/kaggle/working/xfmss')
%cd /kaggle/working/xfmss
"""),
    ]
    if quant:
        cells.append(code(f"""# 3b. 4-bit loading for this and every child process (xfmss/ is not changed)
import site, sys, importlib
HOOK = {HOOK!r}
sp = site.getsitepackages()[0]
open(os.path.join(sp, "xfmss_quant_hook.py"), "w").write(HOOK)
open(os.path.join(sp, "xfmss_quant_hook.pth"), "w").write("import xfmss_quant_hook\\n")
os.environ["XFMSS_QUANT"] = "nf4"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
importlib.invalidate_caches()
import xfmss_quant_hook  # patches this kernel as well
print("4-bit hook installed in", sp)
import subprocess
subprocess.run([sys.executable, "-c", "import transformers as t; assert t.AutoModelForCausalLM.from_pretrained.__func__.__name__ == '_quant', "
                "'hook inactive'; print('hook active in child processes')"], check=True)  # stops the notebook if the hook is not active
"""))
    cells += [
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
bench = bm.load(BENCH0)
dev = [p for p in bench if p["split"] == "development"][0]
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
        print(f"{name} ({dtype}) failed: {type(e).__name__}: {str(e)[:300]}")
        gc.collect(); torch.cuda.empty_cache()
assert MODEL, "No candidate model gave finite probabilities: stop here and report this output."
os.makedirs("data", exist_ok=True)
open("data/model_choice.txt", "w").write(f"{MODEL}:{DTYPE}" + (":nf4" if os.environ.get("XFMSS_QUANT") == "nf4" else ""))
print("MODEL USED:", MODEL, DTYPE)
"""),
        code(f"""# 6. pre-flight: each explainer is tested once in its own process; broken or slow ones are left out
# (on a resumed run the earlier pre-flight is reused, so that the explainers stay the same)
import glob, shutil
_ok = glob.glob("/kaggle/input/**/methods_ok_*.json", recursive=True)
if _ok:
    os.makedirs("data", exist_ok=True)
    for f in _ok:
        shutil.copy(f, "data/"); print("pre-flight reused from", f)
else:
    get_ipython().system(f"python check_methods.py --model {{MODEL}} --dtype {{DTYPE}} --bench {{BENCH0}} --methods {{METHODS}} --max_seconds {max_seconds} --timeout 900")
"""),
        code("""# 7. run (one process per GPU; each takes every 2nd rating of every benchmark, in order; every rating is saved at once)
import subprocess, time, glob, shutil
os.makedirs("results", exist_ok=True); os.makedirs("logs", exist_ok=True)
for prefix in {pre for _, pre in RUNS}:
    for f in glob.glob(f"/kaggle/input/**/{prefix}_shard*.jsonl", recursive=True):
        shutil.copy(f, "results/"); print("continuing from", f)
n = max(1, N_GPU)
procs = []
for g in range(n):
    steps = [f"python run_experiment.py --model {MODEL} --dtype {DTYPE} --bench {b} --methods auto --variants 3 --shard {g}/{n} "
             f"--out results/{pre}_shard{g}.jsonl" for b, pre in RUNS]
    procs.append(subprocess.Popen(f"CUDA_VISIBLE_DEVICES={g} sh -c '{'; '.join(steps)}' > logs/gpu{g}.log 2>&1", shell=True))
    if g < n - 1:
        time.sleep(180)  # stagger model loading so two copies are never in CPU memory at once
t0 = time.time()
while any(p.poll() is None for p in procs):
    time.sleep(60)
    if time.time() - NOTEBOOK_START > STOP_AFTER_HOURS * 3600:
        print("Close to Kaggle's 12-hour limit: stopping so that everything finished is saved.")
        for p in procs:
            p.terminate()
        subprocess.run("pkill -f run_experiment.py", shell=True)
        break
    if int(time.time() - t0) % 900 < 60:
        print(f"{(time.time() - t0) / 60:.0f} min: {sum(sum(1 for _ in open(f)) for f in glob.glob('results/*.jsonl'))} of {RATINGS} ratings done", flush=True)
for f in sorted(glob.glob("logs/*.log")):
    print("==", f); print("".join(open(f).readlines()[-4:]))
"""),
        code(f"""# 8. package (download from the Output tab, or the link below)
import base64, zipfile
from IPython.display import HTML, display
zp = "/kaggle/working/{zipname}"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for pat in ["results/*.jsonl", "logs/*.log", "data/methods_ok_*.json", "data/model_choice.txt"]:
        for f in glob.glob(pat):
            z.write(f)
rows = sum(sum(1 for _ in open(f)) for f in glob.glob("results/*.jsonl"))
print("ratings saved:", rows, "of", RATINGS)
b64 = base64.b64encode(open(zp, "rb").read()).decode()
display(HTML(f'<a download="{zipname}" href="data:application/zip;base64,{{b64}}" style="font-size:16px;font-weight:bold">Download {zipname}</a>'))
"""),
    ]
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                         "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


def write(name, nb):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, indent=1)
    print("wrote", name)


write("kaggle_misleading.ipynb", notebook(
    "Journal study, positive control: misleading irrelevant sentences (Qwen3-4B)",
    f"It rates the {N // 3} turbine-years of the main run in 3 wordings each ({N} ratings) from reports whose two irrelevant sentences "
    "are, in 0, 1 or 2 of the wordings, true facts about another turbine of the same farm that point the wrong way. Same model, prompt "
    "and explainers as the main run. Expected time: about 9 hours on two T4 GPUs.",
    [("Qwen/Qwen3-4B-Instruct-2507", "float16")], METHODS_4B, 150,
    [("data/journal_benchmark_misleading.json", "misleading")], "misleading_results.zip", quant=False))
write("kaggle_larger.ipynb", notebook(
    "Journal study, larger LLM: Qwen3-8B in 4-bit on the original and the misleading reports",
    f"It rates the {N // 3} turbine-years in 3 wordings each, first from the original reports and then from the misleading ones "
    f"({2 * N} ratings), with Qwen3-8B (4-bit NF4, thinking off), explained by KernelSHAP with 32 subsets and the self-rationale. "
    "Expected time: about 8.5-10 hours on two T4 GPUs; if it stops at 11.5 hours, the rest of the misleading reports needs one more "
    "session.",
    [("Qwen/Qwen3-8B", "float16"), ("Qwen/Qwen2.5-7B-Instruct", "float16")], METHODS_8B, 60,
    [("data/journal_benchmark.json", "larger_original"), ("data/journal_benchmark_misleading.json", "larger_misleading")],
    "larger_results.zip", quant=True))
# a second model family (Microsoft) for the comparison of the explainers: Phi-3.5-mini-instruct. Its
# 32k-token vocabulary may let integrated gradients and DeepLIFT fit on a T4 (they ran out of memory with Qwen's 152k). One session per
# benchmark, because all nine explainers on 1,386 ratings would not fit in one 12-hour session.
for bench, pre, what in [("data/journal_benchmark.json", "phi_original", "original"), ("data/journal_benchmark_misleading.json", "phi_misleading", "misleading")]:
    write(f"kaggle_{pre}.ipynb", notebook(
        f"Journal study, second model family: Phi-3.5-mini on the {what} reports",
        f"It rates the {N // 3} turbine-years in 3 wordings each ({N} ratings) from the {what} reports with Phi-3.5-mini-instruct "
        "(16-bit) and tries all nine explainers in the pre-flight. Expected time: 9-13 hours on two T4 GPUs, depending on which "
        "explainers pass; if it stops at 11.5 hours, attach its output and run again to finish.",
        [("microsoft/Phi-3.5-mini-instruct", "float16")], METHODS_4B, 150, [(bench, pre)], f"{pre}_results.zip", quant=False))
# a third model family (IBM) for the comparison of the explainers: Granite-3.3-2B-Instruct (2.5 B parameters, 49k-token vocabulary, Apache
# 2.0, not gated). Trained in bfloat16, which a T4 cannot run natively: float16 first, float32 if float16 gives non-finite letter
# probabilities on the model check (both notebooks try the same list in the same order, so they choose the same).
for bench, pre, what in [("data/journal_benchmark.json", "granite_original", "original"), ("data/journal_benchmark_misleading.json", "granite_misleading", "misleading")]:
    write(f"kaggle_{pre}.ipynb", notebook(
        f"Journal study, third model family: Granite-3.3-2B on the {what} reports",
        f"It rates the {N // 3} turbine-years in 3 wordings each ({N} ratings) from the {what} reports with IBM Granite-3.3-2B-Instruct "
        "(16-bit, 32-bit if 16-bit fails) and tries all nine explainers in the pre-flight. Expected time: 7-12 hours on two T4 GPUs, "
        "depending on which explainers pass; if it stops at 11.5 hours, attach its output and run again to finish.",
        [("ibm-granite/granite-3.3-2b-instruct", "float16"), ("ibm-granite/granite-3.3-2b-instruct", "float32")], METHODS_4B, 150,
        [(bench, pre)], f"{pre}_results.zip", quant=False))
