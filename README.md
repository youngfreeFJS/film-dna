# 名导演调色 Skill · Film Color Cards

**她在咖啡店靠窗的位置，等一个人。**

![同一场等候的三种拍法。雪地反光照着她，街道倒影隔着她，红毛衣把她从蓝绿色背景里带出来。](docs/images/window.jpg)

左边，雪把她的脸照得很亮。我觉得她等的是一个很久没见的人。

中间，镜头退到街上。隔着玻璃看她，忽然有了另一个念头。**她等的人，会不会已经到了，只是没敢进去？**

右边，她换上红毛衣。我猜她等得有点烦了，下一秒就要拿起手机，问一句「你到底来不来？」

剧本里只有第一句话。剩下的，光和颜色替你写了。

**Film Color Cards** 把 15 部电影里的用光和配色，整理成一个能跟你一起改镜头的 Skill。给它一句戏，它会帮你决定光从哪儿来、颜色落在哪儿、观众第一眼看见什么。你可以拿走提示词，也可以在支持生图的环境里直接要样片。

[安装](#install)　·　[试拍第一镜](#try)　·　[看 15 张配色卡](#gallery)　·　[离线用法](#offline)

<a id="try"></a>
## 试拍第一镜

装好后，把这段发给 Codex。

```text
$film-color-cards
末班车进站了。父亲站在站台上，手里拎着一袋还热的包子。
女儿隔着车窗看他。她没下车。

从女儿的位置拍，别让父亲哭，也别加字幕。
给我两版提示词。一版让人觉得她明天就会回来，
另一版让人觉得，这是她最后一次见到他。
```

同一个车窗，可以这样处理。

**明天见**　站台小店的暖光落在父亲手上。白色塑料袋被照得半透明，袋口凝着一层细小的水珠。车窗边缘有一点雾，父亲的眼睛还看得清。

**最后一面**　站台尽头一盏冷白灯，父亲的脸隐进灰蓝色里。车厢内的灯倒映在玻璃上，恰好隔在两个人之间。整幅画面，只有那袋包子还透着一点暖黄。

这两段是示例写法。换成你自己的戏时，试着留下一件舍不得删掉的东西。这里是那袋包子。

## 最好用的时候，往往是第二轮

客户看完第一版，说「再冷一点，但人别显得生病」。

把原图或原提示词一起发过来，告诉它什么不能动。

```text
$film-color-cards
保留构图、人物和红毛衣。只改窗外的光。
给我一句修改指令，再告诉我改完只检查哪里。
```

> 把窗外暖灰色的街景换成阴天的蓝灰，冷光只擦过靠窗一侧的发梢，保留脸颊的血色和毛衣原来的红。
>
> 先看嘴唇。嘴唇也变紫了，说明冷色越过了窗边。

如果要跟客户选方向，可以让它给三版样片各写一句推荐理由。想让三版构图完全一致，带上同一张底图，明确写「只调色」。上面的三联图是 AI 生成的分组示例，服装、布景和景别也有变化。

<a id="install"></a>
## 安装

下载仓库 ZIP 并解压，或把仓库克隆到本机。在仓库根目录运行以下命令，将 Skill 安装到当前用户的 Codex 中。

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
target="${CODEX_HOME:-$HOME/.codex}/skills/film-color-cards"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then
  ln -s "$PWD/skills/film-color-cards" "$target"
else
  echo "已存在 $target，保留现有版本"
fi
```

这是指向源码的链接，更新仓库后不必再次安装。已有同名 Skill 时先检查原来的目录，避免重复安装。如果你只拿到了独立 Skill 压缩包，直接把解压出的 `film-color-cards` 文件夹放到技能目录即可。

新开一个会话，输入 `$film-color-cards`，接上你的场景。只写提示词时无需 Python 或额外的 API 密钥。出图需要当前 AI 工具有图像生成能力，具体模型和用量由工具决定。

<a id="gallery"></a>
## 15 部电影，5 个拍摄决定

选一行最像你现在的问题。点第一列看样片，在[完整配色库](skills/film-color-cards/references/cards.md)查中英提示词、运镜和改稿建议。

| 我卡在哪一步 | 可以先试哪三张 |
| --- | --- |
| [一种颜色怎么拍出层次？](docs/images/05.jpg) | 01《蓝》 · 02《西部往事》 · 03《呼喊与细语》 |
| [怎么让人物从背景里跳出来？](docs/images/06.jpg) | 04《回归》 · 05《天使爱美丽》 · 06《爱乐之城》 |
| [想让观众记住一件东西，怎么拍？](docs/images/07.jpg) | 07《她》 · 08《辛德勒的名单》 · 09《月光男孩》 |
| [什么光能让人一眼看出时间和距离？](docs/images/08.jpg) | 10《天堂之日》 · 11《情书》 · 12《一一》 |
| [少用颜色，画面还能靠什么撑起来？](docs/images/09.jpg) | 13《罗马》 · 14《灯塔》 · 15《刺客聂隐娘》 |

<details>
<summary>展开看五组样片</summary>

![单一主色](docs/images/05.jpg)
![双色对照](docs/images/06.jpg)
![叙事线索](docs/images/07.jpg)
![现场光线](docs/images/08.jpg)
![明暗质地](docs/images/09.jpg)

</details>

每张卡只借一部电影里的一种手法。色条和五格刻度是创作建议。所有示意图均由 AI 生成，未使用原片剧照。想查「黑位」「高光滚降」这些词，翻开[光色词典](skills/film-color-cards/references/words.md)。

<a id="offline"></a>
## 不开 AI 也能查卡

在仓库根目录使用 Python 3.9 或更高版本。脚本只依赖标准库，离线运行。

```sh
python3 skills/film-color-cards/scripts/cards.py list
python3 skills/film-color-cards/scripts/cards.py show 岩井俊二 杨德昌 阿莫多瓦
python3 skills/film-color-cards/scripts/cards.py prompt 11 12 04 --scene '短发女人坐在咖啡店窗边，望着窗外。'
python3 skills/film-color-cards/scripts/cards.py prompt 12 --scene 'A woman waits by a cafe window.' --lang en --motion --json
```

脚本按原样拼接场景和卡片。它不会翻译你写的场景、检查布景冲突或生成图片。比如你给的是夏夜，选了《情书》，草稿里可能仍然有雪。把这段交给 Skill，要求「保留夏夜，只借光线」，它就可以把雪地反光换成对街白墙反来的光。

## 一起加一张卡

从 [cards.md](skills/film-color-cards/references/cards.md) 复制一张卡，保留字段和全角空格，换上新的两位数编号。写清这个镜头里最值得借的一件事，再补上它最容易拍坏的地方。新增片目后，同步更新入口索引、上表和测试中的数量。

```sh
python3 -m unittest discover -s tests -v
python3 tools/package.py
```

第二条命令生成 `dist/film-color-cards.zip`，可以单独分发。测试在临时目录解压安装包，验证片目检索、双语草稿、运镜开关和输入错误处理。

这份练习的起点是 [Miller 关于 AI 电影配色的文章](https://x.com/TuyetloanP81840/status/2125857648683933907)。这里换了 15 部电影，重新编写配色卡、脚本和样片。各片的参考资料在卡片末尾。

如果你愿意分享一次改稿，我最想看到的是那两张只差一点的图。还有你最后决定，**把哪一点光留下来。**
