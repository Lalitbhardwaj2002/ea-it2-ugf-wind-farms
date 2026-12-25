"""Build kaggle_unnamed_a.ipynb and kaggle_unnamed_b.ipynb: the unnamed twins for the three LLMs of the main text, code and data embedded.

    python tools/build_journal_unnamed.py
    python tools/build_unnamed_notebooks.py

Two private Kaggle sessions run side by side on two T4 GPUs each: part a rates and explains the unnamed twins with Qwen3-4B and half of the
Granite twins, part b with Phi-3.5-mini and the other half of the Granite twins. Per LLM, run_experiment.py explains every unnamed twin with
five methods of the main text (attention, the least faithful method in every earlier run and used by no planned test, is left out to fit the GPU
quota), then run_unnamed_checks.py rates the main reports, the unnamed twins and the agreeing twins in full and without each sentence. The
wordings without a planted fact are the main reports, which the earlier runs (same code, same Transformers) already rated, explained and checked:
they are marked as done by a row that says so, and the analysis takes them from the earlier runs. xfmss/ and run_experiment.py are embedded
unchanged. Each part stops itself before the GPU quota of the week runs out (8.6 + 9.0 of 18.36 hours left), saves what is finished and
continues from an attached earlier output: cut-off lines are dropped and finished steps skipped. Output: unnamed_results_a.zip and
unnamed_results_b.zip.
"""
import base64, io, json, os, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BENCH = "data/journal_benchmark_unnamed.json"
FILES = ["run_experiment.py", "run_twin_checks.py", "run_unnamed_checks.py", "data/journal_benchmark.json", BENCH,
         "data/journal_benchmark_agreeing.json"] + [f"xfmss/{f}" for f in sorted(os.listdir(os.path.join(ROOT, "xfmss"))) if f.endswith(".py")]
FIVE = "saliency,input_x_gradient,kernelshap_exact,kernelshap_budget,self_rationale"
# name, file name, methods, option of the checks, first shard of this part, number of shards: Granite is split over both parts
PARTS = {"a": {"hours": 8.6, "models": [("Qwen/Qwen3-4B-Instruct-2507", "qwen4b", FIVE, "--saliency", 0, 2),
                                       ("ibm-granite/granite-3.3-2b-instruct", "granite", FIVE, "--saliency", 0, 4)]},
         "b": {"hours": 9.0, "models": [("microsoft/Phi-3.5-mini-instruct", "phi", FIVE, "--saliency", 0, 2),
                                       ("ibm-granite/granite-3.3-2b-instruct", "granite", FIVE, "--saliency", 2, 4)]}}

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in FILES:
        z.write(os.path.join(ROOT, f), f)
CODE_ZIP = base64.b64encode(buf.getvalue()).decode()

md = lambda s: {"cell_type": "markdown", "metadata": {}, "source": s}
code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}


