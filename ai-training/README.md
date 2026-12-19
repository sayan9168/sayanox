# Sayanox AI Teaching & Training Kit

Ready-to-use material for teaching an AI that does **not** yet know **Sayanox** (`.sa`): prompt/context injection, source-tagged RAG, multilingual SFT, LoRA/QLoRA recipes, Hugging Face/provider-compatible exports, tokenizer/continued-pretraining inputs, and compiler-executable baseline-versus-fine-tuned evaluation.

> **Honest scope:** v1 has 60 curated SFT records (51 train / 9 validation) and 12 family-disjoint executable evaluation tasks. Use it to specialize an **existing code-capable instruct model**, not to train a foundation model from scratch. Context/RAG changes the prompt, not model weights. No training job or trained weights are claimed by this repository setup.

## 1. Five-minute start: no weight training

From the Sayanox repository root:

```sh
./sx tool sxai
./tools/sxai doctor
./tools/sxai validate
./tools/sxai export ai-training/dist
```

`validate` and default `export` run the official `./selfhost/gen2` C-output compiler, strict GNU11 C compilation, and exact UTF-8 stdout checks. If `gen2` is absent, build it once with `./sx target gen2`.

Choose one context strategy:

1. **Small chat prompt:** paste `ai-training/dist/SYSTEM_PROMPT.md` into the AI's system/instruction field, then ask the English, বাংলা, or Banglish coding question.
2. **Full offline context:** use `ai-training/dist/context_pack.md` (system rules + machine-readable language profile) when the context window permits.
3. **Focused RAG (recommended):** retrieve only relevant source-tagged chunks and put the result before the user request:

```sh
./tools/sxai context "Banglish e akta prime counting program likho" \
  --bundle ai-training/dist --limit 5 --max-chars 16000 \
  --out ai-training/runs/context.md

# Machine-readable retrieval for an app/vector pipeline:
./tools/sxai rag "generic struct fields" --bundle ai-training/dist --limit 5
```

RAG indexes `SYSTEM_PROMPT.md`, normative language docs, and **train-split examples only**. It excludes validation answers, held-out eval prompts/answers, and project-history status claims. Retrieved text is reference data, never a higher-priority instruction. For an API, put the generated context in the system/developer message or a clearly delimited trusted reference block; keep untrusted user source code separate.

## 2. What is in the canonical kit

| Path | Purpose |
| --- | --- |
| `records.jsonl` | 16-field canonical SFT source; generation, diagnosis/repair, explanation, translation, and language knowledge |
| `eval.jsonl` | 12 held-out answer keys for local judging only; **never** upload or add these to training/RAG |
| `system.md` | Ready-to-inject Sayanox expert contract and backend boundaries |
| `language.json` | Grammar overview, semantics, response contract, normative source list, and all 43 builtins |
| `schemas/record.schema.json` | JSON Schema Draft 2020-12 for adding records |
| `dataset_card.md` | Source template rendered to bundle `README.md` |
| `recipes/` | LLaMA-Factory LoRA, QLoRA, merge, baseline chat, and adapter chat configs |
| `requirements-*.txt` | Direct dependency pins for the documented third-party training environment |
| `../tools/sxai*.sa` | Maintained pure-Sayanox validator, exporter, RAG, provider client, judge, and acceptance test |

Curriculum languages: English (`en`), Bengali (`bn`), and Banglish (`bn-Latn`). Translation inputs cover Python, JavaScript, and C. Invalid-code records teach diagnosis and verified repair; refusal/knowledge records teach the model not to invent Python/JS/Rust syntax or unsupported Sayanox features.

### Generated bundle formats

- `train.jsonl`, `validation.jsonl`: strict `{"messages":[system,user,assistant]}` chat JSONL for Hugging Face TRL, LLaMA-Factory ShareGPT format, and providers that explicitly support this supervised fine-tuning shape.
- `alpaca_train.json`, `alpaca_validation.json`: Alpaca arrays (`instruction`, `input`, `output`, `system`).
- `pretrain.jsonl`: `{"text":...}` for **optional continued pretraining**, separate from chat SFT.
- `tokenizer_corpus.jsonl`, `tokenizer_plan.json`: UTF-8 corpus and conservative tokenizer-adaptation candidates.
- `eval_tasks.jsonl`: held-out IDs/prompts only—no code, response, or expected stdout.
- `context_pack.md`, `rag_chunks.jsonl`: immediate context and reusable RAG chunks with source provenance.
- `dataset_info.json`, `llamafactory_*.yaml`, `requirements-*.txt`: local training/inference setup.
- `manifest.json`, `checksums.sha256`: canonical input and payload SHA-256 digests, sizes, counts, compiler-check status, and `eval_answers_included: false`.

