# Publishing this dataset

Three copies, one source. All payloads are generated from `datasets.json` and `data/`, so re-running `node scripts/build-publication-assets.mjs` after a data change keeps every listing in step.

| Platform | Payload | Command | What it needs |
| --- | --- | --- | --- |
| Zenodo (DOI) | `dist/zenodo-metadata.json`, `dist/reewii-open-data-v2.0.0.zip` | `node scripts/publish-zenodo.mjs --publish` | `ZENODO_TOKEN` |
| Hugging Face | `dist/huggingface/` | `node scripts/publish-hf.mjs --push` | `HF_TOKEN` |
| Kaggle | `dist/kaggle/` | `node scripts/publish-kaggle.mjs --push` | `%USERPROFILE%\.kaggle\kaggle.json` |

Each script runs as a dry run without its flag, and refuses to publish without credentials rather than half-doing it.

## Zenodo

Two ways to get the DOI, pick one.

**A. GitHub integration (recommended).** Log in at <https://zenodo.org> with GitHub, open Settings → GitHub, flip the switch for `REEWII-hub/reewii-open-data`. Every future GitHub release then mints a DOI automatically, and the concept DOI stays stable across versions. No token, no script.

**B. REST API.** Create a token at <https://zenodo.org/account/settings/applications/tokens/new/> with `deposit:write` and `deposit:actions`, then:

```powershell
$env:ZENODO_TOKEN='...'
node scripts/publish-zenodo.mjs --publish
```

The DOI lands in `dist/zenodo-doi.txt`. Test against `--sandbox` first if you want a throwaway DOI.

## Hugging Face

Token at <https://huggingface.co/settings/tokens> with write scope. The repo is created as a **dataset** at `REEWII/reewii-open-data`; `dist/huggingface/README.md` is the dataset card, with one config per table so the viewer loads each CSV as its own split.

```powershell
$env:HF_TOKEN='...'
node scripts/publish-hf.mjs --push
```

## Kaggle

Settings → API → Create New Token, save the file to `%USERPROFILE%\.kaggle\kaggle.json`. The CLI lives in `.venv-pub` (`kaggle` 2.2.5; it needs `six`, already installed).

```powershell
node scripts/publish-kaggle.mjs --push
```

First run creates `reewii/reewii-open-data`; later runs push a new version. Files are uploaded as one zip (`--dir-mode zip`), which keeps the 16 CSVs together in the viewer.

## After the DOI exists

1. Put the DOI into `CITATION.cff` (`doi:` field) and into the Dataset JSON-LD on each of the sixteen pages, so the machine-readable record points at a permanent identifier rather than a release tag.
2. Add the DOI to `dist/huggingface/README.md` and the Kaggle description, so the three copies cross-reference each other.
3. Then the outreach step: one pull request to a furniture or interior-data awesome-list, citing the DOI.

## Live status (2026-12-15)

| Platform | URL | State |
| --- | --- | --- |
| Zenodo | <https://doi.org/10.5281/zenodo.25243603> | Published, 61 198 B zip, concept DOI |
| Kaggle | <https://www.kaggle.com/datasets/reewiishop/reewii-open-data> | Public, 16 CSVs, CC-BY-4.0 |
| Hugging Face | <https://huggingface.co/datasets/reewii/reewii-open-data> | Public, 16 configs, 19 files |
| GitHub | <https://github.com/REEWII-hub/reewii-open-data> | Source of truth, release v2.0.0 |

Three things bit us on the way, recorded so the next run does not repeat them:

1. **Zenodo 403s any non-browser User-Agent.** Every endpoint, including the public record API,
   answers with an HTML page saying "unusual traffic". It is not the token and not the IP: send a
   Chrome UA plus `Accept: application/json` and the same request returns 200.
2. **Hugging Face's `/commit` NDJSON endpoint changed shape** — the hand-rolled payload now comes
   back `400 expected header at key`. `publish-hf.mjs` therefore shells out to `huggingface_hub`
   (`scripts/_hf_upload.py`), which tracks the format. `--repo` defaults to `reewii/reewii-open-data`.
3. **Kaggle CLI on Windows needs `%TEMP%\.kaggle-uploads` to exist** before upload (it does not
   create it, so every file dies with ENOENT), and it creates the dataset **private** unless the
   metadata carries `isPrivate: false`. Both are now baked into `publish-kaggle.mjs`.
