<h1 align="center">Film Color Cards</h1>

<p align="center"><strong>名导演调色 Skill</strong> · 一句场景，15 种电影配色。</p>

<p align="center">
  <a href="skills/film-color-cards/SKILL.md"><img src="docs/badges/codex.svg" alt="Codex Skill"></a>
  <a href="#使用示例"><img src="docs/badges/prompts.svg" alt="中英文提示词"></a>
  <a href="#离线-cli"><img src="docs/badges/python.svg" alt="可选 CLI 需要 Python 3.9+"></a>
</p>

<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a>
  <br>
  <a href="#快速开始">快速开始</a> · <a href="#使用示例">示例</a> · <a href="#配色库">配色库</a> · <a href="#离线-cli">CLI</a> · <a href="#开发与贡献">贡献</a>
</p>

![复制一句话，生成名导演电影风格样片！雪地反光、街道倒影和红绿对照三种拍法。](docs/images/window-cover.jpg)

<p align="center"><sub>岩井俊二《情书》 · 杨德昌《一一》 · 阿莫多瓦《回归》</sub></p>

> 她坐在咖啡店窗边等人。镜头退到街上，隔着玻璃看她。<br>
> 这时你才想到，**她等的人，会不会已经到了，只是没敢进去？**

Film Color Cards 把 **15 部电影、5 种配色方法**整理成一套 Codex Skill。输入场景或参考图，生成中英文生图提示词、对照样片方案和运镜建议。也可以用它改稿，比如「再冷一点，但别让嘴唇变紫」。

## 快速开始

下载并解压仓库，或克隆到本地。在仓库根目录运行以下命令（macOS / Linux）。

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
ln -s "$PWD/skills/film-color-cards" "$skills/"
```

新开一个 Codex 会话，试试这条指令。

```text
$film-color-cards 她坐在咖啡店窗边等人。
用 11、12、04 三张卡各写一版中文提示词。保留人物和动作，让三张图讲出不同的故事。
```

Skill 本身无需 Python。要直接生成样片，请在支持生图的会话里加上「每版各生成一张图」。上方三联图为 AI 生成的创意示例，服装、布景与景别会随方案变化。

<details>
<summary>手动安装、更新与卸载</summary>

- **手动安装**　把 [film-color-cards](skills/film-color-cards) 整个目录复制到 `~/.codex/skills/`。如果设置过 `CODEX_HOME`，使用它下面的 `skills/`。Windows 默认目录为 `%USERPROFILE%\.codex\skills\`。
- **更新**　上面的命令创建符号链接。保留仓库位置，更新源码后新开会话即可。若提示同名文件已存在，先核对原安装位置。
- **卸载**　使用链接安装时，只移除技能目录里的链接，保留仓库源码。手动安装时，移走对应的技能文件夹。

</details>

## 使用示例

| 任务 | 在 `$film-color-cards` 后输入 |
| --- | --- |
| 多版提案 | 末班车靠站，父亲拎着热包子站在车窗外。分别拍出「明天见」和「最后一面」。 |
| 只改颜色 | 保留底图的构图、衣服和光向，只把窗外调冷。给我一句编辑指令。 |
| 改提示词 | 看看「冷蓝色铺满全图，肤色保持暖色」哪里冲突，只改一句。 |
| 分镜连续性 | 把这个场景拆成三个镜头。保持红围巾的颜色和主光方向一致，附英文运镜提示。 |

<details>
<summary><strong>查看示例输出</strong> · 同一个车窗，两种告别</summary>

**明天见**<br>
站台小店的暖光落在父亲手上。白色塑料袋被照得半透明，袋口凝着细小的水珠。车窗边缘有一点雾，父亲的眼睛还看得清。

**最后一面**<br>
站台尽头一盏冷白灯，父亲的脸隐进灰蓝色里。车厢内的灯倒映在玻璃上，恰好隔在两个人之间。整幅画面，只有那袋包子还透着一点暖黄。

</details>

## 配色库

[查看全部配色卡](skills/film-color-cards/references/cards.md) · [光色术语词典](skills/film-color-cards/references/words.md)

| 编号 | 方法 | 电影 | 样片 |
| :---: | --- | --- | :---: |
| 01–03 | 单一主色 | 《蓝》《西部往事》《呼喊与细语》 | [预览](docs/images/05.jpg) |
| 04–06 | 双色对照 | 《回归》《天使爱美丽》《爱乐之城》 | [预览](docs/images/06.jpg) |
| 07–09 | 叙事线索 | 《她》《辛德勒的名单》《月光男孩》 | [预览](docs/images/07.jpg) |
| 10–12 | 现场光线 | 《天堂之日》《情书》《一一》 | [预览](docs/images/08.jpg) |
| 13–15 | 明暗质地 | 《罗马》《灯塔》《刺客聂隐娘》 | [预览](docs/images/09.jpg) |

每张卡提取一部电影里的一种手法，包含用色、反差、黑位、高光、中英文提示词、运镜与修正建议。色条和刻度仅用于比较创作方向。

## 离线 CLI

Python 3.9+，仅使用标准库。在仓库根目录运行。

```sh
python3 skills/film-color-cards/scripts/cards.py list
python3 skills/film-color-cards/scripts/cards.py show 11 杨德昌 回归
python3 skills/film-color-cards/scripts/cards.py prompt 11 12 04 --scene '她坐在咖啡店窗边等人。'
```

**输出英文运镜草稿和 JSON**

```sh
python3 skills/film-color-cards/scripts/cards.py prompt 12 \
  --scene 'A woman waits by a cafe window.' --lang en --motion --json
```

CLI 按原样拼接场景和卡片。它不调用模型、不翻译输入，也不生成图片。需要根据场景调整时，用 Skill 说明约束，例如「保留夏夜，把雪地反光换成对街白墙的反光」。

## 开发与贡献

```sh
python3 -m unittest discover -s tests -v
python3 tools/package.py
```

测试会在临时目录解压并验证安装包。构建产物为 `dist/film-color-cards.zip`。

新增配色卡时，按 [cards.md](skills/film-color-cards/references/cards.md) 的字段格式分配两位数编号，补上中英文提示词、运镜和常见问题，并更新 [Skill 索引](skills/film-color-cards/SKILL.md)、文档与[测试](tests/test_cards.py)。

## 致谢

选题受到 [Miller 的 AI 电影配色文章](https://x.com/TuyetloanP81840/status/2125857648683933907)启发。本项目重新选取 15 部影片，编写配色卡与工具。片目资料见各卡末尾，仓库中的样片均由 AI 生成。