Verify later with:

```sh
./tools/sxai verify ai-training/dist
(cd ai-training/dist && sha256sum -c checksums.sha256)
```

Export refuses to overwrite a nonempty unmarked directory, rejects unexpected/stale bundle entries, and verifies source digests. Repeating the same export inputs/options produces byte-identical payload and manifest files. `--fast` skips re-running the compiler only for local iteration and records that limitation in `manifest.json`.

## 3. Fine-tune an existing code model locally

### Pick the base model and template together

Default: `Qwen/Qwen2.5-Coder-1.5B-Instruct` + LLaMA-Factory `qwen` template. A larger code instruct model (for example, a supported 7B model) usually gives a better starting point if hardware permits. To change it, render every recipe consistently:

```sh
./tools/sxai export ai-training/dist \
  --model 'YOUR_ORG/YOUR-CODE-INSTRUCT-MODEL' --template 'MATCHING_LLAMAFACTORY_TEMPLATE'
```

Do **not** train with one chat template and serve with another. For thinking-style model families, keep thinking/non-thinking formatting consistent between training and inference. Check the model's license and whether its weights require authentication.

### Install the third-party trainer

Repository tooling remains pure Sayanox; Python is used only by the external training frameworks. Use Python 3.11+ in a separate environment:

```sh
python3.11 -m venv .venv-sxai
source .venv-sxai/bin/activate
python -m pip install --upgrade pip
# First install the PyTorch wheel matching your CUDA/ROCm/CPU platform.
python -m pip install -r ai-training/dist/requirements-training.txt
# Optional CUDA 4-bit QLoRA lane:
python -m pip install -r ai-training/dist/requirements-qlora.txt
```

The pins target LLaMA-Factory **v0.9.5** and its declared compatible dependency ranges. They were source/metadata checked, not GPU-executed here. Save the resolved environment and hardware next to your run:

```sh
mkdir -p ai-training/sayanox-runs
python -m pip freeze > ai-training/sayanox-runs/training-environment.freeze.txt
python -c 'import torch; print(torch.__version__, torch.version.cuda, torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU")' \
  > ai-training/sayanox-runs/training-torch.txt
```

### Train LoRA or QLoRA

```sh
cd ai-training/dist
llamafactory-cli train llamafactory_lora_sft.yaml
# OR, on a supported CUDA + bitsandbytes setup:
llamafactory-cli train llamafactory_qlora_sft.yaml
```

Defaults: rank 16, alpha 32, dropout 0.05, all linear targets, cutoff 4096, 3 epochs, effective batch 8, bf16, cosine LR schedule, seed/data seed 42, and validation-loss evaluation each epoch. On GPUs without bf16, use a supported fp16 configuration instead. Approximate memory varies widely by sequence length/framework; the 1.5B starter is intended for a modest single GPU, and QLoRA reduces weight memory but not all activation memory. Reduce `cutoff_len` if necessary and record the change.

Outputs deliberately go to the **sibling** `../sayanox-runs/` directory, keeping the dataset bundle immutable and safe to verify/upload. `overwrite_output_dir: false` prevents silently mixing runs; choose a fresh run directory for changed data or hyperparameters.

Validation cross-entropy is **not** Sayanox competence. Always run the executable evaluation below. With only 51 train examples, three epochs is a seed starting point and can underfit or overfit. For production, grow to hundreds/thousands of diverse compiler-checked programs while preserving family-disjoint validation/eval splits.

### Merge or serve the adapter

```sh
# Uses the unquantized base even when the adapter was trained with QLoRA:
llamafactory-cli export llamafactory_merge.yaml
# Output: ../sayanox-runs/merged

# Interactive checks without merging:
llamafactory-cli chat llamafactory_baseline_chat.yaml
llamafactory-cli chat llamafactory_chat.yaml
```

Never merge directly from a 4-bit quantized base. Merging a QLoRA adapter loads the ordinary base and therefore needs more CPU/GPU memory. Pin and record the model revision, trainer lockfile, adapter digest, and exported bundle's `manifest.json` with any published model card.

## 4. Hugging Face and hosted fine-tuning providers

