---
theme: default
title: StudyPilot Project Defense
lang: zh-CN
transition: slide-left
class: text-center
---

# StudyPilot

## Capability & Time Planning Agent

<div class="mt-8 text-xl">
让每一次时间投入，都能积累成长的证据
</div>

<div class="mt-16 text-base opacity-60">
软件新技术创新实践 · 项目答辩
</div>

<!--
五位团队成员及分工：最后统一补充。
-->

---
layout: default
---

# Presentation Outline

答辩目录

<div class="outline-grid">

<section class="outline-card blue">
<h2>01 · 产品设计</h2>
<p>1.1 使命、目标用户与差异化</p>
<p>1.2 产品定义与用户故事</p>
<p>1.3 设计原则与用户体验</p>
</section>

<section class="outline-card teal">
<h2>02 · 工程实现与协作</h2>
<p>2.1 技术选型与版本</p>
<p>2.2 仓库协作与团队贡献</p>
<p>2.3 工程问题与系统架构</p>
</section>

<section class="outline-card purple">
<h2>03 · 智能体技术设计</h2>
<p>3.1 任务编排与工具调用</p>
<p>3.2 记忆、护栏与知识协作</p>
<p>3.3 模型配置与联调验证</p>
</section>

<section class="outline-card orange">
<h2>04 · 数据与交互设计</h2>
<p>4.1 数据库结构</p>
<p>4.2 核心业务接口</p>
<p>4.3 前端设计</p>
</section>

<section class="outline-card blue">
<h2>05 · 质量与代码统计</h2>
<p>5.1 质量控制与检查证据</p>
<p>5.2 代码规模与统计结果</p>
</section>

<section class="outline-card teal">
<h2>06 · 演示与交流</h2>
<p>6.1 功能演示</p>
<p>6.2 参考文献</p>
<p>6.3 总结与问答</p>
</section>

</div>

