# 本仓库的规则

这里是 Marketing Engineer（营销工程师 13 步课程），一个中文 Agent Skill，放在 `skills/marketing-engineer/`。用户安装时只会拿到这个文件夹，所以关键规则要写进 `SKILL.md`，不能只写在这里。

## 硬规矩

- 不编数字，不编客户。没有数据写“未知”，没有原话不写引语；引语和统计都要有出处。
- agent 只建议，人来保存。产品资料的改动先给用户看，点头后才写入。进度文件例外，可以直接更新并告知用户。
- 不自动回复、不自动发布、不自动花钱。只交草稿；广告以暂停状态上传。
- AI 生成的人物按平台要求标注。不写虚构客户证言。

## 用户数据放哪

放在用户自己的项目里，**永远不进这个仓库**：

- 进度：`.agents/marketing/progress.md`
- 产品资料：`.agents/marketing/<产品>/`，包含 `start-here.md`、`customers.md`、`offers.md`、`voice.md`、`opinions.md`、`failed.md`、`ideas.md`

## 文件约定

- `SKILL.md` 不超过 200 行，课程细节放 `references/`。
- frontmatter 的 `name` 与文件夹同名；`description` 说明做什么、什么时候用，带中英文触发语，最多 1024 字符。
- 固定产出是用户项目里的 `.agents/marketing/progress.md`；每一步都有看得见的过关标准，打开文件就能判断。
- `evals/evals.json` 的每个用例有 `id`、`prompt`、`expected_output`、`assertions`、`files`。
- 全部用简体中文，直白，不堆术语。改编的内容注明来源，不照抄原文。

## 提交前

```bash
python3 scripts/validate.py
```