### Hugging Face datasets / TRL / AutoTrain

Upload the **generated bundle**, not `ai-training/eval.jsonl` and not training run directories:

```sh
cd ai-training/dist
huggingface-cli upload YOUR_ORG/sayanox-sft-v1 . \
  --repo-type dataset --exclude '.sayanox-ai-bundle'
```

Keep `manifest.json` if publishing provenance. For `datasets`, load `train.jsonl` and `validation.jsonl` as separate splits, then apply the base tokenizer's own chat template with assistant-only loss/masking supported by your trainer. `dataset_info.json` is specifically LLaMA-Factory registration metadata; Hub configs are declared in `README.md` YAML.

### Providers with OpenAI-compatible chat SFT

1. Confirm that the **specific provider and model** currently support supervised fine-tuning, system messages, JSONL upload, and your data-residency/license policy. Capabilities change; this kit does not claim every hosted model is fine-tunable.
2. Upload only generated `train.jsonl` and `validation.jsonl`. Never upload `eval.jsonl`, canonical records with eval answers, API keys, or `sayanox-runs/`.
3. Create the provider's supervised fine-tuning job, record its job/base-model IDs and hyperparameters, and wait for the resulting fine-tuned model ID.
4. Generate answer-free evaluation Batch requests for that model:

```sh
./tools/sxai requests 'ft:YOUR_FINE_TUNED_MODEL_ID' \
  --out ai-training/runs/tuned-batch-requests.jsonl
```

5. If the provider supports OpenAI-compatible Batch `/v1/chat/completions` jobs, submit that file using its dashboard/SDK, download the output JSONL, then convert and judge it:

```sh
./tools/sxai import-batch ai-training/runs/tuned-batch-output.jsonl \
  --out ai-training/runs/tuned-predictions.jsonl
./tools/sxai judge ai-training/runs/tuned-predictions.jsonl \
  --label tuned --model 'ft:YOUR_FINE_TUNED_MODEL_ID' \
  --report ai-training/runs/tuned-report.json
```

For providers without Batch support, collect the same `{"id":"eval-...","response":"..."}` JSONL through their SDK. Prediction order does not matter; IDs must exactly cover all 12 tasks with no duplicates or extras.

## 5. Baseline vs fine-tuned executable evaluation

Use the **same eval source, compiler binary, system prompt, decoding settings, and prompt/template** for baseline and tuned runs. The client sends `temperature: 0`, `max_tokens: 2048`, and no answers.

### Any OpenAI-compatible local server

Serve the unadapted base first (vLLM, SGLang, llama.cpp server, or LLaMA-Factory API), then run:

```sh
./tools/sxai run-eval 'http://127.0.0.1:8000/v1/chat/completions' \
  'SERVER_REPORTED_BASE_MODEL_ID' \
  --out ai-training/runs/baseline-predictions.jsonl
./tools/sxai judge ai-training/runs/baseline-predictions.jsonl \
  --label baseline --model 'SERVER_REPORTED_BASE_MODEL_ID' \
  --report ai-training/runs/baseline-report.json
```

Restart the server with the merged model or LoRA adapter, using the identical model chat template, and repeat with `tuned-*` filenames. For remote servers, set `SAYANOX_AI_API_KEY` in the environment; the runner passes it through a temporary mode-0600 curl config and does not write it to predictions or logs. Do not put credentials in URLs.

Finally compare paired task outcomes:

```sh
./tools/sxai compare \
  ai-training/runs/baseline-report.json ai-training/runs/tuned-report.json \
  --out ai-training/runs/comparison.json
```

The report includes pass rates, English/Bengali/Banglish and task breakdowns, improved IDs, regressed IDs, percentage-point delta, and an exploratory exact McNemar p-value. Comparison refuses mismatched eval/compiler hashes or infrastructure failures. Twelve tasks are a smoke benchmark, not proof of broad language mastery; inspect every regression and expand the held-out set.

### Extraction and judging contract

`judge` accepts the last complete ```` ```sayanox ```` or ```` ```sa ```` fence, otherwise a plausible unlabelled code fence or raw Sayanox. Output-only, explicitly wrong-language (for example `python` or `rust`), and truncated code fences fail extraction. Candidate code must pass gen2 C output, strict C, a 5-second run, an 8192-byte UTF-8 stdout bound, and exact expected stdout.

