# Amazon Ad Director

An independent, MIT-licensed agent skill and Python tool for preparing e-commerce image prompts and timed shot lists. No affiliation with Amazon. No network calls, API keys or third-party dependencies in the CLI.

## Try it in one minute

Clone this repository and run the following from its root with Python 3.9+.

```sh
python3 director.py example.json
python3 -m unittest -v
```

The synthetic cup brief yields one A+ prompt and a 2.5-second shot. Item 02 is skipped. Change total_seconds to 3 to see the duration check fail.

## Two ways to use it

1. **Agent workflow** — Point a compatible assistant at [SKILL.md](SKILL.md) and provide your approved brief and product references. Ask for a specific scope, such as “只做 A+ 01，保留原英文标题，杯口材质以实拍为准。” File and image reading depend on the host assistant.
2. **Offline workflow** — Copy [example.json](example.json), edit it and pass its path to director.py. Output is Chinese prompt text. The CLI does not inspect photos, read spreadsheets, call a model, render images or certify marketplace compliance.

## Brief format / 需求格式

| Field | Meaning |
|---|---|
| style | Shared typography, palette and lighting / 全局品牌风格 |
| items | Ordered list of canvases or shots / 按原顺序逐项填写 |
| id | Unique string, e.g. SKU-A 01 / 唯一图号 |
| kind | main 主图 · detail 副图 · a+ 合屏或单屏 · edit 局部修改 · shot 分镜 |
| size | Dimensions or ratio, e.g. 1464x600 or 16:9 |
| reference | Human-readable photo label / 产品参照说明 |
| lock | Product traits to preserve / 禁改项 |
| scene | Composition, action, copy placement or edit boundary / 画面要求 |
| copy | Optional exact visible text. Omit on main images / 上图原文 |
| skip | Set true to omit the item / 跳过该项 |
| seconds | Duration per shot in seconds, up to three decimal places |
| total_seconds | Required at the root for video. Must equal the sum of active shots |

## 中文工作流

将同一套图的字体、配色和光向写入 style。每个实际画布写一项，双屏合图在 scene 写明裁切线。只改颜色时，reference 标明底图和色样，lock 写明必须保留的轮廓与面料。程序校验结构和时长，最终需人工对照实物、商标、文案和平台规则。

## Contributing

Add a minimal synthetic brief and expected behavior for regressions. Run the offline tests before opening a pull request. Keep client files, private listings, unpublished claims and credentials out of examples and bug reports.

[MIT](LICENSE)
