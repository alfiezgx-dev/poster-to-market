# Poster to Market · 出海海报与动态设计

[English](README.md) · [下载完整项目](https://github.com/alfiezgx-dev/poster-to-market/archive/refs/heads/main.zip) · [查看 Skill](skills/poster-to-market/SKILL.md) · [制作指南](PRODUCTION.md)

把中文产品简报改写成英文海报和十秒短片。出稿后做个小测试，**遮住标题，观众还能看出产品帮了什么忙吗？**

<p align="center">
  <a href="examples/dusk/film.mp4"><img width="48%" alt="Dusklet 暮色里的晚餐后咖啡" src="examples/dusk/poster.jpg"></a>
  <a href="examples/flow/film.mp4"><img width="48%" alt="Flowkin 审批进度和下一位签字人" src="examples/flow/poster.jpg"></a>
</p>

<p align="center"><a href="examples/dusk/film.mp4">看咖啡短片，含配乐</a> · <a href="examples/flow/film.mp4">看审批软件短片，含配乐</a></p>

**无需安装即可试改。** [下载 ZIP](https://github.com/alfiezgx-dev/poster-to-market/archive/refs/heads/main.zip)，完整解压，在电脑浏览器打开 `site/index.html`。任选一张海报，点标题改写英文，或按 **Hide headline** 暂时拿掉标题。可导出 PNG 和文字可编辑的 SVG。修改只保留在当前标签页，刷新或关闭前记得导出。编辑器为预览功能，只处理这两款示例，导出后请复核字体与换行，不会上传你的输入。

## 从两句中文出发

| 中文简报 | 英文主标题 | 画面承担的工作 |
| --- | --- | --- |
| 晚饭之后还想喝一杯？ | **Stay for coffee.** | 把卖点写成朋友之间的挽留。镜头从杯口切到暮色餐桌，包装正面交代脱因咖啡。 |
| 查看下一步轮到谁签字。 | **Who signs next?** | 前两步打勾，最后一张单据显示待签人的名字和沙漏，避免把待处理画成已完成。 |

Skill 负责引导智能体判断受众、改写英文、选择视觉方向和验收成品。渲染脚本使用已经核对的文案与准备好的素材。[咖啡简报](examples/dusk/brief.json)和[软件简报](examples/flow/brief.json)保留了英文与来源的对应关系。示例品牌与审批记录均为虚构，咖啡场景由 AI 生成。

## 换成你的项目

在支持该格式的智能体中安装 Skill，或者把[整个技能目录](skills/poster-to-market/)复制到智能体的技能目录。随后附上中文终稿、产品原图和正式标志。

```sh
npx skills add alfiezgx-dev/poster-to-market --skill poster-to-market
```

> 用 $poster-to-market 把这张中文产品海报改给英国消费者。选择一个画面能证明的卖点，保留产品结构、标志、数值和所有适用条件。交付一张 4:5 英文海报、一条十秒动态广告、可编辑文字以及仍需核实的事项。

只换文字时，指出不能动的区域。允许重新设计时，告诉智能体谁会看到这张海报、你希望对方做什么。[创意判断指南](skills/poster-to-market/references/art-direction.md)也覆盖产品原理、材质、对比和活动信息等场景。

## 从原始素材复现

准备 Python、Pillow、Fontconfig 和支持 librsvg 的 FFmpeg 后，在项目根目录运行以下命令。示例会加载项目自带字体，无需 API 密钥。

```sh
python3 demo.py --check
python3 demo.py dusk --out build/coffee
python3 demo.py flow --out build/approval
```

给渲染命令加上 `--video` 可重新生成动态特效和原创配乐。加 `--lite` 可快速制作静音版，保留文字和场景动画，背景特效使用单帧。每次指定新的输出目录。完整依赖与自有素材的使用方式见[制作指南](PRODUCTION.md)。

## 一个值得拦下的错误

[参数示例](skills/poster-to-market/assets/fleet.json)里，所有挂钩**合计承重 3 kg**。把英文写成 “3 kg per hook” 会改变产品承诺。校对程序能根据该示例的规则指出限定词缺失和错误措辞，还能检查续航数字是否保留测试条件。

```sh
python3 skills/poster-to-market/scripts/review.py skills/poster-to-market/assets/fleet.json
```

检查结果取决于录入的已核准事实。原始参数、图片里的文字、译文含义和素材授权仍需人工复核。

<details>
<summary>展开查看最初的单车案例，从中文原稿到英文和动效</summary>
<p align="center">
<img width="35%" src="examples/source-zh.jpg" alt="买面包，骑车去">
<img width="35%" src="examples/poster-en.jpg" alt="The bakery run, by bike.">
<img width="24.6%" src="examples/bakery.gif" alt="面包袋落到前筐边缘之后">
</p>

[复现原版插画与竖屏动画](skills/poster-to-market/references/renderer.md)

</details>

## 反馈真实难题

如果在其他行业遇到标题溢出、限定条件丢失、构图不适用等问题，欢迎在 [Issues](https://github.com/alfiezgx-dev/poster-to-market/issues) 留下虚构或脱敏的原文、目标受众与预期结果。请勿公开客户文件、个人记录或尚未发布的商业素材。
