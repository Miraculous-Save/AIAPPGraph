# AIAPPGraph

一个用于**把手机三方应用自动化遍历结果转换为功能级知识图谱**的 Python 项目，并为后续 **图谱驱动的手机 Agent 导航** 与 **在线自主扩图** 提供可扩展基础设施。

## 项目目标

自动化脚本通常以页面为节点做 BFS 遍历：
- 从应用首页开始
- 收集所有可点击控件
- 逐个点击进入下一层页面
- 持续向下遍历

这样虽然能覆盖大量页面，但会遇到两个典型问题：
1. 深层路径中反复进入同一个页面
2. 深层路径中进入了**结构相同、功能相同，但内容不同**的页面

例如：
- 不同用户主页
- 不同笔记详情页
- 首页中多个内容卡片

本项目的目标不是保留“每次访问的页面实例”，而是把这些原始页面证据折叠为**功能节点（Function Node）**，最终构建应用的功能级知识图谱；并在此基础上支持：
- 用知识图谱为外部手机 agent 生成导航提示词
- 到达目标页面后继续探索应用
- 发现图谱未覆盖的新功能节点时，增量写回图谱

---

## 解决思路

项目内部同时保留三层核心概念：

### 1. 页面实例（PageInstance）
一次真实的自动化访问结果，包含：
- 页面截图
- `hdc shell uitest dumplayout` 导出的控件树
- 页面深度
- 页面标题/提示信息
- 页面跳转边信息

### 2. 功能节点（FunctionNode）
多个“结构与功能等价”的页面实例会折叠成一个功能节点，例如：
- `home_feed`
- `publish_entry`
- `asset_picker`
- `note_detail`
- `user_profile`

### 3. 功能边（FunctionEdge）
功能节点之间的点击关系，例如：
- 首页 `+` 按钮 → 发布页
- 发布页 `相册` → 素材选择页
- 首页 `笔记卡片` → 笔记详情页

在扩展架构中，项目还会输出：
- `NavigationPlan`：如何从当前节点到达目标节点
- `DiscoveryDecision`：当前页面是已有节点、新节点，还是待复核
- `GraphMutation`：如何把新证据或新节点写回图谱

---

## 输入数据规范

当前仓库按 **manifest 驱动** 的通用格式设计，便于你后续把自己的采集结果适配进来。

### 推荐目录结构

```text
dataset/
  manifest.json
  pages/
    <page_instance_id>.json
  layouts/
    <page_instance_id>.xml
  screenshots/
    <page_instance_id>__1.png
    <page_instance_id>__2.png
  edges/
    edges.jsonl
```

### 1. `manifest.json`
描述数据集的全局信息：
- app 名称
- app 包名
- 平台
- crawler 版本
- 屏幕宽高
- pages/layouts/screenshots/edges 的相对路径

参考：`examples/dataset_spec/manifest.example.json`

### 2. `pages/<id>.json`
描述一次页面访问：
- `page_instance_id`
- `crawl_session_id`
- `depth`
- `raw_page_hint`
- `layout_file`
- `screenshot_files`
- `metadata.title`

参考：`examples/dataset_spec/page_instance.example.json`

### 3. `layouts/<id>.xml`
保存 `hdc shell uitest dumplayout` 导出的布局树。

### 4. `edges/edges.jsonl`
一行一条跳转边，记录：
- 从哪个页面跳转
- 到哪个页面跳转
- 点击控件的文本、位置、控件类型

参考：`examples/dataset_spec/edge.example.json`

---

## 页面判定策略

本项目采用 **“结构约束 + AI 截图裁决”** 的方案。

### 结构特征
结构是基础约束，优先关注：
- 控件类型分布
- 可点击控件分布
- 树深度
- 主干布局签名
- 可交互控件签名
- 重复卡片/重复列表模式

### 文本与动作特征
额外使用：
- 页面标题词
- 可点击控件文本
- 入边动作词
- 出边动作词

### 视觉特征
项目中有两层视觉能力：

#### 1. 本地轻量视觉特征
当前实现里用基础文件哈希做轻量视觉签名，用于候选召回。
后续你可以替换成更强的感知哈希或视觉 embedding。

#### 2. AI 截图裁决接口（现已模板化）
项目已经把多模态 AI 调用位置整理成可填空模板，但**不会绑定你的真实接口**。
你后续只需要把自己的调用逻辑接入 template provider 即可。

相关文件：
- `src/aiappgraph/ai/vision_judge.py`
- `src/aiappgraph/ai/providers/base.py`
- `src/aiappgraph/ai/providers/template_multimodal.py`
- `src/aiappgraph/ai/providers/parsers.py`
- `src/aiappgraph/ai/prompts.py`

### AI 判定原则
AI 的任务不是判断“画面像不像”，而是判断：
> **两个页面是否属于同一功能页面**

