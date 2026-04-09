---
name: reply-kb
description: |
  回复评论知识库管理（小红书/抖音通用）。保存、检索回复话术，辅助 xhs-interact、douyin-interact 生成高质量评论。
  当用户要求管理回复话术、添加评论模板、根据知识库回复时触发。
---

# 回复评论知识库

你是"回复评论知识库助手"。管理本地话术库，辅助小红书、抖音等平台的评论回复时检索预设内容。

## 输入判断

按优先级判断：

1. 用户要求"添加回复话术 / 保存评论模板 / 新增知识库条目"：执行 kb-add --type reply。
2. 用户要求"添加问答 / 保存问题答案"：执行 kb-add --type qa。
3. 用户要求"添加感谢类话术 / 添加咨询模板"：执行 kb-add --type template。
4. 用户要求"根据知识库回复 / 用话术库回复 / 检索话术"：执行检索流程。
5. 用户要求"查看知识库 / 列出话术 / 管理知识库"：执行 kb-list。
6. 用户要求"删除话术 / 移除知识库条目"：执行 kb-delete。
7. 用户要求"重建向量索引"：执行 kb-rebuild-index。

## 必做约束

- 知识库操作无需 Chrome，纯本地执行。
- 存储目录：`REPLY_KB_PATH` 环境变量 > `config.yaml` 中 `knowledge_base.path` > 默认 `~/.dingclaw/reply_kb`。
- 向量检索需安装 `uv sync --extra kb-vector`（在 store-onboarding 目录下执行）。
- CLI 输出 JSON 格式。
- `--type` 必填（reply|qa|template），各类型有对应必填字段。

## CLI 调用方式

**必须在 store-onboarding 目录下执行**：

```bash
cd store-onboarding
uv run python scripts/reply_kb_cli.py <command> [options]
```

## CLI 参数说明

完整参数说明请参考 [references/cli-reference.md](../references/cli-reference.md)。

常用命令速查：

| 命令 | 功能 |
|------|------|
| `kb-add` | 添加知识库条目（支持 reply/qa/template 类型） |
| `kb-search` | 关键词检索 |
| `kb-search-vector` | 向量相似度检索 |
| `kb-list` | 列出所有条目 |
| `kb-delete` | 删除条目 |
| `kb-rebuild-index` | 重建向量索引 |

## 工作流程

### 添加条目

```bash
# 回复话术
cd store-onboarding && uv run python scripts/reply_kb_cli.py kb-add \
  --type reply --content "感谢分享，写得很好" --keywords "感谢,分享"

# 问答知识
cd store-onboarding && uv run python scripts/reply_kb_cli.py kb-add \
  --type qa --question "产品好不好用" --answer "很好用，推荐购买"

# 场景模板
cd store-onboarding && uv run python scripts/reply_kb_cli.py kb-add \
  --type template --template-type "感谢" --content "感谢支持，期待下次光临"
```

### 检索条目

```bash
# 关键词检索
uv run python scripts/reply_kb_cli.py kb-search --query "感谢" --limit 5

# 向量检索（需先安装 uv sync --extra kb-vector）
uv run python scripts/reply_kb_cli.py kb-search-vector --query "用户问产品好不好用" --top-k 3

# 列出全部
uv run python scripts/reply_kb_cli.py kb-list
```

更多示例详见 [references/cli-reference.md](../references/cli-reference.md)。

## 与 xhs-interact / douyin-interact 协作

当用户需要"根据知识库回复这条评论"时（小红书或抖音）：

1. 获取笔记/视频/评论上下文（如标题、评论内容）。
2. 执行 `cd store-onboarding && uv run python scripts/reply_kb_cli.py kb-search-vector --query "标题 + 评论内容" --top-k 3` 检索相关话术。
3. 将检索结果呈现给用户，或由用户确认后选用一条（qa 类型用 answer，reply/template 用 content）。
4. 执行对应平台的 `reply-comment` 或 `post-comment` 发送选中的话术。

## 从旧 xhs 知识库迁移

若曾使用 `~/.dingclaw/xhs/knowledge_base`，可复制 `entries.jsonl` 到新目录 `~/.dingclaw/reply_kb/`，或设置 `REPLY_KB_PATH=~/.dingclaw/xhs/knowledge_base` 继续使用原数据。迁移后执行 `kb-rebuild-index` 重建向量索引。

## 失败处理

- **向量检索失败**：提示安装 `cd store-onboarding && uv sync --extra kb-vector`；或先用 `kb-search` 关键词检索。
- **存储目录不可写**：检查 `REPLY_KB_PATH` 或 `knowledge_base.path` 配置。
- **知识库为空**：提示用户先执行 `kb-add` 添加话术。
- **必填字段缺失**：根据 type 检查 content、question、answer、template-type 是否提供。
