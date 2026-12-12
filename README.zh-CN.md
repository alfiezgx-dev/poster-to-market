# Poster to Market · 出海海报与动态设计

[English](README.md) · [完整工作流程](skills/poster-to-market/SKILL.md) · [制作指南](skills/poster-to-market/references/renderer.md)

**遮住标题，观众还能看出产品帮了什么忙吗？**

把一张中文产品海报做成适合目标市场的英文海报，再让卖点在短视频里发生一次。

<p align="center">
  <img src="examples/source-zh.jpg" width="35%" alt="中文海报，买面包，骑车去。">
  <img src="examples/poster-en.jpg" width="35%" alt="英国市场英文海报，The bakery run, by bike.">
  <img src="examples/bakery.gif" width="24.6%" alt="面包袋落入车筐，镜头拉开，露出整车与试骑邀请。">
</p>

中文写「买面包，骑车去。」英文用 **The bakery run, by bike.** 让英国读者先想起一次熟悉的短途出门。前筐能做什么，交给画面。先看面包袋落到筐沿后面，再拉开镜头，看清整辆车。

示例品牌 LOOPWICK 为虚构品牌。矢量插画、动态场景与十秒配乐均为本项目制作。页面上的 GIF 静音，按下方命令可以生成带音乐、纸袋声和收尾音效的 MP4。

## 拿一张真实海报试试

上传核准的中文母版、产品原图和官方标志，直接提出需求。

> 用 $poster-to-market 把这张海报改给英国通勤人群。保持产品和标志原样，选一个日常场景，做一张 4:5 英文海报和一条 10 秒竖屏动态海报。保留所有参数的适用条件，交付可编辑文件、成品和仍需确认的地方。

| 你想做什么 | 具体处理 |
| --- | --- |
| 只改中文或乱码 | 锁住编辑区域之外的构图、人物、光影和产品，检查小字、界面和旧标志残影 |
| 给几款产品做同系列海报 | 比较实际字高、基线、标签内边距、主体比例和光学对齐 |
| 从静态做成动态 | 逐镜安排画面、动作与镜头、字幕、音乐，复核动作中途的遮挡和文字碰撞 |
| 从成片反推平面 | 以指定终版视频为母版，找到能说明卖点的瞬间，重排高清文字，避免旧稿内容回流 |

## 安装和运行

可以通过 skills CLI 安装，也可以将[完整技能目录](skills/poster-to-market)复制到兼容智能体的技能目录。

```sh
npx skills add alfiezgx-dev/poster-to-market --skill poster-to-market
```

在项目根目录运行以下命令。Python 3.9 及以上版本即可检查文案并生成示例 SVG，无需 API 密钥。

```sh
S=skills/poster-to-market
python3 -B "$S/scripts/review.py" "$S/assets/bakery.json"
python3 -B "$S/scripts/poster.py" --out bakery-art --svg-only
```

若要同时导出高清 PNG 和带声音的 MP4，需要支持 librsvg、libx264 和 AAC 的 FFmpeg。建议安装 Liberation Sans Bold、Liberation Serif Italic 和 Noto Sans CJK SC 字体。每次使用新的输出目录。

```sh
python3 -B "$S/scripts/poster.py" --out bakery-film --video
python3 -B -m unittest discover -s tests
```

## 最容易写错的一个字

把[车队参数示例](skills/poster-to-market/assets/fleet.json)复制到私人工作目录，将「合计承重 3 kg」改成「每个挂钩 3 kg」，再对副本运行检查。缺失的限定语和多出来的承诺都会触发提示。也可以试着删掉续航数字对应的双电池测试条件。

检查程序依据你填写的已核准事实核对文字，不能自行判断真实参数、译文语义和素材授权。通用渲染器支持已准备好的产品图、标志和英文文案，提供一种可编辑版式。复杂的原图修复、真实产品动作和多品牌排版仍需相应的源文件和制作工具。

[英文文案与事实核对](skills/poster-to-market/references/localisation.md) · [美术与动效验收](skills/poster-to-market/references/visual-motion.md) · [换成自己的产品图](skills/poster-to-market/references/renderer.md)