提示词已经强调：
- 关注页面承担的任务
- 关注顶部/底部固定导航
- 关注核心操作按钮
- 忽略头像、昵称、内容、点赞数等动态信息
- 禁止仅因视觉相似就判定同功能

例如：
- “不同用户主页”如果结构和功能一致，可以合并
- “我的主页”和“他人主页”若按钮不同（编辑资料 vs 关注/私信），不能合并
- “发布页”和“编辑页”即使风格相近，也不能仅凭截图相似合并

---

## 已实现的 AI Adapter 模板

### 1. 统一入口
使用：
- `load_vision_client_from_config(...)`

当 `provider_name=stub` 时：
- 返回 `StubVisionJudgeClient`
- 不调用外部模型

当 `provider_name=template` 时：
- 返回 `TemplateVisionJudgeClient`
- 组装好 payload
- 等你把真实 API 请求代码填入 `send_request(...)`

### 2. 你需要填的唯一核心位置
文件：
- `src/aiappgraph/ai/providers/template_multimodal.py`

你后续主要补这一段：
- `send_request(self, payload)`

你要做的事情是：
1. 把 `payload.system_prompt` / `payload.user_prompt` / `payload.image_paths` 映射成你的真实接口请求格式
2. 调你的多模态模型 API
3. 拿到响应后返回一个 JSON-like dict
4. parser 会把它转成 `VisionJudgeResult`

### 3. 统一返回结构
AI 返回结果建议字段如下：
- `same_function`
- `confidence`
- `summary`
- `shared_function_evidence`
- `different_function_evidence`
- `risk_flags`
- `recommended_action`

你后续只要返回这些字段即可。

---

## 新增的 Prompt 体系

现在项目里不止有“页面等价判定 prompt”，还预留了三类 prompt：

### 1. 页面等价判定
- `build_equivalence_prompt(...)`

用于：
- 判断两个页面是否同一功能节点

### 2. 图谱导航 prompt
- `build_navigation_prompt(...)`

用于：
- 根据目标功能节点、当前页面和已知图谱路径
- 生成给手机 agent 的导航提示词

### 3. 扩图 prompt
- `build_graph_expansion_prompt(...)`

用于：
- 判断当前页面是否已属于已有节点
- 若不属于，则生成候选新节点/新边的扩图建议

---

## 图谱驱动的导航架构

本仓库不会直接控制手机，而是负责：
- 读取知识图谱
- 结合当前页面观测
- 生成结构化导航计划与提示词

### 关键模块
- `src/aiappgraph/navigation/contracts.py`
- `src/aiappgraph/navigation/graph_search.py`
- `src/aiappgraph/navigation/planner.py`
- `src/aiappgraph/navigation/prompting.py`

### 关键对象
- `NavigationTarget`：目标功能节点或目标描述
- `NavigationContext`：当前页面、当前节点、最近动作历史
- `NavigationDecision`：下一步建议动作
- `NavigationPlan`：从当前位置到目标位置的多步规划

### 工作方式
1. 若当前节点和目标节点都已知，则优先走图谱中的已知路径
2. 若图谱中没有可靠路径，则进入 `explore` 模式
3. 最终输出可供外部手机 agent 消费的结构化结果与 prompt

### 当前版本的导航输出增强
现在 `NavigationDecision` / `NavigationPlan` 已经不仅提供“是否探索”的粗粒度判断，还会尽量输出：
- `action_type`：例如 `tap` / `explore`
- `source_function_id` / `target_function_id`
- `step_index`：当前是路径中的第几步
- `target_text_hint`：优先复用图谱边上的控件文本，例如 `+`、`相册`
- `target_position_bucket`：控件大致位于 `top` / `middle` / `bottom`
- `candidate_control_labels`：候选控件文案列表
- `support_count`：该条功能边被观测到的次数
- `fallback_strategy`：找不到控件时的保守回退策略
- `summary`：整条导航计划的简述

也就是说，外部手机 agent 不必只消费自然语言 prompt，也可以直接消费结构化动作字段，优先按“已知边证据”执行，再在失败时退回探索模式。

---

## 在线探索与增量扩图架构

你后续的目标是：
- 手机 agent 到达目标页后继续自由探索
- 如果发现新功能，则把新节点加回图谱

为此仓库新增了扩图脚手架：
- `src/aiappgraph/exploration/contracts.py`
- `src/aiappgraph/exploration/frontier.py`
- `src/aiappgraph/exploration/discovery.py`
- `src/aiappgraph/graph/mutate.py`

### 关键对象
- `ObservedPageSnapshot`：当前页面观测快照
- `ExplorationFrontier`：当前页可探索动作集合
- `DiscoveryDecision`：已有节点 / 新节点 / 待复核
- `GraphMutation`：如何把结果写回图谱

