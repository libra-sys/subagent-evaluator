# 子智能体评估参考论文

## 通用评估框架

### 1. AgentBench

**论文**: AgentBench: Evaluating LLMs as Agents

**作者**: Xiao Liu et al.

**发表**: ICLR 2024

**摘要**: 
AgentBench是一个多维度基准测试框架，用于评估大语言模型作为智能体的能力。它涵盖了8个不同的环境，包括操作系统、数据库、知识图谱、数字卡牌游戏等。

**关键发现**:
- 开源模型与商业模型之间存在显著差距
- 多维度评估比单一任务评估更能反映真实能力
- 工具使用和推理能力是关键瓶颈

**评估维度**:
- 任务完成能力
- 推理能力
- 工具使用能力
- 指令遵循能力

**对本Skill的启示**:
- 采用多维度评估框架
- 设计多样化的测试场景
- 关注工具使用和推理能力的评估

### 2. AgentBoard

**论文**: AgentBoard: An Analytical Evaluation of LLMs as Agents

**作者**: Jiaxin Wen et al.

**发表**: 2024

**摘要**: 
AgentBoard提供了一个细粒度的评估框架，用于分析大语言模型作为智能体的逐步推理过程。它引入了进度率(progress rate)指标，能够更精确地评估智能体在复杂任务中的表现。

**关键发现**:
- 传统成功率指标过于粗糙
- 进步率能更好地反映智能体的真实能力
- 不同任务类型需要不同的评估方法

**评估方法**:
- 细粒度推理链分析
- 进步率(Progress Rate)指标
- 多阶段任务分解

**对本Skill的启示**:
- 采用细粒度评估方法
- 引入进步率指标
- 分析推理链的每个步骤

### 3. Agent-as-a-Judge

**论文**: Agent-as-a-Judge: Evaluate Agents with Agents

**作者**: Yuzhen Huang et al.

**发表**: 2024

**摘要**: 
Agent-as-a-Judge 提出使用另一个智能体来评估目标智能体的表现。这种方法比传统的代码级评估或人工评估更全面，能够评估智能体的推理过程和决策质量。

**关键发现**:
- 智能体互评比代码级评估更全面
- 评估智能体需要具备足够的能力
- 评估标准需要明确定义

**评估方法**:
- 智能体互评机制
- 推理过程评估
- 决策质量评估

**对本Skill的启示**:
- 引入智能体互评机制
- 评估推理过程而非仅结果
- 建立明确的评估标准

### 4. GAIA

**论文**: GAIA: A Benchmark for General AI Assistants

**作者**: Grégoire Mialon et al. (Meta AI)

**发表**: 2023

**摘要**: 
GAIA是一个用于评估通用AI助手的基准测试。它包含466个问题，涵盖多种类型和难度级别。GAIA强调现实世界的任务解决能力，而非单纯的推理能力。

**关键发现**:
- 现实世界任务比纯推理任务更具挑战性
- 工具使用和多步推理是关键能力
- 当前模型与人类表现仍有差距

**评估维度**:
- 现实世界任务解决
- 工具使用能力
- 多步推理能力
- 信息整合能力

**对本Skill的启示**:
- 设计现实世界的测试场景
- 评估工具使用能力
- 关注多步推理能力

### 5. SWE-bench

**论文**: SWE-bench: Can Language Models Resolve Real-World GitHub Issues?

**作者**: Carlos E. Jimenez et al.

**发表**: ICLR 2024

**摘要**: 
SWE-bench是一个用于评估大语言模型解决真实世界GitHub问题能力的基准测试。它包含2,294个GitHub issue，要求模型生成代码修复。

**关键发现**:
- 代码修复能力是重要的评估维度
- 真实世界问题比合成问题更具挑战性
- 需要结合代码理解和生成能力

**评估方法**:
- 代码修复成功率
- 测试通过率
- 代码质量评估

**对本Skill的启示**:
- 评估代码分析和修复能力
- 使用真实世界的测试用例
- 结合自动化测试验证

## 专项评估框架

### 6. CToolEval

**论文**: CToolEval: A Benchmark for Chinese Tool-Learning LLMs

**作者**: Yuxuan Li et al.

**发表**: 2024

**摘要**: 
CToolEval是一个针对中文工具学习大语言模型的基准测试。它评估模型在中文环境下的工具使用能力。

**关键发现**:
- 中文环境下的工具使用需要专门评估
- 工具调用的准确性很重要
- 需要考虑中文特有的语言特点

**评估维度**:
- 工具调用准确性
- 参数理解能力
- 结果解析能力

**对本Skill的启示**:
- 考虑中文环境的特殊性
- 评估工具调用的准确性
- 测试参数理解能力

### 7. WebArena

**论文**: WebArena: A Realistic Web Environment for Building Autonomous Agents

**作者**: Shuyan Zhou et al. (CMU)

**发表**: ICLR 2024

**摘要**: 
WebArena 提供了一个真实网页环境的基准，评估智能体在复杂网站（如 GitLab、Reddit、地图等）中的任务完成能力。

**关键发现**:
- 网页环境比合成环境更具挑战
- 需要长程规划与多步推理
- 视觉理解与文本理解缺一不可

**评估维度**:
- 任务完成率
- 多步规划能力
- 鲁棒性

**对本Skill的启示**:
- 设计长程任务评估
- 测试网页环境适应能力
- 评估规划与执行的结合

### 8. OSWorld

**论文**: OSWorld: Benchmarking Multimodal Agents for Open-Ended Tasks in Real Computer Environments

