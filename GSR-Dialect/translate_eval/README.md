# Dialect Translation Evaluation Scripts (Single Test Set)

Compute three metrics on a **single test set**: BLEU, Qwen consistency, and DS score
(DeepSeek-as-judge). All three inputs are plain text in the `key<whitespace>text` format —
**no JSONL, no test-set-name mapping table required**.

| Script | Usage | Output |
|---|---|---|
| `eval_bleu.sh` | `bash eval_bleu.sh <pred> <mandarin_ref> <out.bleu>` | `<out>.bleu` |
| `eval_consistency.sh` | With dialect ref: `bash eval_consistency.sh <pred> <dialect_ref> <mandarin_ref> <out_prefix>`<br>Without dialect ref: `bash eval_consistency.sh <pred> <mandarin_ref> <out_prefix>` | `<out_prefix>.eval_dialect_consistency.{jsonl,summary.json}` |
| `eval_ds.sh` | With dialect ref: `bash eval_ds.sh <pred> <dialect_ref> <mandarin_ref> <out_prefix>`<br>Without dialect ref: `bash eval_ds.sh <pred> <mandarin_ref> <out_prefix>` | `<out_prefix>.eval_ds.{tsv,score.tsv}` |

## Inputs

- **Predictions**: one `<key> <machine translation>` per line
- **Dialect reference**: one `<key> <dialect source text>` per line (judge context; the `source` column for DS)
- **Mandarin reference**: one `<key> <reference Mandarin translation>` per line

Both `eval_consistency.sh` and `eval_ds.sh` can run **without the dialect reference**. In that
case the judging prompt contains no dialect source — consistency drops `--source-file`, and DS
switches to its no-dialect judge:

```bash
bash eval_consistency.sh <pred> <mandarin_ref> <out_prefix>
bash eval_ds.sh          <pred> <mandarin_ref> <out_prefix>
```

## Example

```bash
PRED=/path/to/pred.txt DIAL=/path/to/dialect.txt REF=/path/to/mandarin.txt
bash eval_bleu.sh        $PRED $REF       /path/out/xxx.bleu
bash eval_consistency.sh $PRED $DIAL $REF /path/out/xxx   # with dialect ref
bash eval_ds.sh          $PRED $DIAL $REF /path/out/xxx   # with dialect ref
bash eval_consistency.sh $PRED $REF       /path/out/xxx   # without dialect ref
bash eval_ds.sh          $PRED $REF       /path/out/xxx   # without dialect ref
```

Before running, activate a Python environment that provides `sacrebleu / requests / tqdm`
(e.g. `pip install sacrebleu requests tqdm`). Qwen consistency and DS scoring call external
APIs, so an internet connection is required.

## Underlying tools

The original tools behind consistency / DS evaluation only accept JSONL sources, so variants
that read `key<whitespace>text` directly are provided (JSONL vs. plain text is auto-detected,
**no conversion needed**):

| File | Role |
|---|---|
| `tools/compute-bleu.py` | BLEU computation (sacrebleu, tokenize=zh) |
| `tools/eval_dialect_consistency_txt.py` | Qwen consistency evaluation (Qwen3.8-Max API judge, 0–10 scale, threshold 6); accepts plain-text source |
| `tools/build_ast_eval_tsv_txt.py` | Builds the 4-column TSV for DS; accepts plain-text source |
| `tools/eval_score_ds.py` | DS judge (DeepSeek, 1–5 scale) |
| `tools/build_ast_eval_tsv_nodialect.py` | Builds the 3-column TSV for the no-dialect-source DS variant (reference + prediction only) |
| `tools/eval_score_ds_nodialect.py` | DS judge for the no-dialect-source variant |

## Notes

1. **Which file drives the sample set**: BLEU iterates over the **Mandarin reference**;
   consistency / DS iterate over the **dialect reference** (source). Keys must match across the
   three files (no key alignment is performed in this mode).
2. **DS score-file column layout** (when averaging, the script locates the `score` column by
   its header — already handled):
   - With dialect source (6 columns): `id source_dialect reference_mandarin machine_translation score reason`
   - Without dialect source (5 columns): `id reference_mandarin machine_translation score reason`
3. The scripts **do not activate conda** themselves; activate your environment before running.