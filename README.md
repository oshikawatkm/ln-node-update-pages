# LN ノード構成の変遷 / How Lightning node architectures evolved

LND と Core Lightning の各リリースで、ノードの構成がどう変わってきたかを構成図で見られるサイトです。1 ページの中で実装を切り替えられ、切り替えるとリリース日で揃えたもう一方の版に移ります。日本語と英語に対応しています。

A single-page site showing how the node architectures of LND and Core Lightning changed release by release. Switch implementation on the same page; the other one opens at its release from the same date. Japanese and English.

公開 URL / Site: https://oshikawatkm.github.io/ln-node-update-pages/

姉妹サイト / Sister site: https://oshikawatkm.github.io/bitcoin-core-update-pages/

## 構成 / Layout

- `build/data_lnd.py`・`build/data_cln.py` — 実装ごとの版・箱（機能）・修正と変更・次版の予定 / releases, components, fixes and changes, planned changes per implementation
- `build/data_common.py` — 共通の枠・矢印と、仕様の議論（BOLTs PR・lightning-dev・Delving Bitcoin）/ shared groups, arrows and spec discussions
- `build/template.html`・`build/base.css` — ページの雛形 / page template
- `build/build.py` — 上の 2 つから `site/index.html` を作る / builds `site/index.html`
- `site/` — 公開されるファイル（HTML 1 ファイル、データ埋め込み）/ the published files
- `.github/workflows/pages.yml` — `main` への push で GitHub Pages に公開 / deploys on every push to `main`

```sh
python3 build/build.py   # site/index.html を作り直す / rebuild
```

## データの方針 / Data policy

- 版: 各リポジトリの Git タグ（rc を除く）。各系列の最初の版、事件として知られた修正を含むパッチ版、最新版を載せる。Core Lightning の 0.6〜0.10 系の x.y.z は機能追加を含むのですべて載せる / releases: Git tags without release candidates; the first release of each line, patch releases with well-known incident fixes, and the latest one. Core Lightning 0.6–0.10 x.y.z releases carried features, so all are listed
- 箱の導入版・削除版: リリースノート（LND は `docs/release-notes` と GitHub Releases、CLN は `CHANGELOG.md`）とコードの追加日。出典は各箱の詳細に記載 / introduction and removal from release notes and code history, linked per component
- 周辺ツール: 別リポジトリの最初のリリースの日付で、その日以降の版に表示 / companion tools appear from their first release date
- 議論: BOLTs リポジトリの PR、lightning-dev メーリングリスト、Delving Bitcoin のみ。発言は要約・意訳 / discussions come only from BOLTs PRs, lightning-dev and Delving Bitcoin, paraphrased
