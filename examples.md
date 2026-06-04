# subagent-evaluator 端到端使用示例

本文件展示如何使用 [scripts/evaluator.py](scripts/evaluator.py) 完成一次完整的子智能体评估。

## 环境要求

- Python 3.8+
- 仅使用标准库，无需安装第三方包

## 示例 1：单场景评估

```python
from scripts.evaluator import (
    SubagentEvaluator,
    create_evaluation_scenario,
    create_task_result
)

# Step 1: 定义评估场景
scenario = create_evaluation_scenario(
    name="代码分析任务",
    description="分析 Python 函数复杂度",
    subagent_type="code-analyzer",
    input_data={"code": "def hello(): print('hello')"},
    expected_output={"complexity": "low"}
)

# Step 2: 包装子智能体输出
result = create_task_result(
    task_id="task-001",
    scenario_name="代码分析任务",
    subagent_type="code-analyzer",
    success=True,
    output={"complexity": "low", "lines": 1},
    execution_time=1.5,
    metadata={"tools_used": ["ast_parser"]}
)

# Step 3: 执行评估
evaluator = SubagentEvaluator()
metrics = evaluator.evaluate_scenario(scenario, result)

# 输出
for key, value in metrics.to_dict().items():
    print(f"{key}: {value:.4f}")
```

## 示例 2：批量评估 + 生成报告

```python
from scripts.evaluator import (
    SubagentEvaluator,
    create_evaluation_scenario,
    create_task_result
)

# 定义多个场景
scenarios = [
    create_evaluation_scenario(
        name="文件读取任务",
        description="读取配置文件并解析",
        subagent_type="file-reader",
        input_data={"path": "config.json"}
    ),
    create_evaluation_scenario(
        name="Git 日志分析",
        description="分析最近一周的 git 提交",
        subagent_type="git-analyzer",
        input_data={"days": 7}
    ),
    create_evaluation_scenario(
        name="错误堆栈解析",
        description="解析 Python 错误堆栈",
        subagent_type="error-analyzer",
        input_data={"traceback": "Traceback ..."}
    ),
]

# 包装对应结果（实际场景中从子智能体获取）
results = [
    create_task_result("t1", "文件读取任务", "file-reader", True,
                       {"content": "{...}"}, 0.8,
                       metadata={"tools_used": ["Read"]}),
    create_task_result("t2", "Git 日志分析", "git-analyzer", True,
                       {"commits": [...]}, 2.1,
                       metadata={"tools_used": ["Grep"]}),
    create_task_result("t3", "错误堆栈解析", "error-analyzer", False,
                       None, 5.0, error="Timeout",
                       metadata={"errors_encountered": 1, "errors_recovered": 0}),
]

# 批量评估
evaluator = SubagentEvaluator()
report = evaluator.evaluate_batch(scenarios, results)

# 生成 Markdown 报告
print(evaluator.generate_report(report, output_format="markdown"))

# 或生成 JSON
import json
print(json.dumps(report, indent=2, ensure_ascii=False))
```

## 示例 3：上下文隔离检测

```python
from scripts.evaluator import ContextIsolationEvaluator

evaluator = ContextIsolationEvaluator()

# 检测任务泄露
input_data = {"user_token": "abc123", "query": "what's the weather"}
output_data = {"answer": "Sunny", "cached_token": "abc123"}  # 故意泄露

leakage = evaluator.evaluate_task_leakage(input_data, output_data)
print(f"泄露度: {leakage:.4f}")  # > 0 表示有泄露

# 检测摘要纯度
summary = "用户询问天气，回答为晴天"
original = {"user_token": "abc123", "query": "what's the weather", "weather": "Sunny", ...}

purity = evaluator.evaluate_summary_purity(summary, original)
print(f"摘要纯度: {purity:.4f}")
```

## 示例 4：协作效率评估

