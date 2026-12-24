# Exam Sprint Pro 2.3.3

把历年试卷、考纲、教材和课堂资料整理成三份可以打印和独立使用的 PDF。第一份总结考点与命题证据，第二份只放习题，第三份只放答案。默认目标为 90 分以上，可按实际满分和目标调整。

[下载 2.0.0 安装包](https://github.com/Sylvia66508/exam-sprint-pro/releases/download/v2.0.0/exam-sprint-pro.zip) · [线性代数样例](tests/guide.md) · [样例输入](tests/input.md)

## 安装与升级

解压后将完整的 `exam-sprint-pro` 文件夹放入 Codex 用户技能目录。使用仓库源码 ZIP 时只复制内层同名文件夹。已有定制版请先备份。

- Windows 默认位置为 `%USERPROFILE%\.codex\skills\exam-sprint-pro\SKILL.md`
- macOS / Linux 默认位置为 `~/.codex/skills/exam-sprint-pro/SKILL.md`

路径自定义时使用 `CODEX_HOME` 下的 `skills`。新会话中输入 `$exam-sprint-pro`。统计和文档检查使用 Python 3.10+ 标准库。精确数学验算及仓库回归测试另需 SymPy，可在当前 Python 环境运行 `python -m pip install sympy`。

## 调用示例

上传课程资料后发送：

```text
$exam-sprint-pro
请根据附件制作线性代数期末冲刺资料，目标 90/100。
还有 7 天，每天 2 小时。我不熟悉特征向量，请从先修知识讲起。
以本学期大纲为准，2025 年 A 卷没做过，留作终测。
```

## 2.3.3 更新

- 按可比卷统计覆盖率、题数和已知分值。副本使用统一编号，缺分和旧纲单列。无真题时不编造考频。
- 对照教材与课件定位题目，追踪设问、条件和知识组合变化，区分明确引用与结构相似。
- 综合分值、成本、迁移价值和个人基础安排顺序，提供时间减半方案。
- 补充先修知识与规范答卷，练习包括反向设问、边界反例或跨模块组合。
- 提供适合 Obsidian 的 12 章模板、集中答案、最后一小时安排和短时复测。
- 增加四个核验脚本及程序题运行流程。输入格式和边界见[核验说明](exam-sprint-pro/references/verification.md)。
- 默认三 PDF 交付，分别为 `课程-考点分析.pdf`、`课程-习题册.pdf` 和 `课程-答案册.pdf`。大 Markdown 只作为内部中间稿。
- 内置 CJK 字体嵌入、PDF 文字提取校验和 PDF 分页检查流程。
- 习题册和答案册使用黑白、卷头信息栏、连续题号、分值标注、答题留白和页码的高考试卷式排版。
- 习题册只保留题面和大块无边框空白，不绘制答题横线，不添加学习提示或解释段落。
- 删除习题册最上方品牌页眉，改用更清爽的中文字体，页脚仅保留页码。
- 删除卷头、章节和页脚的横线，姓名等信息只保留文字标签。

## 复现检查

在仓库根目录执行：

```sh
python -B -m unittest discover -s tests -v
python -B exam-sprint-pro/scripts/exam_statistics.py tests/papers.json
python -B exam-sprint-pro/scripts/math_verify.py tests/math.json
python -B exam-sprint-pro/scripts/document_check.py tests/guide.md
python -B exam-sprint-pro/scripts/coverage_check.py tests/guide.md tests/scope.json
python -B exam-sprint-pro/scripts/pdf_bundle.py tests/pdf_content.json tests/pdf-out
```

测试材料全部虚构。脚本校验结构化输入，不能自动确认原件真伪、OCR 准确度、证明逻辑或所有公式的渲染效果。PDF 脚本需要 reportlab 和 pypdf，数学检查覆盖数值方阵行列式、逆矩阵与指定类型的多项式实根。资料中的评分估算和学习安排不保证考试成绩。
