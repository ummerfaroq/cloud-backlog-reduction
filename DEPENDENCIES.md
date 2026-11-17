# Dependencies

| Package | Needed for | Required? |
|---|---|---|
| numpy, pandas, scipy, pyyaml | the `acfi_br` package, configs | yes |
| scikit-learn, matplotlib | every notebook block | yes (notebooks) |
| xgboost, lightgbm, catboost | gradient-boosting models in the model zoo (E3) | yes; CatBoost is used only if installed |
| shap | explanations of auto-closures (E11) | yes (E11 is skipped without it) |
| torch | FT-Transformer baseline (E3) | optional |
| sentence-transformers | MiniLM embeddings for Stage C clustering (E8); falls back to TF-IDF→LSA | optional |
| anthropic | LLM tier on the ambiguous band (E9), needs `ANTHROPIC_API_KEY` | optional; the block reports "not run" without it |
| jupyter, nbconvert, ipykernel | running notebooks with `run.py` | yes (notebooks) |
| pytest | tests | development |

The notebooks install missing optional packages on first run (cell E0.1). Each run writes
`environment.txt` (`pip freeze`) and `config.json` to the output folder.

## Pinned versions (reproducibility mode)

Set `pin_versions: true` in the config (or `ACFI_PIN=1`) to install the versions the
published results were produced with, then restart the kernel once:

```
scikit-learn==1.6.1
xgboost==3.4.1
lightgbm==4.6.0
catboost==1.2.10
shap==0.54.1
```

## External resources fetched at run time

* `github.com/invictus-ir/aws_dataset` is cloned if the Stratus dataset is not attached.
* `github.com/SigmaHQ/sigma` is cloned for the SigmaHQ baseline (v2, E12.7).