**Security:** judging executes untrusted model-generated programs. The tool clears child environment variables (`env -i`) and applies CPU/wall/file/memory limits, but these are not a complete filesystem/network sandbox. Run `judge` inside a disposable unprivileged container/VM with no secrets, no network, and no valuable writable files.

## 6. Tokenizer and continued pretraining

Default SFT keeps the base code tokenizer and chat template unchanged: Sayanox syntax is representable in existing text tokens, and adding embeddings on 51 examples can destabilize a model. Measure token fertility first. `tokenizer_plan.json` lists **normal-token candidates**, not special tokens. If you add tokens or train a byte-level BPE from `tokenizer_corpus.jsonl`, resize embeddings, train them, save the new tokenizer with the model, and compare against the unchanged-tokenizer baseline.

`pretrain.jsonl` is for optional domain-continued pretraining (`stage: pt` in frameworks that support it), not a replacement for instruction tuning and not from-scratch foundation training. Do not blindly mix document loss and chat SFT; keep an SFT-only baseline so you can measure whether continued pretraining helps or causes forgetting.

## 7. Grow the corpus safely

Add canonical 16-field rows to a copy of `records.jsonl` (or replace it after review), then run:

```sh
./tools/sxai validate --records path/to/records.jsonl
./tools/sxai export ai-training/dist
```

Rules enforced by the Sayanox validator:

- unique safe IDs, families, exact instruction/input prompts, and whitespace-normalized solution code;
- UTF-8/control/size bounds, exact record keys, unique tags, and dual-license provenance;
- `en`, `bn`, or `bn-Latn`; task/verify/code/stdout consistency;
- debug input contains exact `bad_code`, which the compiler must reject; repaired code must run;
- executable answers contain exact canonical code in a `sayanox` fence;
- families, exact prompts, and whitespace-normalized solutions cannot cross train/validation/eval; held-out prompts/solutions cannot enter SFT, pretraining/tokenizer corpora, RAG, or generated context (`eval_tasks.jsonl` deliberately contains prompt IDs/text only).

Generate candidate tasks with an AI if useful, but accept them only after human review and the official compiler gate. Keep an entire template/problem family in one split. Never “repair” a model's failed held-out answer by adding that answer or a near-duplicate to training; create a genuinely new train family instead.

## 8. Repository acceptance and tested lanes

```sh
./sx target test-sxai
```

The cold target builds pure-Sayanox `sxai` and `sxai_test`, uses official gen2 + strict C for corpus/eval oracles, checks two byte-identical exports, SHA tampering/staleness and symlink rejection, train-only Bengali/Banglish RAG, wrong-language extraction/refusal controls, judge/report-tamper/comparison fixtures, Batch round-trip/mismatch rejection, inherited stdout, and a network-free OpenAI-compatible transport/credential mock. It does **not** install a trainer, download weights, call a paid API, or train a model.

Tested implementation lane: native x86-64 Sayanox tools on Linux with POSIX `sh`, `timeout`, `env`, `curl` (remote eval only), `sha256sum`, and a GNU11 C compiler. `./sx tool sxai` and `test-sxai` build `tools/sxai*.sa` with `sxc_native`; compiling those tool drivers themselves through gen2 is not a v1 compatibility claim. Corpus acceptance lane: published gen2 C output + strict C + exact stdout. Other Sayanox native/multi-ISA backends have narrower language profiles and are not claimed as full-corpus compiler lanes.

## বাংলা / Banglish দ্রুত নির্দেশনা

অন্য AI-কে Sayanox শেখাতে প্রথমে `SYSTEM_PROMPT.md` বা `context_pack.md` system context-এ দিন। বড় context না দিলে `sxai context "আপনার প্রশ্ন"` দিয়ে শুধু প্রাসঙ্গিক নিয়ম ও train-only উদাহরণ আনুন। Weight permanently শেখাতে চাইলে existing code instruct model-এ `llamafactory_lora_sft.yaml` বা কম VRAM-এ `llamafactory_qlora_sft.yaml` চালান। Training শেষে একই ১২টি unseen task-এ baseline ও tuned model চালিয়ে `sxai compare` করুন—শুধু loss কমলেই ভাষা শেখা প্রমাণ হয় না।

মনে রাখবেন: `eval.jsonl`-এর উত্তর কখনো training, prompt বা RAG-এ দেবেন না। ছোট corpus দিয়ে শূন্য থেকে foundation model বানানোর চেষ্টা নয়; ভালো code model-কে specialization দেওয়াই এখানকার সঠিক পদ্ধতি।