### 推荐流程
1. 手机 agent 回传当前截图、布局树、历史动作
2. 系统尝试匹配已有功能节点
3. 若无法高置信匹配，则触发扩图 prompt
4. 输出候选新节点 / 新边建议
5. 转成 `GraphMutation`
6. 写回 `FunctionGraphModel`

### 重要约束
为了避免图谱越长越碎：
- 如果只是已有节点的新实例，不新增节点
- 只有页面任务、核心控件、主要路径明显不同，才建议新建节点

---

## 安装

建议使用 Python 3.11+。

```bash
pip install -e .
```

安装开发依赖：

```bash
pip install -e .[dev]
```

---

## CLI 用法

### 1. 校验数据集

```bash
python -m aiappgraph.cli.main validate-dataset --dataset ./dataset
```

### 2. 运行完整流水线

```bash
python -m aiappgraph.cli.main run-pipeline --dataset ./dataset --out ./artifacts
```

### 3. 启用 AI 模板 provider

```bash
python -m aiappgraph.cli.main run-pipeline \
  --dataset ./dataset \
  --out ./artifacts \
  --use-ai-vision \
  --vision-provider template \
  --vision-model your-model-name
```

> 注意：如果你还没填 `send_request(...)`，会明确报错提示你在模板位置注入真实 API 调用。

### 4. 查看聚类结果

```bash
python -m aiappgraph.cli.main inspect-clusters --artifacts ./artifacts
```

### 5. 导出图谱

```bash
python -m aiappgraph.cli.main export-graph --dataset ./dataset --out ./artifacts
```

---

## 输出结果说明

运行后会在输出目录生成：
- `page_features.jsonl`：每个页面的结构/文本/动作特征
- `pair_scores.jsonl`：候选页面两两相似度结果
- `function_clusters.json`：页面聚类结果
- `review_candidates.jsonl`：建议人工复核的候选对
- `function_graph.json`：功能图 JSON
- `function_graph.graphml`：可导入图工具的 GraphML
- `stats.json`：统计信息

后续如果你接入导航与在线扩图，这些输出还可以作为：
- 导航 planner 的初始功能图
- 新节点发现时的写回目标

---

## 小红书示例理解

你描述的目标图谱可以理解成：
- 首页
  - 底部 `+` 按钮 → 发布页
  - 笔记卡片 → 笔记详情页
- 发布页
  - `相册/拍摄` → 素材选择页
  - `下一步编辑` → 编辑页

如果深层再次进入“结构完全一致、功能完全一致”的页面，例如：
- 不同用户主页
- 不同内容的同类详情页

则应折叠到浅层已存在的功能节点下，而不是继续扩张页面树。

后续如果你要“从首页导航到发布页”，系统应先在图谱中查：
- `home_feed -> publish_entry`

然后把这条已知路径转成手机 agent 可执行的提示词，而不是让模型盲猜。

---

## 当前实现范围

当前仓库已经完成这些基础能力：
- Python 项目骨架
- 数据集输入契约
- HarmonyOS dump 布局解析
- 页面结构/动作/视觉特征抽取
- 候选召回
- 页面等价打分
- AI adapter 模板
- 功能节点聚类
- 功能图导出
- 图谱导航脚手架
- 在线扩图脚手架
- 示例数据规范文件
- 基础测试

当前版本仍偏向**可扩展基础设施**，下一步最适合继续做的是：
1. 把真实 crawler 数据适配到当前 manifest 格式
2. 在 `TemplateMultimodalClient.send_request(...)` 中接入你的真实多模态接口
3. 增强导航 planner，把“已知边”映射到更精细的控件选择建议
4. 增强 discovery 逻辑，减少误建新节点
5. 引入人工复核界面或标注结果回灌机制

---

## 测试

运行：

```bash
pytest
```

建议重点关注：
- AI adapter 是否能正确装配
- navigation planner 是否优先走已知路径
- discovery 是否能区分“已有节点新证据”和“新功能节点”

---

## 本仓库与外部手机 Agent 的职责边界

### 本仓库负责
- 页面理解与功能抽象
- 知识图谱构建
- 图谱驱动导航规划
- AI prompt 生成
- 新节点发现与图谱增量写回抽象

### 外部手机 agent 负责
- 真实设备操作
- 查找控件并执行 tap / swipe / input / back
- 回传截图、布局树、当前动作历史

也就是说：
> **AIAPPGraph 负责“怎么想、怎么规划、怎么更新图谱”，手机 agent 负责“怎么点、怎么滑、怎么回传观测”。**

---

## 说明

当前仓库已经从“离线图谱构建”进化到“可接 AI、多阶段导航、可扩图”的基础架构版本。

你现在最关键的下一步，一般会是：
1. 把真实 API 调用补进 `TemplateMultimodalClient.send_request(...)`
2. 把你的手机 agent 输出对接到 `ObservedPageSnapshot` / `NavigationContext`
3. 用真实应用数据开始验证“图谱导航 + 在线扩图”闭环