<style scoped>
.outline-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-top: 18px;
}
.outline-card {
  border-radius: 14px;
  padding: 16px;
}
.outline-card h2 {
  font-size: 19px;
  font-weight: 700;
  line-height: 1.4;
  margin: 0 0 10px;
}
.outline-card p {
  font-size: 15px;
  line-height: 1.6;
  margin: 5px 0;
}
.blue { background: #eff6ff; }
.teal { background: #f0fdfa; }
.purple { background: #faf5ff; }
.orange { background: #fff7ed; }
</style>


---
layout: default
---

# 1.1 Mission, Slogan & Target Users

产品使命、口号与目标用户

<div class="mt-8 grid grid-cols-2 gap-8">

<div class="rounded-xl bg-blue-50 p-6">

### 产品使命

帮助本科生把学习与科研目标转化为可执行的计划，并通过行为与成果记录成长。

### 产品口号

让每一次时间投入，都能积累成长的证据。

</div>

<div class="rounded-xl bg-teal-50 p-6">

### 目标用户

需要兼顾课程、科研与竞赛的本科生。

### 典型需求

- 任务多，需要明确优先级
- 日程满，需要安排可执行的计划
- 希望依据成果与复盘了解能力变化

</div>

</div>

<!--
对应老师要求：1.1.1 使命、1.1.2 口号、1.1.3 目标用户。
讲解建议：约25秒。
用户获取策略、团队优势与差异化在后续页面说明。
-->

---
layout: default
---

<div class="team-page">

<header>
<h1>1.1 User Acquisition & Team Strengths</h1>
<p>用户获取策略与团队职责</p>
</header>

<section class="acquisition">
<h2>用户获取策略（计划）</h2>
<ul>
<li><strong>首批试用：</strong>邀请身边有课程、科研或竞赛规划需求的同学体验。</li>
<li><strong>场景推广：</strong>通过班级、实验室与竞赛小组分享使用案例。</li>
<li><strong>反馈迭代：</strong>收集计划采纳情况与使用困难，改进核心流程。</li>
</ul>
</section>

<section class="team-section">
<h2>团队职责</h2>

<table class="roles-table">
<colgroup>
<col style="width:5%">
<col style="width:11%">
<col style="width:20%">
<col style="width:33%">
<col style="width:31%">
</colgroup>

<thead>
<tr>
<th>序号</th>
<th>成员</th>
<th>角色</th>
<th>主要职责</th>
<th>主要产出</th>
</tr>
</thead>

<tbody>
<tr>
<td>1</td>
<td>郭赵仁欣</td>
<td>产品负责人</td>
<td>愿景、需求优先级、里程碑与沟通</td>
<td>需求文档、路线图</td>
</tr>

<tr>
<td>2</td>
<td>王子欣</td>
<td>AI 与数据负责人</td>
<td>对话策略、任务分类、能力评估</td>
<td>模型方案、评测集、指标规则</td>
</tr>

<tr>
<td>3</td>
<td>戈冬妮</td>
<td>后端负责人</td>
<td>任务、日程、能力数据与接口</td>
<td>服务端代码、数据模型、接口文档</td>
</tr>

<tr>
<td>4</td>
<td>郑佳贝</td>
<td>前端与体验负责人</td>
<td>交互、可视化与前端实现</td>
<td>设计稿、前端代码、组件规范</td>
</tr>

<tr>
<td>5</td>
<td>赵思睿</td>
<td>测试与运营负责人</td>
<td>测试、用户招募、反馈与发布</td>
<td>测试报告、用户指南、运营复盘</td>
</tr>
</tbody>
</table>

</section>
</div>

<style scoped>
.team-page {
  position: absolute;
  inset: 24px 30px;
  display: grid;
  grid-template-rows: 58px 124px minmax(0, 1fr);
  gap: 10px;
}

.team-page header h1 {
  margin: 0;
  font-size: 30px;
  line-height: 1.2;
}

.team-page header p {
  margin: 5px 0 0;
  font-size: 15px;
  color: #888;
}

.acquisition {
  padding: 10px 18px;
  border-radius: 12px;
  background: #eff6ff;
}

.acquisition h2,
.team-section h2 {
  margin: 0 0 6px;
  font-size: 18px;
  line-height: 1.3;
  font-weight: 700;
}

.acquisition ul {
  margin: 0;
  padding-left: 20px;
  list-style-type: square;
}

.acquisition li {
  margin: 2px 0;
  font-size: 14px;
  line-height: 1.5;
}

.team-section {
  min-height: 0;
}

.roles-table {
  width: 100%;
  margin: 0;
  border-collapse: collapse;
  table-layout: fixed;
  font-size: 12.5px;
  line-height: 1.4;
}

.roles-table th,
.roles-table td {
  padding: 9px 7px;
  border: 1px solid #d1d5db;
  vertical-align: middle;
  overflow-wrap: anywhere;
}

.roles-table th {
  font-size: 14px;
  font-weight: 700;
  text-align: center;
  background: #fff;
}

.roles-table td:nth-child(1),
.roles-table td:nth-child(2) {
  text-align: center;
}

.roles-table tbody tr:nth-child(even) {
  background: #f5f7f9;
}
</style>

<!--
用户获取策略为计划，不代表已完成推广或用户招募。
表格展示团队职责分工及对应产出。
-->

---
layout: default
---

# 1.1 Product Differentiation

差异化设计：将时间规划与能力证据关联

<div class="mt-8 text-lg">

| 比较维度 | 单独使用待办清单或日历 | StudyPilot 的设计 |
| --- | --- | --- |
| 任务组织 | 记录事项、截止日期与日程 | 结合四象限与固定、弹性任务组织计划 |
| 目标执行 | 用户自行拆解并安排任务 | 根据目标与约束生成候选行动，供用户确认 |
| 成长记录 | 记录完成状态与投入时间 | 关联成果、复盘与能力证据 |
| 后续建议 | 用户自行回顾并调整 | 结合当前任务与已接受证据生成建议 |

</div>

<div class="mt-8 rounded-xl bg-blue-50 p-5 text-xl">
核心设计：计划执行 → 行为与成果证据 → 成长反馈 → 下一轮建议
</div>

<!--
对应老师要求：1.1.6 如何做到差异化。
此表比较独立清单/日历的使用方式与本项目设计，
不代表所有现有产品都缺少相关功能，也不构成效果评测。
-->

---
layout: default
---

# 1.2 Product Definition

产品定义与解决方案

<div class="mt-6 rounded-xl bg-blue-50 p-6 text-xl leading-relaxed">

对于需要兼顾课程、科研与竞赛的本科生，StudyPilot 是一个能力与时间规划 Web 智能体应用，帮助用户拆解目标、安排任务，并整理成长证据。

</div>

<div class="mt-6 grid grid-cols-2 gap-8">

<div>

### 解决的问题

- 目标抽象，缺少近期可执行的行动
- 任务安排与已有日程脱节
- 完成记录与能力反馈缺少关联

</div>

<div>

### 解决方案

- 通过网页统一管理目标、任务与日程
- 生成候选方案，由用户核对并采纳
- 将成果与复盘整理为待确认的能力证据

</div>

</div>

<div class="mt-6 text-lg text-gray-600">
差异化定位：在任务与日程管理基础上，关联执行证据与后续成长建议。
</div>

<!--
对应老师要求：1.2 产品定义、1.2.1 解决的问题、1.2.3 解决方案。
候选方案与能力证据均强调用户核对，避免将模型输出直接作为事实。
-->

---
layout: default
---

# 1.2 User Stories

用户故事：谁在什么场景下，获得什么价值

<div class="mt-8 text-lg">

| 用户 | 想完成的活动 | 希望获得的价值 |
| --- | --- | --- |
| 兼顾课程与科研的学生 | 根据课表和截止日期安排本周任务 | 减少时间冲突，明确每天先做什么 |
| 准备参加竞赛的学生 | 将备赛目标拆成近期可执行的行动 | 明确下一步，减少无从下手的情况 |
| 希望提升科研能力的学生 | 整理实验成果与阶段复盘 | 有依据地了解进步与不足，调整后续学习方向 |

</div>

<div class="mt-8 rounded-xl bg-blue-50 p-5 text-xl">
共同诉求：知道下一步做什么、何时做，以及做完后积累了什么。
</div>

<!--
对应老师要求：1.2.2 对客户的价值。
使用用户、活动、价值描述需求，不使用技术实现语言。
这些是产品设计中的用户故事，不代表已验证的用户反馈。
讲解建议：约20秒，重点讲一个故事，其余简要带过。
-->

---
layout: default
---

# 1.2 Product Design Principles

产品设计原则及其在 StudyPilot 中的应用

<div class="mt-6 text-lg">

| 原则 | 具体设计 |
| --- | --- |
| 需求原则 | 围绕学生的目标拆解、时间安排与成长反馈组织功能 |
| 系统原则 | 将目标、任务、日程、证据与后续建议关联起来 |
| 简化原则 | 通过统一工作台查看日程、任务与四象限优先级 |
| 审核原则 | 模型生成候选内容，由用户核对后采纳 |
| 定量原则 | 记录完成情况与时间投入；能力判断结合证据及置信度 |

</div>

<div class="mt-6 rounded-xl bg-blue-50 p-5 text-lg">
设计取舍：保留用户的修改与确认权，避免把模型建议直接当作事实。
</div>

<!--
对应老师要求：第2项，产品设计应用的原则。
本页是对项目设计的归纳，不宣称这些原则已经通过用户实验验证。
定量记录帮助解释反馈，不代表能力分数是客观定论。
讲解建议：约20秒，重点说明系统原则与审核原则。
-->

---
layout: default
---

# 1.3 User Experience Design

用户体验设计：看得清、能调整、有依据

<div class="mt-6 grid grid-cols-2 gap-6">

<div class="rounded-xl bg-blue-50 p-5">

### 信息清晰

每日计划区分固定日程与弹性任务，四象限呈现优先级，帮助用户理解“何时做”和“先做什么”。

</div>

<div class="rounded-xl bg-teal-50 p-5">

### 操作可控

生成的方案先作为候选展示，用户核对、修改并采纳后，才成为正式任务。

</div>

<div class="rounded-xl bg-orange-50 p-5">

### 建议有依据

展示建议理由与检索来源；未联网或使用离线规则时，明确说明当前限制。

</div>

<div class="rounded-xl bg-purple-50 p-5">

### 记录可追溯

保留历史方案与证据状态，区分待确认材料和已接受证据，方便后续查看与复用。

</div>

</div>

<!--
对应老师要求：3.1 用户体验设计考虑的因素。
讲解建议：约20秒，重点说明候选方案确认和来源提示。
后续结合实际界面截图展示这些设计。
-->

---
layout: default
---

# 2.1 Technology Stack

技术选型与版本

<div class="mt-2 text-sm">

| 层次 | 技术与版本 | 用途与选型考虑 |
| --- | --- | --- |
| 前端 | JavaScript、React 19.3.1、Vite 6.4.6 | 页面交互与资源构建，支持逐步组件化 |
| 后端 | Python 3.12.16、FastAPI 0.162.7 | 提供业务 API，衔接 Python 智能体生态 |
| 智能体 | LangGraph 1.2.22 | 使用状态图组织任务路由与处理流程 |
| 模型接入 | langchain-openai 1.8.0 | 模型接入、工具绑定与结构化输出 |
| 数据存储 | PostgreSQL 16.15、SQLAlchemy 2.1.8 | 关系数据存储与持久化访问 |
| 部署工具 | Docker CLI 29.9.2、Compose 5.6.1 | 分阶段构建与服务编排 |
| 开发工具 | Visual Studio Code 1.96.4 | 代码编辑与调试；版本依据安装包文件名 |

</div>

<div class="mt-2 rounded-xl bg-blue-50 p-3 text-sm">
后端与数据库版本来自本机容器查询；前端版本来自本地锁定文件。详细说明已补入 README。
</div>

<!--
对应老师要求：3.2 技术、版本与选型原因。
本机环境查询日期：2026-11-21。
React 与 Vite 为本地 package-lock.json 锁定版本。
前端当前由 React 外层与工作台脚本共同运行。
-->

---
layout: default
---

# 2.2 Team Contributions

五人贡献记录与提交统计

<div class="mt-3 flex justify-center">
<img
  src="/images/team%20contributions.png"
  alt="GitHub 五位成员提交统计"
  class="w-full h-80 object-contain"
/>
</div>

<div class="mt-3 text-sm text-gray-600">
来源：GitHub Contributors。提交次数用于展示协作记录，不直接等同于工作量或贡献质量。
</div>

[https://github.com/xddb4/agent-practice-demo](https://github.com/xddb4/agent-practice-demo)

<!--
对应老师要求：3.3 每个人提交次数截图。
最终图表注明统计分支、时间范围与统计方式。
提交次数作为协作记录展示，不单独等同于工作量或贡献质量。
-->

---
layout: default
---

# 2.3 Engineering Challenges & Solutions

项目生命周期中的主要问题与解决方法

<div class="mt-6 text-base">

| 问题类别 | 问题名称 | 发生原因 | 解决办法 |
| --- | --- | --- | --- |
| 测试与集成 | SVG 素材校验误报 | Windows / Linux 换行字节不同，原始摘要不一致 | 统一 SVG 换行后校验；增加回归测试 |
| 接口与模型输出 | 多任务方案调整失败 | 16 项方案超过旧接口 12 项调整上限 | 调整容量；完善 Schema 校验与错误提示 |
| 智能体规划 | 任务拆分与时间可行性 | 候选任务需核对材料、依赖与时间预算 | 增加一次语义审查、试排及必要的范围修订 |

</div>

<div class="mt-6 rounded-xl bg-blue-50 p-4 text-base">
验证记录：跨系统前端检查已记录通过；任务拆分审查已有离线案例，真实效果仍待对比验证。
</div>

<!--
来源：
docs/software/FRONTEND_CI_FIX.md
docs/software/AGENT_ERRORS.md
docs/algorithm/TASK_DECOMPOSITION_TRIAL.md

以上为仓库文档记录，不代表本次重新执行了测试。
前端 CI 修复文档中的远程运行结果仍标注待确认。
-->
---
layout: default
---

# 2.3 System Architecture

系统架构：业务服务连接界面、智能体与数据存储

<div class="grid grid-cols-[3fr_2fr] gap-6 mt-3">
<div>

```mermaid {scale: 0.75}
flowchart BT
    DB[("PostgreSQL")]
    DATA["数据访问层"]
    SERVICE["业务服务层"]
    API["FastAPI 接口层"]
    UI["前端工作台"]
    AGENT["LangGraph 智能体"]
    MODEL["模型服务"]
    TOOLS["画像与检索工具"]

    DB --- DATA
    DATA --- SERVICE
    SERVICE --- API
    API --- UI
    SERVICE --- AGENT
    AGENT --- MODEL
    AGENT --- TOOLS
```

</div>
<div class="text-base">

<div class="rounded-xl bg-blue-50 p-4">
<div class="text-xl font-bold mb-2">界面与接口</div>
React 外层与 JavaScript 工作台提供交互；FastAPI 处理请求与身份校验。
</div>

<div class="mt-3 rounded-xl bg-teal-50 p-4">
<div class="text-xl font-bold mb-2">业务与智能体</div>
业务服务管理任务、日程与证据；智能体负责解析和生成候选方案。
</div>

<div class="mt-3 rounded-xl bg-orange-50 p-4">
<div class="text-xl font-bold mb-2">数据与保存</div>
SQLAlchemy 访问 PostgreSQL；候选内容经校验和用户确认后应用。
</div>

</div></div>

<!--
对应老师要求：3.5.1 系统架构图。
连线表示模块关联，不表示调用时序。
图中为逻辑分层，不代表每层独立部署。
-->
---
layout: default
---

# Agent Implementation Overview

智能体核心组成与代码位置

<div class="agent-overview">

| 组成 | 主要代码位置 | 当前实现 |
| --- | --- | --- |
| **任务编排** | 智能体：`workflows/pilot.py`<br>`workflows/generation_planning.py` | LangGraph 路由与候选生成；结合目标和任务负担审查，按预算、空档及依赖试排。 |
| **工具调用** | 智能体：`tools/profile.py`<br>`tools/research.py` | 提供用户上下文与按需联网搜索；附件提取和片段检索由后端处理。 |
| **记忆** | 后端：`dialogue_history.py`<br>`long_term_memory.py`、`context.py` | 组织当前上下文、方案内摘要与跨方案记忆；每轮读取实时任务状态。 |
| **护栏** | 后端：`ai_safety.py`<br>`material_privacy.py` | 检查输入、上下文与输出；对提取正文中的部分联系方式脱敏，阻止并定位已识别风险。 |
| **专业知识与资料库** | 智能体：`skills/`<br>后端：`material_documents.py`、`material_retrieval.py` | 领域 Skill 提供方法指导；用户私有资料分段保存，按问题检索相关片段。 |

</div>

<div class="mt-3 text-xs text-gray-500 leading-relaxed">
智能体路径前缀：code/core_engine/ai/<br>
后端路径前缀：code/backend/app/services/
</div>

<style scoped>
.agent-overview {
  margin-top: 18px;
}
.agent-overview table {
  width: 100%;
  table-layout: fixed;
  font-size: 14px;
  line-height: 1.55;
}
.agent-overview th,
.agent-overview td {
  padding: 10px 8px;
  vertical-align: top;
  overflow-wrap: anywhere;
}
.agent-overview th:nth-child(1) {
  width: 17%;
}
.agent-overview th:nth-child(2) {
  width: 38%;
}
.agent-overview th:nth-child(3) {
  width: 45%;
}
.agent-overview code {
  font-size: 12px;
}
</style>
---
layout: default
---

<div style="position:absolute;inset:26px 32px;">

<h1 style="margin:0;font-size:30px;line-height:1.2;">3.1 Agent Task Orchestration</h1>
<p style="margin:4px 0 8px;font-size:15px;line-height:1.5;color:#888;">智能体任务编排：总体路由与推荐处理流程</p>

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 340" style="display:block;width:100%;height:340px;" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">
<defs><marker id="task31-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 Z" fill="#666"/></marker></defs>
<text x="145" y="17" text-anchor="middle" fill="#555" font-size="15" font-weight="600"><tspan x="145" dy="0">任务路由</tspan></text>
<text x="450" y="17" text-anchor="middle" fill="#555" font-size="15" font-weight="600"><tspan x="450" dy="0">推荐流程①：候选生成</tspan></text>
<text x="755" y="17" text-anchor="middle" fill="#555" font-size="15" font-weight="600"><tspan x="755" dy="0">推荐流程②：审查与试排</tspan></text>
<rect x="95" y="36" width="100" height="32" rx="0" fill="#f0eaff" stroke="#a78bfa" />
<text x="145" y="57" text-anchor="middle" fill="#333" font-size="14" font-weight="400"><tspan x="145" dy="0">用户输入</tspan></text>
<polygon points="145,84 198,118 145,152 92,118" fill="#f0eaff" stroke="#a78bfa"/>
<text x="145" y="123" text-anchor="middle" fill="#333" font-size="14" font-weight="400"><tspan x="145" dy="0">任务路由</tspan></text>
<path d="M145 68 V84" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<rect x="8" y="183" width="80" height="44" rx="0" fill="#f0eaff" stroke="#a78bfa" />
<text x="48" y="201" text-anchor="middle" fill="#333" font-size="13" font-weight="400"><tspan x="48" dy="0">日程任务</tspan><tspan x="48" dy="19">解析</tspan></text>
<rect x="105" y="183" width="80" height="44" rx="0" fill="#f0eaff" stroke="#a78bfa" />
<text x="145" y="201" text-anchor="middle" fill="#333" font-size="13" font-weight="400"><tspan x="145" dy="0">候选证据</tspan><tspan x="145" dy="19">提取</tspan></text>
<rect x="202" y="183" width="80" height="44" rx="0" fill="#f0eaff" stroke="#a78bfa" />
<text x="242" y="201" text-anchor="middle" fill="#333" font-size="13" font-weight="400"><tspan x="242" dy="0">方案推荐</tspan><tspan x="242" dy="19">生成</tspan></text>
<path d="M145 152 V166 H48 V183" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<path d="M145 152 V183" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<path d="M145 152 V166 H242 V183" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<rect x="75" y="279" width="140" height="34" rx="0" fill="#f0eaff" stroke="#a78bfa" />
<text x="145" y="301" text-anchor="middle" fill="#333" font-size="14" font-weight="400"><tspan x="145" dy="0">候选结果与核对</tspan></text>
<path d="M48 227 V254 H145 V279" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<path d="M145 227 V279" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<path d="M242 227 V254 H145 V279" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<rect x="345" y="36" width="210" height="44" rx="8" fill="#e8f3ff" stroke="#cbd5e1" />
<text x="450" y="54" text-anchor="middle" fill="#245493" font-size="14" font-weight="400"><tspan x="450" dy="0">读取本轮目标</tspan><tspan x="450" dy="19">与用户上下文</tspan></text>
<rect x="345" y="99" width="210" height="44" rx="8" fill="#e8f3ff" stroke="#cbd5e1" />
<text x="450" y="117" text-anchor="middle" fill="#245493" font-size="14" font-weight="400"><tspan x="450" dy="0">计算时间预算</tspan><tspan x="450" dy="19">与已有任务占用</tspan></text>
<rect x="345" y="162" width="210" height="54" rx="8" fill="#e8f3ff" stroke="#cbd5e1" />
<text x="450" y="183" text-anchor="middle" fill="#245493" font-size="13" font-weight="400"><tspan x="450" dy="0">模型生成候选</tspan><tspan x="450" dy="19">按需调用 profile、联网搜索</tspan></text>
<rect x="345" y="237" width="210" height="46" rx="8" fill="#e8f3ff" stroke="#cbd5e1" />
<text x="450" y="256" text-anchor="middle" fill="#245493" font-size="14" font-weight="400"><tspan x="450" dy="0">结构化校验</tspan><tspan x="450" dy="19">失败时最多修复一次</tspan></text>
<path d="M450 80 V99" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<path d="M450 143 V162" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<path d="M450 216 V237" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<text x="450" y="314" text-anchor="middle" fill="#777" font-size="12" font-weight="400"><tspan x="450" dy="0">校验通过后进入右侧流程② →</tspan></text>
<rect x="650" y="36" width="210" height="38" rx="8" fill="#e8f3ff" stroke="#cbd5e1" />
<text x="755" y="51" text-anchor="middle" fill="#245493" font-size="13" font-weight="400"><tspan x="755" dy="0">检查任务粒度</tspan><tspan x="755" dy="19">材料与依赖</tspan></text>
<rect x="650" y="89" width="210" height="38" rx="8" fill="#e8f3ff" stroke="#cbd5e1" />
<text x="755" y="104" text-anchor="middle" fill="#245493" font-size="13" font-weight="400"><tspan x="755" dy="0">按预算、空档</tspan><tspan x="755" dy="19">及依赖顺序试排</tspan></text>
<rect x="650" y="142" width="210" height="48" rx="8" fill="#f5f9ff" stroke="#b8cde5" stroke-dasharray="4 3"/>
<text x="755" y="161" text-anchor="middle" fill="#245493" font-size="13" font-weight="400"><tspan x="755" dy="0">存在未排下任务</tspan><tspan x="755" dy="19">且仍有可用预算？</tspan></text>
<rect x="650" y="222" width="210" height="42" rx="8" fill="#e8f3ff" stroke="#cbd5e1" />
<text x="755" y="239" text-anchor="middle" fill="#245493" font-size="13" font-weight="400"><tspan x="755" dy="0">调整一次任务范围</tspan><tspan x="755" dy="19">重新试排</tspan></text>
<rect x="650" y="286" width="210" height="32" rx="8" fill="#e8f3ff" stroke="#cbd5e1" />
<text x="755" y="307" text-anchor="middle" fill="#245493" font-size="13" font-weight="400"><tspan x="755" dy="0">返回候选与排期说明</tspan></text>
<path d="M755 74 V89" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<path d="M755 127 V142" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<path d="M755 190 V222" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<text x="769" y="211" text-anchor="middle" fill="#555" font-size="12" font-weight="400"><tspan x="769" dy="0">是</tspan></text>
<path d="M860 166 H883 V302 H860" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
<text x="882" y="235" text-anchor="middle" fill="#555" font-size="12" font-weight="400"><tspan x="882" dy="0">否</tspan></text>
<path d="M755 264 V286" fill="none" stroke="#666" stroke-width="1.3" marker-end="url(#task31-arrow)"/>
</svg>

<div style="margin-top:6px;padding-top:6px;border-top:1px solid #e5e7eb;font-size:13px;line-height:1.5;">
<p style="margin:2px 0;"><strong>编排方式：</strong>LangGraph 状态图组织流程；支持指定类型，自动模式按关键词分流。</p>
<p style="margin:2px 0;"><strong>职责边界：</strong>模型生成候选；业务逻辑执行排程检查，并在用户确认后应用与保存。</p>
</div>

</div>

<!--
本页使用固定 SVG 画布绘制流程，避免 Mermaid 原始尺寸撑开排版。
任务路由：code/core_engine/ai/workflows/pilot.py
候选生成和结构校验：code/core_engine/ai/workflows/candidate_generation.py、generation_output.py
审查与试排：code/core_engine/ai/workflows/task_review.py、generation_planning.py
排期：code/backend/app/services/scheduling_engine.py
范围调整可行时采用新方案，否则保留首次试排结果并说明限制。
-->
<style scoped>
svg text {
  font-size: 14px !important;
  font-family: "Microsoft YaHei", sans-serif !important;
  letter-spacing: 0 !important;
  word-spacing: 0 !important;
}

svg tspan {
  font-size: inherit !important;
}
</style>

---
layout: default
---

# 3.1 Tool Calling Design

工具调用：获取用户信息与外部资料

<div class="flex justify-center">

```mermaid {scale: 1}
flowchart LR
    MODEL["模型提出工具调用"] --> EXEC["程序执行已注册工具"]
    EXEC --> PROFILE["用户画像读取"]
    EXEC --> SEARCH["研究检索"]
    PROFILE --> RETURN["工具结果回传"]
    SEARCH --> RETURN
    RETURN --> MODEL
```

</div>

<div class="grid grid-cols-2 gap-6 mt-4">

<div class="rounded-xl bg-blue-50 p-5">
<div class="text-2xl font-bold mb-2">工具分工</div>
<div class="text-lg leading-relaxed">
画像工具提供当前用户上下文；检索工具获取外部资料，保留来源与检索状态。
</div>
</div>

<div class="rounded-xl bg-teal-50 p-5">
<div class="text-2xl font-bold mb-2">调用边界</div>
<div class="text-lg leading-relaxed">
推荐入口的工具循环最多 5 轮；达到上限后要求模型根据已有结果生成候选，并说明未核实信息。
</div>
</div>

</div>

<!--
主要代码：
code/core_engine/ai/tools/profile.py
code/core_engine/ai/tools/research.py
code/core_engine/ai/workflows/generation_output.py

5 轮指推荐入口的模型工具交互轮次，不是最多调用 5 次单独工具。
-->

---
layout: default
---

# 3.2 Agent Memory Design

记忆设计：动态历史、滚动摘要与跨方案记忆

<div class="grid grid-cols-3 gap-5 mt-6">

<div class="rounded-xl bg-blue-50 p-5">
<div class="text-xl font-bold mb-3">动态历史上下文</div>
<div class="text-lg leading-relaxed">
组合近期消息、早期目标、最新纠正与相关原话。完整聊天仍保存在数据库，不固定只取最后几条。
</div>
</div>

<div class="rounded-xl bg-teal-50 p-5">
<div class="text-xl font-bold mb-3">方案内记忆</div>
<div class="text-lg leading-relaxed">
动态选择关键历史，并由模型按需更新滚动摘要，延续目标、约束与进度。
</div>
</div>

<div class="rounded-xl bg-orange-50 p-5">
<div class="text-xl font-bold mb-3">跨方案个人记忆</div>
<div class="text-lg leading-relaxed">
从用户本轮明确自述提取学习背景与偏好，支持同主题更新、临时条件到期、查看与遗忘。
</div>
</div>

</div>

<div class="mt-5 rounded-xl bg-purple-50 p-4 text-base">
历史部分默认 9000 字符，摘要最多 1800 字符；账号最多 12 条有效个人记忆。当前请求与实时任务状态优先。
</div>

<!--
核心代码：
code/backend/app/services/dialogue_history.py
code/backend/app/services/long_term_memory.py
code/backend/app/services/context.py

9000字符只针对历史部分，不是整个模型请求或Token窗口。
个人记忆更新需引用当前用户原话；附件不作为写入来源。
遗忘停止后续使用相关记忆，不等于删除原始聊天、文件与正式任务。
真实模型的提取和摘要质量仍需验收。
-->

---
layout: default
---

# 3.2 Guardrails & Human Confirmation

护栏设计：隐私、输出、来源与写入控制

<div class="grid grid-cols-2 gap-6 mt-6">

<div class="rounded-xl bg-blue-50 p-5">
<div class="text-xl font-bold mb-3">输入与附件隐私</div>
<div class="text-base leading-relaxed">
检查输入、上下文与模型输出；对提取正文中的邮箱和常见大陆手机号脱敏，其他命中拒绝规则的内容停止处理。
</div>
</div>

<div class="rounded-xl bg-teal-50 p-5">
<div class="text-xl font-bold mb-3">结构与引用校验</div>
<div class="text-base leading-relaxed">
Schema 校验字段与类型，拒绝不存在的资料引用编号；引用来源由服务端提供，不允许模型编造文件与页码。
</div>
</div>

<div class="rounded-xl bg-orange-50 p-5">
<div class="text-xl font-bold mb-3">个人成果归属</div>
<div class="text-base leading-relaxed">
上传论文不等于完成作者实验。附件内容与用户自身过程分开，需补充个人经历后再核对成长证据。
</div>
</div>

<div class="rounded-xl bg-purple-50 p-5">
<div class="text-xl font-bold mb-3">确认与状态检查</div>
<div class="text-base leading-relaxed">
按账号校验数据归属；用户确认调整前重新核对任务与证据，状态变化时拒绝应用旧建议。
</div>
</div>

</div>

<div class="mt-4 text-sm text-gray-600">
规则检查不能保证识别全部隐私信息；图片和扫描内容无法可靠脱敏，引用编号有效也不等于结论准确。
</div>

<!--
核心代码：
code/backend/app/services/ai_safety.py
code/backend/app/services/material_privacy.py
code/backend/app/services/material_findings.py
code/backend/app/services/material_provenance.py
code/backend/app/services/dialogue_decisions.py
code/backend/app/schemas/

脱敏对象是提取正文和供分析的文件名，不是原始PDF二进制文件。
原始文件保留在有账号归属校验的附件区。
-->

---
layout: default
---

# 3.2 Knowledge & Material Retrieval

专业知识与用户资料库：关键词检索增强生成

<div class="grid grid-cols-2 gap-6 mt-5">

<div class="rounded-xl bg-blue-50 p-5">
<div class="text-xl font-bold mb-3">领域 Skill</div>
<div class="text-lg leading-relaxed">
任务拆解、时间管理、英语备考、科研成长与证据提取文档提供方法指导，按请求选择加载。
</div>
</div>

<div class="rounded-xl bg-teal-50 p-5">
<div class="text-xl font-bold mb-3">用户私有资料库</div>
<div class="text-lg leading-relaxed">
提取并脱敏附件正文，分段保存，保留来源文件、段落及 PDF 页码；按账号隔离。
</div>
</div>

</div>

<div class="mt-6 text-lg leading-loose">
上传资料 → 正文提取与脱敏 → 分段保存<br>
提出问题 → 关键词排名片段 → 携带引用生成 → 引用编号校验
</div>

<div class="mt-4 rounded-xl bg-orange-50 p-4 text-base">
基于RAG检索本次选择或同对话绑定的附件
</div>

<!--
核心代码：
code/core_engine/ai/skills/__init__.py
code/core_engine/ai/skills/*/SKILL.md
code/backend/app/services/material_documents.py
code/backend/app/repositories/material_documents.py
code/backend/app/services/material_retrieval.py
code/backend/app/services/material_provenance.py

每段最多1200字符，每份最多选择6个片段，并受上下文字数预算限制。
检索采用词项频次、逆文档频率与长度归一化，不应直接称为向量检索。
未命中、概览和历史前部摘录分别标记，不伪称完成全文检索。
系统化专业知识库与真实模型检索问答效果仍待进一步完善和验收。
-->

---
layout: default
---

# 3.2 Context Integration & User Collaboration

知识、检索与记忆协作：用户保留最终控制

<div class="flex justify-center">

```mermaid {scale: 0.75}
flowchart LR
    K["Skill 与资料片段"] --> C["本轮上下文"]
    M["历史与个人记忆"] --> C
    S["按需外部搜索"] --> C
    T["实时任务与证据"] --> C
    C --> R["回答与候选调整"]
```

</div>

<div class="grid grid-cols-2 gap-6 mt-4">

<div class="rounded-xl bg-blue-50 p-4">
<div class="text-xl font-bold mb-2">信息各司其职</div>
<div class="text-base leading-relaxed">
Skill 提供方法，资料片段提供材料依据，记忆保持连续性，外部搜索核实新信息；实时状态防止沿用过期安排。
</div>
</div>

<div class="rounded-xl bg-teal-50 p-4">
<div class="text-xl font-bold mb-2">用户反馈形成下一轮</div>
<div class="text-base leading-relaxed">
用户补充约束、纠正记忆或调整方案；系统生成预览，确认时重新校验，再更新正式任务。
</div>
</div>

</div>

<!--
核心代码：
code/backend/app/services/agent_generation.py
code/backend/app/services/plan_dialogue.py
code/core_engine/ai/workflows/plan_dialogue.py
code/backend/app/services/dialogue_decisions.py
code/backend/app/services/long_term_memory.py

图示为信息关系，不表示每轮必须调用所有来源。
用户可通过对话查看或遗忘个人记忆。
记忆和资料更新不会自动在后台改写正式日程。
-->
---
layout: default
---

# 3.3 Model Configuration & Selection

当前模型配置与选型考虑

<div class="grid grid-cols-2 gap-6 mt-6">

<div class="rounded-xl bg-blue-50 p-5">
<div class="text-xl font-bold mb-3">当前配置</div>
<div class="text-lg leading-relaxed">

- 服务商：DeepSeek
- 文本模型：deepseek-flash
- 调用方式：HTTPS API
- 配置范围：当前用户账号

</div>
</div>

<div class="rounded-xl bg-teal-50 p-5">
<div class="text-xl font-bold mb-3">项目选型考虑</div>
<div class="text-lg leading-relaxed">

- 能否完成中文目标解析与任务生成
- 工具调用与结构化输出是否稳定
- 响应时间和调用成本是否适合交互
- 支持通过配置调整模型

</div>
</div>

</div>

<!--
对应老师要求：3.5.3 模型名称与选型原因。
模型名称依据当前账号设置截图，不代表固定底层版本。
右侧为项目适配的选型考量，不宣称已完成指标评测。
视觉模型字段为空，界面提示沿用文本模型；实际支持情况待验证。
-->


---
layout: default
---

# 4.1 Database Design

当前数据库设计：统一记录表与 JSON 业务数据

<div class="grid grid-cols-2 gap-8 mt-6">
<div>

```mermaid {scale: 1.2}
erDiagram
    records {
        String id PK "记录唯一标识"
        String owner "归属标识，索引，非空"
        String kind "记录类型，索引，非空"
        JSON data "业务内容，非空"
    }
```

</div>
<div>

<div class="rounded-xl bg-blue-50 p-4">
<div class="text-xl font-bold mb-2">当前实现</div>
<div class="text-lg leading-relaxed">
SQLAlchemy 定义 records 表；本机运行 PostgreSQL，通过 JSON 字段保存不同类型的业务内容。
</div>
</div>

<div class="mt-4 rounded-xl bg-teal-50 p-4">
<div class="text-xl font-bold mb-2">读取与隔离</div>
<div class="text-lg leading-relaxed">
仓储查询按 owner 与 kind 筛选记录。契合我们需要频繁更新用户偏好与状态的任务流程。
</div>
</div>

</div>
</div>

<div class="mt-5 text-base text-gray-600">
设计取舍：统一记录结构便于迭代；业务字段约束与关联校验更多由应用层承担。
</div>

<!--
对应老师要求：3.5.4 数据库设计。
来源：
code/backend/app/models/record.py
code/backend/app/repositories/records.py
code/backend/app/core/db.py

此图描述实际物理表，不是 README 中的推荐数据表。
owner 为普通索引列，不应标为数据库外键。
本机 PostgreSQL 版本来自此前容器查询。
-->

---
layout: default
---

# 4.2 Core API Design

核心接口：连接用户操作与业务处理

<div class="mt-5 text-sm">

| 接口名称 | 功能 | 输入 | 输出 | 备注 |
| --- | --- | --- | --- | --- |
| PUT `/api/state` | 保存任务与证据状态 | tasks、evidence、task_trash | ok 与更新后的状态 | 校验任务及证据字段 |
| POST `/api/plans/{plan_id}/dialogue` | 对已有方案提出调整 | 方案 ID、text、附件等 | 对话消息与待确认调整 | 生成建议，不直接应用 |
| POST `/api/plans/{plan_id}/dialogue/decision` | 确认或放弃调整 | proposal_id、apply | 对话状态与任务结果 | 应用前再次检查 |
| GET `/api/report` | 获取能力证据报告 | 当前登录会话 | 各能力维度的证据与反馈 | 正式证据仅取已接受项 |
| POST `/api/files` | 上传参考材料 | 文件 | 文件 ID、名称与解析文本等 | 类型检查，最大 10 MB |

</div>

<div class="mt-3 rounded-xl bg-blue-50 p-3 text-sm">
共同约束：以上接口要求登录；相关记录检查账号归属，输入通过请求模型及业务规则校验。
</div>

<style scoped>
.slidev-layout table th,
.slidev-layout table td {
  padding: 8px 6px;
}
</style>

<!--
对应老师要求：3.5.5 重要业务接口设计。
来源：
code/backend/app/api/routes.py
code/backend/app/schemas/requests.py

表中输入、输出为摘要，不是完整接口契约。
方案调整与确认应用使用独立接口。
报告当前呈现证据、有限置信度与待评估状态，不宣称实现成熟的能力评分模型。
-->

---
layout: default
---

# 4.3 Frontend Design

前端设计：统一工作台与按功能分层

<div class="grid grid-cols-2 gap-6 mt-6">

<div class="rounded-xl bg-blue-50 p-5">
<div class="text-xl font-bold mb-3">界面组织</div>
<div class="text-lg leading-relaxed">
围绕计划、四象限、方案推荐、成长报告与个人设置组织操作入口。
</div>
</div>

<div class="rounded-xl bg-teal-50 p-5">
<div class="text-xl font-bold mb-3">代码分层</div>
<div class="text-lg leading-relaxed">
pages 组织页面，features 实现业务交互，components 提供组件，api 封装请求。
</div>
</div>

<div class="rounded-xl bg-orange-50 p-5">
<div class="text-xl font-bold mb-3">状态与交互</div>
<div class="text-lg leading-relaxed">
区分候选方案与正式任务；通过编辑、核对和确认操作衔接生成结果与日程。
</div>
</div>

<div class="rounded-xl bg-purple-50 p-5">
<div class="text-xl font-bold mb-3">构建与实现边界</div>
<div class="text-lg leading-relaxed">
Vite 构建前端资源；当前由 React 外层与工作台脚本共同运行。
</div>
</div>

</div>

<!--
对应老师要求：3.5.6 前端设计。
依据：README.md、code/frontend/package.json 及 src 目录结构。
后续在功能演示中展示实际界面。
-->

---
layout: default
---

<div class="quality-page">

<header>
<h1>5.1 Quality Check Evidence</h1>
<p>代码质量检查：格式规范与静态分析</p>
</header>

<div class="quality-images">

<section class="quality-figure">
<h2>Prettier 格式检查</h2>
<img
  src="/images/屏幕截图 2026-11-21 151223.png"
  alt="GitHub Actions 中的 Prettier 格式检查记录"
/>
</section>

<section class="quality-figure">
<h2>SonarQube 静态检查</h2>
<img
  src="/images/quality-check.png"
  alt="VS Code 中的 SonarQube 代码问题提示"
/>
</section>

</div>

<div class="quality-tools">
<h3>检查工具</h3>
<p>
<strong>Prettier：</strong>通过 GitHub Actions 检查代码格式。
<strong>SonarQube：</strong>通过 VS Code 插件检查代码，提示重复字符串等规范与可维护性问题。
</p>
</div>

</div>

<style scoped>
.quality-page {
  position: absolute;
  inset: 26px 32px;
  display: grid;
  grid-template-rows: 60px minmax(0, 1fr) 84px;
  gap: 10px;
}

.quality-page header h1 {
  margin: 0;
  font-size: 30px;
  line-height: 1.2;
}

.quality-page header p {
  margin: 5px 0 0;
  font-size: 16px;
  color: #888;
}

.quality-images {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 22px;
  min-height: 0;
}

.quality-figure {
  display: grid;
  grid-template-rows: 22px minmax(0, 1fr);
  gap: 6px;
  min-width: 0;
  min-height: 0;
}

.quality-figure h2 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  text-align: center;
  color: #555;
}

.quality-figure img {
  display: block;
  width: 100%;
  height: 100%;
  min-height: 0;
  object-fit: contain;
}

.quality-tools {
  padding: 10px 16px;
  border-radius: 12px;
  background: #eff6ff;
}

.quality-tools h3 {
  margin: 0 0 4px;
  font-size: 18px;
  line-height: 1.2;
  font-weight: 700;
}

.quality-tools p {
  margin: 0;
  font-size: 14px;
  line-height: 1.5;
}
</style>


---
layout: default
---

# 5.2 Code Statistics

代码规模与统计结果

<div class="grid grid-cols-[2fr_3fr] gap-6 mt-5">

<div class="rounded-xl bg-blue-50 p-5">
<div class="text-xl font-bold mb-3">模块与代码规模</div>

<div class="text-base leading-relaxed">

- 前端：页面、交互、组件与样式
- 后端：接口、服务与数据访问
- 智能体：工作流、工具与 Skill
- 测试：单元测试与集成测试

</div>

<div class="mt-5 text-lg font-bold">
253 个文件 · 30,425 行代码
</div>

<div class="mt-3 text-sm text-gray-600">
统计工具：cloc 2.06<br>
代码行数不含空行与注释。
</div>
</div>

<div class="flex items-center justify-center">
<img
  src="/images/code-statistics.png"
  alt="GitHub Actions 中的 cloc 代码统计结果"
  class="w-full h-80 object-contain"
/>
</div>

</div>

<div class="mt-4 rounded-xl bg-orange-50 p-3 text-sm">
统计范围：code 与 tests 中指定扩展名的文件；排除依赖、虚拟环境、构建目录及压缩 JS/CSS。具体规则见截图命令。
</div>
---
layout: default
---

# 6.1 Live Demo

两分钟演示：从目标输入到计划采纳

<div class="mt-6 text-lg">

| 时间 | 演示操作 | 展示重点 |
| --- | --- | --- |
| 0:00–0:20 | 展示已有课表与任务 | 固定日程、弹性任务与优先级 |
| 0:20–1:00 | 输入目标，展示生成的候选方案 | 任务拆解、时间预算与建议依据 |
| 1:00–1:30 | 核对并采纳部分任务 | 用户确认后进入正式计划 |
| 1:30–2:00 | 展示任务记录与成长报告 | 已接受证据及其来源 |

| 1:30–2:00 | 展示任务记录与成长报告 | 已接受证据及其来源 |

</div>

<div class="mt-6 rounded-xl bg-blue-50 p-5 text-xl">
演示入口：
<a
  href="http://139.224.33.252:8000/"
  target="_blank"
  rel="noopener noreferrer"
  class="text-blue-600 underline"
>
打开 StudyPilot 在线演示 ↗
</a>
</div>

<!--
对应老师要求：第二部分，展示作品功能2分钟。
这是演示计划，需实际彩排后调整时间。
提前准备测试账号、固定日程、历史候选方案与真实测试证据。
现场请求若等待过长，可切换到预先生成的方案，明确说明其为历史结果。
不将普通任务完成直接表述为能力提升。
-->

---
layout: default
---

# 6.2 References

参考文献与设计依据

<div class="references-table">

<table>
<colgroup>
<col style="width:6%">
<col style="width:70%">
<col style="width:24%">
</colgroup>

<thead>
<tr>
<th>序号</th>
<th>参考文献</th>
<th>参考主题</th>
</tr>
</thead>

<tbody>
<tr>
<td>1</td>
<td>
<strong>Flow: Modularized Agentic Workflow Automation</strong><br>
Boye Niu et al.，2025，arXiv:2501.07834v2。
</td>
<td>工作流模块化、任务依赖与动态调整</td>
</tr>

<tr>
<td>2</td>
<td>
<strong>Agenda: An Efficient Parallel Working Framework for Large Language Model-based Multi-agent Systems</strong><br>
提供的匿名稿。
</td>
<td>多智能体协作、任务调度与并行执行</td>
</tr>

<tr>
<td>3</td>
<td>
<strong>人工智能时代本科生科研素养培养模式及实践：以计算机系统与处理器芯片方向为例</strong><br>
张科、杨晓春、张锦，提供稿。
</td>
<td>科研素养培养、项目实践与人机协同</td>
</tr>

<tr>
<td>4</td>
<td>
<strong>A Case Study on Student Learning Behaviors in “Computer Organization and Design”: From the Perspective of Enhancing Research Literacy</strong><br>
Xiaochun Yang et al.，ACM-TURC，2026。
</td>
<td>学习行为分析、过程记录与科研素养</td>
</tr>
</tbody>
</table>

</div>

<style scoped>
h1 {
  margin-bottom: 6px;
  font-size: 32px;
}

.references-table {
  margin-top: 16px;
}

.references-table table {
  width: 100%;
  margin: 0;
  table-layout: fixed;
  border-collapse: collapse;
  font-size: 14px;
  line-height: 1.5;
}

.references-table th,
.references-table td {
  padding: 11px 9px;
  border-bottom: 1px solid #e5e7eb;
  vertical-align: middle;
  overflow-wrap: anywhere;
}

.references-table th {
  font-weight: 700;
  text-align: left;
  background: #f8fafc;
}

.references-table th:first-child,
.references-table td:first-child {
  text-align: center;
}

.references-table strong {
  font-weight: 600;
}
</style>

---
layout: default
---

# 6.3 Summary & Discussion

项目总结与交流

<div class="grid grid-cols-2 gap-6 mt-8">

<div class="rounded-xl bg-blue-50 p-6">
<div class="text-2xl font-bold mb-4">核心设计</div>
<div class="text-xl leading-relaxed">

- 关联目标、时间规划与成长证据
- 使用工作流、工具与记忆生成候选
- 通过业务校验与用户确认应用结果

</div>
</div>

<div class="rounded-xl bg-teal-50 p-6">
<div class="text-2xl font-bold mb-4">后续完善</div>
<div class="text-xl leading-relaxed">

- 补充多模型与真实场景对比
- 完善代码质量与回归检查
- 根据用户反馈改进交互与任务拆分

</div>
</div>

</div>

<div class="mt-10 text-center text-2xl">
感谢聆听，欢迎老师同学提问指正
</div>

<!--
对应老师要求：第三部分，回答评委问题5分钟。
功能演示结束后切回本页。
涉及未完成的评测、向量RAG或知识图谱时，明确当前实现边界。
-->