**作者**: Tianbao Xie et al. (HKU / Microsoft)

**发表**: 2024

**摘要**: 
OSWorld 是一个评估多模态智能体在真实操作系统环境中执行开放式任务的基准，涵盖 Ubuntu、Windows、macOS。

**关键发现**:
- 真实 OS 环境比网页环境更具挑战
- 多模态感知（截图 + 文本）是关键
- 当前模型与人类差距显著

**评估维度**:
- OS 任务完成率
- 多模态理解能力
- 工具使用能力

**对本Skill的启示**:
- 评估 OS 环境任务能力
- 考虑多模态输入场景
- 测试长期任务规划

### 9. HumanEval / Codex

**论文**: Evaluating Large Language Models Trained on Code

**作者**: Mark Chen et al. (OpenAI)

**发表**: 2021

**摘要**: 
HumanEval 是 OpenAI 发布的代码生成基准，包含 164 个 Python 函数级编程问题，提出了 pass@k 评估指标。

**关键发现**:
- pass@k 比单次成功率更能反映代码生成质量
- 采样次数 k 影响评估可靠性
- 代码正确性需通过单元测试验证

**评估维度**:
- 代码正确性 (pass@k)
- 功能覆盖率
- 测试通过率

**对本Skill的启示**:
- 采用 pass@k 指标
- 使用单元测试验证输出
- 区分语法正确与功能正确

### 10. ToolBench

**论文**: ToolBench: An Open Platform for Training, Serving, and Evaluating Large Language Model Tool Learning

**作者**: Yujia Qin et al. (Tsinghua)

**发表**: 2024

**摘要**: 
ToolBench 提供了一个统一平台，包含 16000+ 真实 API，用于训练和评估 LLM 的工具使用能力。

**关键发现**:
- 工具使用需要大量真实 API 训练
- 参数解析与调用正确性是关键
- 工具使用与推理能力需协同评估

**评估维度**:
- 工具调用准确率
- 参数生成正确率
- 任务完成率

**对本Skill的启示**:
- 评估工具使用能力
- 测试参数理解与解析
- 结合真实 API 场景

### 11. Chatbot Arena (LMSYS)

**论文**: Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference

**作者**: Lianmin Zheng et al. (LMSYS / UC Berkeley)

**发表**: 2024

**摘要**: 
Chatbot Arena 通过众包 ELO 评分系统，让用户在匿名对话中选择更优的 LLM 响应，形成实时排行榜。

**关键发现**:
- 人类偏好是评估 LLM 的金标准
- ELO 排名比静态 benchmark 更有参考价值
- 需要大样本量消除偏差

**评估方法**:
- 人类偏好投票
- ELO 评分系统
- 匿名对比

**对本Skill的启示**:
- 引入人类偏好作为评估标准
- 采用对比评估而非绝对打分
- 收集足够样本量

### 12. MINT (Multi-Turn Interactive Evaluation)

**论文**: MINT: Evaluating LLMs in Multi-Turn Interaction with Tools and Language Feedback

**作者**: Xingyu Wang et al.

**发表**: 2024

**摘要**: 
MINT 提出多轮交互评估框架，测试智能体在工具使用、错误恢复、人类反馈接收方面的能力。

**关键发现**:
- 多轮交互比单轮更能反映真实能力
- 错误恢复是关键瓶颈
- 需要人机交互式的评估流程

**评估维度**:
- 多轮任务完成率
- 错误恢复能力
- 反馈利用率

**对本Skill的启示**:
- 设计多轮评估场景
- 评估错误恢复能力
- 模拟真实人机交互

## 论文分类总结

### 按评估维度分类

| 维度 | 相关论文 |
|------|----------|
| 任务完成 | AgentBench, GAIA, SWE-bench |
| 推理能力 | AgentBoard, Agent-as-a-Judge |
| 工具使用 | CToolEval, AgentBench |
| 协作能力 | Chatbot Arena, MINT |
| 输出质量 | HumanEval / Codex |

### 按评估方法分类

| 方法 | 相关论文 |
|------|----------|
| 多维度评估 | AgentBench, WebArena |
| 细粒度评估 | AgentBoard |
| 智能体互评 | Agent-as-a-Judge, Chatbot Arena |
| 代码评估 | HumanEval, SWE-bench |
| 工具使用 | CToolEval, ToolBench |
| 多轮交互 | MINT |

## 论文阅读指南

### 入门级

1. **AgentBench** - 了解多维度评估框架
2. **GAIA** - 了解现实世界任务评估
3. **HumanEval / Codex** - 了解 pass@k 与代码生成评估

### 进阶级

1. **AgentBoard** - 深入细粒度评估方法
2. **Agent-as-a-Judge** - 理解智能体互评机制
3. **Hybrid Evaluation Framework** - 掌握混合评估方法

### 高级

1. **ToolBench** - 大规模工具使用评估
2. **MINT** - 多轮交互评估方法
3. **Chatbot Arena** - 人类偏好评估实践

## 参考资源

### 代码实现

- AgentBench: https://github.com/THUDM/AgentBench
- SWE-bench: https://github.com/princeton-nlp/SWE-bench

### 在线评测

- GAIA Leaderboard: https://huggingface.co/spaces/gaia-benchmark/leaderboard
- SWE-bench Leaderboard: https://www.swebench.com/

### 相关博客

- AgentBench官方博客
- AgentBoard技术解读
- Agent-as-a-Judge论文解读
