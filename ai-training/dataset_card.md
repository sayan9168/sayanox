---
pretty_name: Sayanox Language AI Training Kit v1
language:
  - en
  - bn
license: other
license_name: MIT OR Sayanox-1.1
license_link: https://github.com/sayan9168/sayanox/blob/main/LICENSE
task_categories:
  - text-generation
tags:
  - code
  - programming-language
  - sayanox
  - sft
  - compiler-verified
size_categories:
  - n<1K
configs:
  - config_name: chat
    data_files:
      - split: train
        path: train.jsonl
      - split: validation
        path: validation.jsonl
  - config_name: pretrain
    data_files:
      - split: train
        path: pretrain.jsonl
---

# Sayanox Language AI Training Kit v1

A small, high-precision seed corpus for teaching an existing language model the **Sayanox** programming language (`.sa`). It contains English, Bengali, and Banglish instructions, canonical Sayanox answers, language-boundary knowledge, and compiler-executable programs.

**This is a starter SFT/LoRA corpus, not enough data to pretrain a foundation model from scratch.** Start with a code-capable instruct model and evaluate before and after adaptation. The default recipe targets `{{BASE_MODEL}}` with the `{{TEMPLATE}}` chat template.

## Counts and verification

| Split / artifact | Records |
| --- | ---: |
| SFT train | {{TRAIN_COUNT}} |
| SFT validation | {{VALIDATION_COUNT}} |
| Held-out executable evaluation prompts (answers excluded) | {{EVAL_COUNT}} |
| Compiler-checked positive programs in SFT | {{RUNNABLE_COUNT}} |
| Compiler-rejected debugging inputs in SFT | {{NEGATIVE_COUNT}} |
| Continued-pretraining/tokenizer documents | {{PRETRAIN_COUNT}} |

In the source repository, `./tools/sxai validate` checks JSON Schema field/pattern constraints plus explicit UTF-8 byte/control bounds, duplicate IDs/prompts/code, family-level split leakage, all positive programs, all intentional invalid programs, and exact stdout against the published Sayanox C-output compiler. Export runs schema, leakage, and compiler acceptance by default; `--fast` is available only for quick local export iteration.

## Files

- `train.jsonl`, `validation.jsonl`: strict `{"messages":[...]}` chat records (OpenAI/Hugging Face TRL/LLaMA-Factory compatible).
- `alpaca_train.json`, `alpaca_validation.json`: Alpaca arrays with `instruction`, `input`, `output`, and `system`.
- `pretrain.jsonl`: `{"text":...}` documents for optional continued pretraining; do not mix these blindly into chat SFT.
- `tokenizer_corpus.jsonl`, `tokenizer_plan.json`: raw UTF-8 text documents and a conservative tokenizer-adaptation plan.
- `GUIDE.md`: complete Banglish/Bengali-friendly setup, local/hosted training, RAG, and baseline comparison guide.
- `SYSTEM_PROMPT.md`, `context_pack.md`, `rag_chunks.jsonl`: immediate expert context, full offline context, and source-tagged train-only retrieval chunks.
- `language.json`: machine-readable grammar overview, value model, rules, and all 43 canonical builtins.
- `eval_tasks.jsonl`: held-out task IDs and prompts only—**no solutions or expected stdout**.
- `dataset_info.json`, `llamafactory_*.yaml`, `requirements-*.txt`: ready local LLaMA-Factory LoRA, QLoRA, merge, baseline/adapter chat setup, and direct dependency pins. Training outputs go to sibling `../sayanox-runs/`.
- `manifest.json`, `checksums.sha256`: provenance, input digests, counts, and payload integrity.

## Quick use

For LLaMA-Factory, run from this directory:

```sh
llamafactory-cli train llamafactory_lora_sft.yaml
# Or, on a supported CUDA + bitsandbytes setup:
llamafactory-cli train llamafactory_qlora_sft.yaml
```

For Hugging Face `datasets`, load the `chat` config with `train.jsonl` as the train split and `validation.jsonl` as validation, then use the **base model's own** `tokenizer.apply_chat_template`. Do not train with one template and serve with another.

For hosted fine-tuning APIs that accept OpenAI chat JSONL, upload `train.jsonl` and `validation.jsonl` only if the provider and model support fine-tuning and your data policy permits it. Never place API keys in this dataset.

## Bengali / বাংলা

এই corpus-টি existing code model-কে Sayanox syntax, semantics এবং বাংলা/Banglish coding prompt শেখানোর seed dataset। শূন্য থেকে foundation model pretraining-এর জন্য এটি যথেষ্ট নয়। `SYSTEM_PROMPT.md` কোনো chat AI-এ paste করলে training ছাড়াই শুরু করা যায়; আরও ভালো ফলের জন্য SFT/LoRA-এর আগে ও পরে held-out compiler evaluation চালান।

## Limitations and provenance

- All records are original curated text or generated from the dual-licensed Sayanox repository, under **MIT OR Sayanox-1.1**.
- The corpus intentionally teaches the published C-output language v1 profile. Native and multi-ISA backends have narrower documented subsets.
- A small seed corpus can overfit. Add diverse, compiler-checked real programs; keep whole task families in one split and never merge evaluation answers into training data.
- Exact stdout checks cover deterministic programs, not proof that an unconstrained model will always generate valid Sayanox.
- Normative language documents and source digests are listed in `manifest.json` and `language.json`.