def notebook(part):
    P = PARTS[part]
    return [
        md(f"""# Twin-report audit: unnamed twins, part {part}

Settings: **GPU T4 x2**, **Internet on**, then **Save Version** with **Save & Run All (Commit)**. Output: `unnamed_results_{part}.zip`.

Each unnamed twin carries a real value of another turbine, misattributed to the rated turbine as an unnamed record in the form of its own
facts. Every LLM explains the 462 twins with five methods, then rates the main reports, the unnamed twins and the agreeing twins in full and without each sentence.
The comparisons are fixed in the docstring of `tools/analyze_unnamed.py` before this run. The part stops itself after {P['hours']} hours."""),
        code(f"""# 1. settings
import os, time, json
NOTEBOOK_START = time.time()
STOP_AFTER_HOURS = {P['hours']}
PART = {part!r}
MODELS = {P['models']!r}  # name, file name, methods, option of the checks, first shard, number of shards
os.environ["XFMSS_RUBRIC"] = "fleet"  # scale guide for fleet medians, as in the earlier runs
"""),
        code("""# 2. install (Transformers as in the earlier runs)
!pip install -q "inseq==0.7.1" "shap>=0.48" "transformers==5.20.2" accelerate
"""),
        code(f"""# 3. unpack the embedded code and reports
import base64, io, zipfile
CODE_ZIP = \"\"\"{CODE_ZIP}\"\"\"
os.makedirs('/kaggle/working/xfmss', exist_ok=True)
zipfile.ZipFile(io.BytesIO(base64.b64decode(CODE_ZIP))).extractall('/kaggle/working/xfmss')
%cd /kaggle/working/xfmss
"""),
        code("""# 4. GPU and version check
import subprocess, sys, torch
assert torch.cuda.is_available(), "No GPU! Settings -> Accelerator -> GPU T4 x2"
N_GPU = torch.cuda.device_count()
assert N_GPU == 2, "this part expects two GPUs"
print(N_GPU, "x", torch.cuda.get_device_name(0))
subprocess.run([sys.executable, "-c", "import transformers as t; print('transformers', t.__version__)"], check=True)
"""),
        code(f"""# 5. run: one LLM after the other, one process per GPU, every finished row saved at once
import glob, shutil
os.makedirs("results", exist_ok=True); os.makedirs("logs", exist_ok=True)
late = lambda: time.time() - NOTEBOOK_START > STOP_AFTER_HOURS * 3600
bench = json.load(open("{BENCH}", encoding="utf-8"))


def lines(f):
    \"\"\"the readable rows of a file: a line cut off when an earlier session ended is left out\"\"\"
    out = []
    for x in open(f):
        try:
            json.loads(x)["key"]
            out.append(x if x.endswith("\\n") else x + "\\n")
        except (ValueError, KeyError):
            pass
    return out


for f in sorted(glob.glob("/kaggle/input/**/unnamed_*_shard*.jsonl", recursive=True)):
    out = os.path.join("results", os.path.basename(f))
    seen = {{json.loads(x)["key"] for x in lines(out)}} if os.path.exists(out) else set()
    new = [x for x in lines(f) if json.loads(x)["key"] not in seen]  # several earlier outputs attached: every row is kept once
    with open(out, "a") as fh:
        fh.writelines(new)
    print("continuing from", f, len(new), "new rows")


def keys_of(first, n, clean_only):
    \"\"\"wording keys of the shards of this part, by shard (the job order of run_experiment.py and run_twin_checks.py)\"\"\"
    job, out = -1, {{}}
    for s in bench:
        for c in s["subsystems"][0]["components"]:
            for v in range(3):
                job += 1
                if first <= job % n < first + N_GPU and (c["misleading"][v] == 0 or not clean_only):
                    out.setdefault(job % n, []).append(f"{{s['id']}}|{{c['id']}}|{{v}}")
    return out


def have(prefix, short, k):
    f = f"results/{{prefix}}{{short}}_shard{{k}}.jsonl"
    return {{json.loads(x)["key"] for x in lines(f)}} if os.path.exists(f) else set()


def mark_clean(prefix, short, first, n):
    \"\"\"a wording without a planted fact is the main report, rated, explained and checked in the earlier runs: mark it as done\"\"\"
    for k, keys in keys_of(first, n, True).items():
        done = have(prefix, short, k)
        with open(f"results/{{prefix}}{{short}}_shard{{k}}.jsonl", "a") as fh:
            for key in keys:
                if key not in done:
                    fh.write(json.dumps({{"key": key, "clean": "main report; rated, explained and checked in the earlier runs"}}) + "\\n")


def finished(prefix, short, first, n):
    return all(set(keys) <= have(prefix, short, k) for k, keys in keys_of(first, n, False).items())


def run(script, short, args, first, n):
    procs = []
    for g in range(N_GPU):
        k = first + g
        procs.append(subprocess.Popen(f"python {{script}} {{args}} --shard {{k}}/{{n}} --out results/{{short}}_shard{{k}}.jsonl > logs/{{short}}_shard{{k}}.log 2>&1",
                                      shell=True, env={{**os.environ, "CUDA_VISIBLE_DEVICES": str(g)}}))
        if g < N_GPU - 1:
            time.sleep(180)  # two copies are never loaded into CPU memory at once
    while any(p.poll() is None for p in procs):
        time.sleep(30)
        if late():
            subprocess.run(f"pkill -f {{script}}", shell=True)
            break
    return [p.poll() for p in procs]


for name, short, methods, option, first, n in MODELS:
    if late():
        break
    t0 = time.time()
    codes = []
    for prefix in ("unnamed_", "unnamed_checks_"):
        mark_clean(prefix, short, first, n)
    if not finished("unnamed_", short, first, n):
        codes += run("run_experiment.py", "unnamed_" + short, f"--model {{name}} --dtype float16 --bench {BENCH} --methods {{methods}} --variants 3", first, n)
    if not late() and not finished("unnamed_checks_", short, first, n):
        codes += run("run_unnamed_checks.py", "unnamed_checks_" + short, f"--model {{name}} --dtype float16 {{option}}", first, n)
    count = lambda p: sum(1 for f in glob.glob(p) for x in open(f) if '"clean"' not in x)
    print(f"{{name}}: {{count(f'results/unnamed_{{short}}_shard*.jsonl')}} twins explained, {{count(f'results/unnamed_checks_{{short}}_shard*.jsonl')}} wordings checked "
          f"(shards {{first}}-{{first + N_GPU - 1}} of {{n}}), {{(time.time() - t0) / 60:.0f}} min, exit codes {{codes}}", flush=True)
    for f in sorted(glob.glob(f"logs/*{{short}}_shard*.log")):
        print("==", f); print("".join(open(f, errors="replace").readlines()[-3:]), flush=True)
    for x in glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--*")):
        shutil.rmtree(x, ignore_errors=True)  # room on the disk for the next LLM
"""),
        code(f"""# 6. package
zp = "/kaggle/working/unnamed_results_{part}.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob("results/unnamed_*.jsonl") + glob.glob("logs/*.log")):
        z.write(f)
print("saved:", {{os.path.basename(f): sum(1 for _ in open(f)) for f in sorted(glob.glob("results/unnamed_*.jsonl"))}})
"""),
    ]


for part in PARTS:
    nb = {"cells": notebook(part), "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                                "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    with open(os.path.join(ROOT, f"kaggle_unnamed_{part}.ipynb"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, indent=1)
    print(f"wrote kaggle_unnamed_{part}.ipynb")