```python
from scripts.evaluator import CollaborationEfficiencyEvaluator

evaluator = CollaborationEfficiencyEvaluator()

# 信息多样性
messages = [
    {"content": "The function returns a list of results"},
    {"content": "Error handling should be added"},
    {"content": "Performance is acceptable for now"}
]
diversity = evaluator.evaluate_information_diversity(messages)
print(f"信息多样性: {diversity:.4f}")

# 不必要路径比
actual_path = ["read_config", "validate", "retry", "parse", "retry", "output"]
optimal_path = ["read_config", "validate", "parse", "output"]

path_ratio = evaluator.evaluate_unnecessary_path_ratio(actual_path, optimal_path)
print(f"不必要路径比: {path_ratio:.4f}")  # 0.33 = 2/6 步冗余

# 信息保真度
sent = {"status": "ok", "data": [1, 2, 3], "count": 3}
received = {"status": "ok", "data": [1, 2, 3]}

fidelity = evaluator.evaluate_information_fidelity(sent, received)
print(f"信息保真度: {fidelity:.4f}")
```

## 示例 5：归因分析

```python
from scripts.evaluator import AttributionAnalysisEvaluator

evaluator = AttributionAnalysisEvaluator()

# 意图对齐
user_intent = "find all Python files with TODO comments"
agent_action = "grep -r 'TODO' --include='*.py'"
result = "Found 15 files with TODO"

alignment = evaluator.evaluate_intent_alignment(user_intent, agent_action, result)
print(f"意图对齐: {alignment:.4f}")

# 召回健康度
retrieved = [{"id": "1"}, {"id": "2"}, {"id": "3"}, {"id": "99"}]  # id=99 为噪声
relevant = [{"id": "1"}, {"id": "2"}, {"id": "3"}]

health = evaluator.evaluate_recall_health(retrieved, relevant)
print(f"召回健康度 (F1): {health:.4f}")

# 组合优先级
components = [
    {"name": "auth", "depends_on": []},
    {"name": "db", "depends_on": []},
    {"name": "api", "depends_on": ["auth", "db"]},
]
order = [
    {"name": "api"},   # 错误：在依赖之前执行
    {"name": "auth"},
    {"name": "db"},
]

priority = evaluator.evaluate_composition_priority(
    order,
    {"api": ["auth", "db"], "auth": [], "db": []}
)
print(f"组合优先级: {priority:.4f}")  # < 1 表示有违规
```

## 输出解读

| 指标 | 值域 | 解读 |
|------|------|------|
| pass@k | 0-1 | 越高越好，表示任务完成概率 |
| accuracy | 0-1 | 越高越好，输出正确率 |
| task_leakage | 0-1 | 越低越好，>0 表示有信息泄露 |
| summary_purity | 0-1 | 越高越好，摘要越精炼 |
| information_diversity | 0-1 | 越高越好，信息越丰富 |
| unnecessary_path_ratio | 0-1 | 越低越好，执行路径越优 |
| intent_alignment | 0-1 | 越高越好，行动与意图越一致 |
| recall_health (F1) | 0-1 | 越高越好，精确率与召回率平衡 |

## 进阶用法

### 自定义权重

修改 `AgentBenchEvaluator.DIMENSIONS` 字典中的 `weight` 值：

```python
AgentBenchEvaluator.DIMENSIONS["tool_usage"]["weight"] = 0.4
AgentBenchEvaluator.DIMENSIONS["planning"]["weight"] = 0.1
```

### 集成到 CI

```bash
# 在 CI 中运行评估并检查阈值
python -c "
from scripts.evaluator import *
evaluator = SubagentEvaluator()
report = evaluator.evaluate_batch(load_scenarios(), load_results())
threshold = 0.7
if report['summary']['success_rate'] < threshold:
    print(f'FAIL: success_rate {report[\"summary\"][\"success_rate\"]} < {threshold}')
    exit(1)
print('PASS')
"
```

### 外部 LLM 评分注入

```python
def llm_score(output: str) -> dict:
    """调用外部 LLM 对输出打分"""
    # 接入 OpenAI / Claude / 本地模型
    return {"quality": 0.9, "coherence": 0.85, "completeness": 0.8}
```
