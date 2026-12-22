# 传媒行业智能投研 Skill

面向传媒研究的项目级 AI Skill，配套 Python 评分代码与研究底稿。核心是研究任务拆解、因子配置和数据质量控制。

## 快速浏览

直接打开 [index.html](index.html)，不需要安装依赖。

- [核心 SKILL.md](SKILL.md)：真实指令规范；[网页阅读版](skill.html)
- [行业研究](case-sector.html) · [个股分析](case-focus.html) · [量化评分](case-quant.html)
- [完整报告](report.html)：详细研究材料，供备查

## 复现计算

```bash
python -m pip install -r requirements.txt
python scripts/run_skill.py --mode replay
```

输入位于 `data/`，计算程序位于 `scripts/`，结果及审计日志位于 `output/`，三条流程说明位于 `workflows/`。replay 复算固定快照；refresh 需要经过人工确认的新数据，不会自动生成最新研报。网页无需 API 密钥。

## 研究范围

行情日期 2026-12-18，信息截止 2026-12-20。研报证据 7 份 / 18 条；详细样本 12 只、九因子模型；申万公开代理池 129 只，四因子有效 122 只，六因子完整子样本 59 只。代理池不是中信正式成分；本次传媒样本未做历史收益回测。旧量化项目结果仅用于既往因子证据复核。

## GitHub Pages 发布

解压，打开项目目录，将里面的文件和子目录上传至仓库根目录。Settings → Pages → Deploy from a branch → main → / (root) → Save。复制发布后的 Pages 地址至简历。上传前检查数据授权和隐私，勿上传 API Key、未授权研报或敏感信息。

页面中的案例卡片可直接进入独立详情页；案例页支持顶部切换与返回案例列表，无需下载报告。
