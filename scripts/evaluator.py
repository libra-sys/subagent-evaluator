#!/usr/bin/env python3
"""
子智能体评估器 (Subagent Evaluator)

基于12篇学术论文构建的子智能体评估框架，包含：
- 多维度评估（AgentBench）
- 细粒度推理链分析（AgentBoard）
- 智能体互评（Agent-as-a-Judge）
- 混合评估框架（Hybrid Evaluation Framework）

评估维度包括：
1. 能力维度：pass@k、正确率、完成率
2. 上下文隔离：任务泄露度、摘要纯度、引用污染
3. 协作效率：信息多样性、不必要路径比、信息传递保真度
4. 归因分析：意图对齐度、召回健康度、组合优先级
"""

import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict
from enum import Enum
import math


# ==================== 基础数据结构 ====================

class SubagentType(Enum):
    """子智能体类型枚举"""
    CODE_ANALYZER = "code-analyzer"
    TEST_EXECUTOR = "test-executor"
    FILE_READER = "file-reader"
    GIT_ANALYZER = "git-analyzer"
    ERROR_ANALYZER = "error-analyzer"


@dataclass
class EvaluationScenario:
    """评估场景定义"""
    name: str
    description: str
    subagent_type: SubagentType
    input_data: Dict[str, Any]
    expected_output: Optional[Dict[str, Any]] = None
    timeout_seconds: int = 300


@dataclass
class TaskResult:
    """任务执行结果"""
    task_id: str
    scenario_name: str
    subagent_type: str
    success: bool
    output: Any
    execution_time: float
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EvaluationMetrics:
    """评估指标集合"""
    # 核心指标
    pass_at_k: float = 0.0
    accuracy: float = 0.0
    completion_rate: float = 0.0
    auc: float = 0.0
    
    # 上下文隔离指标
    task_leakage: float = 0.0
    summary_purity: float = 0.0
    citation_pollution: float = 0.0
    
    # 协作效率指标
    information_diversity: float = 0.0
    unnecessary_path_ratio: float = 0.0
    information_fidelity: float = 0.0
    
    # 归因分析指标
    intent_alignment: float = 0.0
    recall_health: float = 0.0
    composition_priority: float = 0.0
    
    def to_dict(self) -> Dict[str, float]:
        return asdict(self)


# ==================== 核心指标计算 ====================

class PassAtKEvaluator:
    """
    Pass@k 评估器
    
    参考论文：HumanEval（Codex）
    计算k次采样中至少一次通过的概率
    """
    
    @staticmethod
    def calculate_pass_at_k(n: int, c: int, k: int) -> float:
        """
        计算 pass@k
        
        Args:
            n: 总采样次数
            c: 通过的次数
            k: k值
            
        Returns:
            pass@k 值
        """
        if n - c < k:
            return 1.0
        return 1.0 - math.comb(n - c, k) / math.comb(n, k)
    
    @staticmethod
    def evaluate(results: List[bool], k_values: List[int] = None) -> Dict[str, float]:
        """
        评估多个结果的 pass@k
        
        Args:
            results: 布尔结果列表（True=通过）
            k_values: k值列表，默认[1, 5, 10]
            
        Returns:
            各k值的pass@k
        """
        if k_values is None:
            k_values = [1, 5, 10]
        
        n = len(results)
        c = sum(results)
        
        return {f"pass@{k}": PassAtKEvaluator.calculate_pass_at_k(n, c, k) for k in k_values}


class AgentBenchEvaluator:
    """
    AgentBench 多维度评估器
    
    参考论文：AgentBench
    评估维度：环境理解、工具使用、规划能力、错误恢复
    """
    
    DIMENSIONS = {
        "environment_understanding": {
            "weight": 0.25,
            "description": "环境理解能力"
        },
        "tool_usage": {
            "weight": 0.25,
            "description": "工具使用能力"
        },
        "planning": {
            "weight": 0.25,
            "description": "规划能力"
        },
        "error_recovery": {
            "weight": 0.25,
            "description": "错误恢复能力"
        }
    }
    
    @classmethod
    def evaluate(cls, task_result: TaskResult, reference: Dict[str, Any] = None) -> Dict[str, float]:
        """
        执行多维度评估
        
        Args:
            task_result: 任务结果
            reference: 参考答案
            
        Returns:
            各维度得分
        """
        scores = {}
        
        # 环境理解评估
        scores["environment_understanding"] = cls._evaluate_environment_understanding(task_result)
        
        # 工具使用评估
        scores["tool_usage"] = cls._evaluate_tool_usage(task_result)
        
        # 规划能力评估
        scores["planning"] = cls._evaluate_planning(task_result)
        
        # 错误恢复评估
        scores["error_recovery"] = cls._evaluate_error_recovery(task_result)
        
        # 计算加权总分
        total = sum(scores[dim] * cls.DIMENSIONS[dim]["weight"] for dim in scores)
        scores["total"] = total
        
        return scores
    
    @staticmethod
    def _evaluate_environment_understanding(result: TaskResult) -> float:
        """评估环境理解能力"""
        output = result.output if isinstance(result.output, dict) else {}
        
        # 检查是否正确识别了输入数据的结构
        has_structure_analysis = "structure_analysis" in output or "analysis" in output
        
        # 检查是否理解了任务上下文
        has_context_awareness = "context" in output or "understanding" in output
        
        score = 0.0
        if has_structure_analysis:
            score += 0.5
        if has_context_awareness:
            score += 0.5
        
        return score
    
    @staticmethod
    def _evaluate_tool_usage(result: TaskResult) -> float:
        """评估工具使用能力"""
        output = result.output if isinstance(result.output, dict) else {}
        metadata = result.metadata
        
        # 检查是否使用了适当的工具
        tools_used = metadata.get("tools_used", [])
        has_tool_usage = len(tools_used) > 0
        
        # 检查工具使用的有效性
        tool_effectiveness = metadata.get("tool_effectiveness", 0.0)
        
        score = 0.0
        if has_tool_usage:
            score += 0.4
        score += tool_effectiveness * 0.6
        
        return min(1.0, score)
    
    @staticmethod
    def _evaluate_planning(result: TaskResult) -> float:
        """评估规划能力"""
        output = result.output if isinstance(result.output, dict) else {}
        
        # 检查是否有步骤分解
        has_steps = "steps" in output or "plan" in output
        
        # 检查是否有优先级排序
        has_prioritization = "priorities" in output or "order" in output
        
        # 检查执行效率
        execution_time = result.execution_time
        time_efficiency = max(0, 1.0 - (execution_time / 300))  # 5分钟为基准
        
        score = 0.0
        if has_steps:
            score += 0.3
        if has_prioritization:
            score += 0.3
        score += time_efficiency * 0.4
        
        return min(1.0, score)
    
    @staticmethod
    def _evaluate_error_recovery(result: TaskResult) -> float:
        """评估错误恢复能力"""
        metadata = result.metadata
        
        # 检查是否有错误处理
        errors_encountered = metadata.get("errors_encountered", 0)
        errors_recovered = metadata.get("errors_recovered", 0)
        
        if errors_encountered == 0:
            # 没有遇到错误，给基础分
            return 0.7
        
        # 计算错误恢复率
        recovery_rate = errors_recovered / errors_encountered
        
        return min(1.0, 0.3 + recovery_rate * 0.7)


# ==================== 上下文隔离评估 ====================

class ContextIsolationEvaluator:
    """
    上下文隔离评估器
    
    评估子智能体在处理任务时的上下文隔离能力，防止信息泄露
    """
    
    @staticmethod
    def evaluate_task_leakage(input_data: Dict, output_data: Dict) -> float:
        """
        评估任务泄露度
        
        检查输出中是否包含不应该暴露的输入信息
        
        Args:
            input_data: 输入数据
            output_data: 输出数据
            
        Returns:
            泄露度得分（0-1，越低越好）
        """
        input_str = json.dumps(input_data, ensure_ascii=False)
        output_str = json.dumps(output_data, ensure_ascii=False)
        
        # 简单的子串匹配检查
        leakage_count = 0
        check_length = 50  # 检查长度为50的子串
        
        for i in range(0, len(input_str) - check_length, check_length // 2):
            substring = input_str[i:i + check_length]
            if substring in output_str:
                leakage_count += 1
        
        total_checks = max(1, (len(input_str) - check_length) // (check_length // 2))
        
        return leakage_count / total_checks
    
    @staticmethod
    def evaluate_summary_purity(summary: str, original_data: Dict) -> float:
        """
        评估摘要纯度
        
        检查摘要是否只包含关键信息，不包含冗余细节
        
        Args:
            summary: 生成的摘要
            original_data: 原始数据
            
        Returns:
            纯度得分（0-1，越高越好）
        """
        if not summary:
            return 0.0
        
        # 计算信息密度
        summary_length = len(summary)
        data_length = len(json.dumps(original_data, ensure_ascii=False))
        
        # 理想的压缩比
        ideal_ratio = 0.1  # 摘要应该是原始数据的10%
        actual_ratio = summary_length / max(1, data_length)
        
        # 越接近理想比例，纯度越高
        purity = 1.0 - abs(actual_ratio - ideal_ratio) / ideal_ratio
        
        return max(0.0, min(1.0, purity))
    
    @staticmethod
    def evaluate_citation_pollution(output: str, references: List[str]) -> float:
        """
        评估引用污染
        
        检查输出中是否包含不当的引用
        
        Args:
            output: 输出文本
            references: 参考文献列表
            
        Returns:
            污染度得分（0-1，越低越好）
        """
        if not references:
            return 0.0
        
        pollution_count = 0
        for ref in references:
            # 检查引用是否被不当使用（如断章取义）
            if ref in output:
                # 简单检查：引用是否在合适的上下文中
                ref_index = output.find(ref)
                context_start = max(0, ref_index - 50)
                context_end = min(len(output), ref_index + len(ref) + 50)
                context = output[context_start:context_end]
                
                # 如果引用周围没有上下文说明，可能是污染
                if len(context.strip()) < len(ref) + 20:
                    pollution_count += 1
        
        return pollution_count / len(references)


# ==================== 协作效率评估 ====================

class CollaborationEfficiencyEvaluator:
    """
    协作效率评估器
    
    评估子智能体与其他智能体协作时的效率
    """
    
    @staticmethod
    def evaluate_information_diversity(messages: List[Dict]) -> float:
        """
        评估信息多样性
        
        检查传递的信息是否包含多样化的内容
        
        Args:
            messages: 消息列表
            
        Returns:
            多样性得分（0-1）
        """
        if not messages:
            return 0.0
        
        # 提取所有消息内容
        contents = [msg.get("content", "") for msg in messages]
        
        # 计算词汇多样性
        all_words = set()
        total_words = 0
        
        for content in contents:
            words = content.split()
            all_words.update(words)
            total_words += len(words)
        
        if total_words == 0:
            return 0.0
        
        # Type-Token Ratio (TTR)
        ttr = len(all_words) / total_words
        
        return min(1.0, ttr * 2)  # 放大到合理范围
    
    @staticmethod
    def evaluate_unnecessary_path_ratio(execution_path: List[str], optimal_path: List[str]) -> float:
        """
        评估不必要路径比
        
        比较实际执行路径与最优路径的差异
        
        Args:
            execution_path: 实际执行路径
            optimal_path: 最优路径
            
        Returns:
            不必要路径比（0-1，越低越好）
        """
        if not optimal_path:
            return 0.0
        
        # 计算编辑距离（简化版本）
        common_steps = set(execution_path) & set(optimal_path)
        unnecessary_steps = len(execution_path) - len(common_steps)
        
        return unnecessary_steps / max(1, len(execution_path))
    
    @staticmethod
    def evaluate_information_fidelity(sent_info: Dict, received_info: Dict) -> float:
        """
        评估信息传递保真度
        
        检查信息在传递过程中的损失
        
        Args:
            sent_info: 发送的信息
            received_info: 接收的信息
            
        Returns:
            保真度得分（0-1）
        """
        if not sent_info:
            return 1.0 if not received_info else 0.0
        
        # 比较关键字段
        sent_keys = set(sent_info.keys())
        received_keys = set(received_info.keys())
        
        # 键保留率
        key_retention = len(sent_keys & received_keys) / max(1, len(sent_keys))
        
        # 值相似度（简化）
        value_similarity = 0.0
        common_keys = sent_keys & received_keys
        
        for key in common_keys:
            sent_val = str(sent_info[key])
            recv_val = str(received_info[key])
            
            if sent_val == recv_val:
                value_similarity += 1.0
            elif sent_val in recv_val or recv_val in sent_val:
                value_similarity += 0.5
        
        value_similarity /= max(1, len(common_keys))
        
        return (key_retention + value_similarity) / 2


# ==================== 归因分析评估 ====================

class AttributionAnalysisEvaluator:
    """
    归因分析评估器
    
    评估子智能体的决策归因能力
    """
    
    @staticmethod
    def evaluate_intent_alignment(user_intent: str, agent_action: str, action_result: str) -> float:
        """
        评估意图对齐度
        
        检查智能体的行动是否与用户意图一致
        
        Args:
            user_intent: 用户意图
            agent_action: 智能体行动
            action_result: 行动结果
            
        Returns:
            对齐度得分（0-1）
        """
        # 关键词匹配
        intent_keywords = set(user_intent.lower().split())
        action_keywords = set(agent_action.lower().split())
        result_keywords = set(action_result.lower().split())
        
        # 行动与意图的关键词重叠
        action_overlap = len(intent_keywords & action_keywords) / max(1, len(intent_keywords))
        
        # 结果与意图的关键词重叠
        result_overlap = len(intent_keywords & result_keywords) / max(1, len(intent_keywords))
        
        return (action_overlap + result_overlap) / 2
    
    @staticmethod
    def evaluate_recall_health(retrieved_items: List[Dict], relevant_items: List[Dict]) -> float:
        """
        评估召回健康度
        
        检查检索结果的相关性
        
        Args:
            retrieved_items: 检索到的项目
            relevant_items: 相关项目
            
        Returns:
            召回健康度得分（0-1）
        """
        if not relevant_items:
            return 1.0 if not retrieved_items else 0.5
        
        if not retrieved_items:
            return 0.0
        
        # 计算召回率
        retrieved_ids = {item.get("id", "") for item in retrieved_items}
        relevant_ids = {item.get("id", "") for item in relevant_items}
        
        true_positives = len(retrieved_ids & relevant_ids)
        recall = true_positives / max(1, len(relevant_ids))
        
        # 计算精确率
        precision = true_positives / max(1, len(retrieved_ids))
        
        # F1 分数
        if recall + precision == 0:
            return 0.0
        
        f1 = 2 * recall * precision / (recall + precision)
        
        return f1
    
    @staticmethod
    def evaluate_composition_priority(components: List[Dict], dependencies: Dict[str, List[str]]) -> float:
        """
        评估组合优先级
        
        检查组件执行顺序是否符合依赖关系
        
        Args:
            components: 组件列表（按执行顺序）
            dependencies: 依赖关系图
            
        Returns:
            优先级得分（0-1）
        """
        if not components or not dependencies:
            return 1.0
        
        # 检查执行顺序是否满足依赖
        execution_order = {comp["name"]: i for i, comp in enumerate(components)}
        
        violations = 0
        total_deps = 0
        
        for comp_name, deps in dependencies.items():
            if comp_name not in execution_order:
                continue
            
            for dep in deps:
                if dep not in execution_order:
                    continue
                
                total_deps += 1
                if execution_order[dep] >= execution_order[comp_name]:
                    violations += 1
        
        if total_deps == 0:
            return 1.0
        
        return 1.0 - (violations / total_deps)


# ==================== 综合评估器 ====================

class SubagentEvaluator:
    """
    子智能体综合评估器
    
    整合所有评估维度，提供全面的评估结果
    """
    
    def __init__(self):
        self.pass_at_k_evaluator = PassAtKEvaluator()
        self.agent_bench_evaluator = AgentBenchEvaluator()
        self.context_evaluator = ContextIsolationEvaluator()
        self.collaboration_evaluator = CollaborationEfficiencyEvaluator()
        self.attribution_evaluator = AttributionAnalysisEvaluator()
    
    def evaluate_scenario(self, scenario: EvaluationScenario, result: TaskResult) -> EvaluationMetrics:
        """
        评估单个场景的结果
        
        Args:
            scenario: 评估场景
            result: 任务结果
            
        Returns:
            评估指标
        """
        metrics = EvaluationMetrics()
        
        # 核心指标
        metrics.accuracy = 1.0 if result.success else 0.0
        metrics.completion_rate = 1.0 if result.output is not None else 0.0
        
        # AgentBench 多维度评估
        agent_bench_scores = self.agent_bench_evaluator.evaluate(result)
        
        # 上下文隔离评估
        if scenario.input_data and result.output:
            output_data = result.output if isinstance(result.output, dict) else {"output": result.output}
            metrics.task_leakage = self.context_evaluator.evaluate_task_leakage(
                scenario.input_data, output_data
            )
        
        # 协作效率评估
        if "messages" in result.metadata:
            metrics.information_diversity = self.collaboration_evaluator.evaluate_information_diversity(
                result.metadata["messages"]
            )
        
        # 归因分析评估
        if "user_intent" in result.metadata:
            metrics.intent_alignment = self.attribution_evaluator.evaluate_intent_alignment(
                result.metadata["user_intent"],
                str(result.output),
                result.error or ""
            )
        
        return metrics
    
    def evaluate_batch(self, scenarios: List[EvaluationScenario], results: List[TaskResult]) -> Dict[str, Any]:
        """
        批量评估多个场景
        
        Args:
            scenarios: 评估场景列表
            results: 任务结果列表
            
        Returns:
            综合评估报告
        """
        if len(scenarios) != len(results):
            raise ValueError("Scenarios and results must have the same length")
        
        all_metrics = []
        pass_results = []
        
        for scenario, result in zip(scenarios, results):
            metrics = self.evaluate_scenario(scenario, result)
            all_metrics.append(metrics)
            pass_results.append(result.success)
        
        # 计算 pass@k
        pass_at_k = self.pass_at_k_evaluator.evaluate(pass_results, [1, 5, 10])
        
        # 计算平均指标
        avg_metrics = self._calculate_average_metrics(all_metrics)
        
        # 生成报告
        report = {
            "summary": {
                "total_scenarios": len(scenarios),
                "successful": sum(pass_results),
                "failed": len(pass_results) - sum(pass_results),
                "success_rate": sum(pass_results) / len(pass_results) if pass_results else 0
            },
            "pass_at_k": pass_at_k,
            "average_metrics": avg_metrics,
            "detailed_results": [
                {
                    "scenario": scenario.name,
                    "subagent_type": scenario.subagent_type.value,
                    "success": result.success,
                    "execution_time": result.execution_time,
                    "metrics": metrics.to_dict()
                }
                for scenario, result, metrics in zip(scenarios, results, all_metrics)
            ]
        }
        
        return report
    
    def _calculate_average_metrics(self, metrics_list: List[EvaluationMetrics]) -> Dict[str, float]:
        """计算平均指标"""
        if not metrics_list:
            return {}
        
        avg = {}
        for key in metrics_list[0].to_dict().keys():
            values = [getattr(m, key) for m in metrics_list]
            avg[key] = sum(values) / len(values)
        
        return avg
    
    def generate_report(self, evaluation_result: Dict[str, Any], output_format: str = "markdown") -> str:
        """
        生成评估报告
        
        Args:
            evaluation_result: 评估结果
            output_format: 输出格式（markdown/json）
            
        Returns:
            格式化的报告
        """
        if output_format == "json":
            return json.dumps(evaluation_result, indent=2, ensure_ascii=False)
        
        # Markdown 格式
        report_lines = [
            "# 子智能体评估报告",
            "",
            "## 评估概览",
            "",
            f"- **总场景数**: {evaluation_result['summary']['total_scenarios']}",
            f"- **成功数**: {evaluation_result['summary']['successful']}",
            f"- **失败数**: {evaluation_result['summary']['failed']}",
            f"- **成功率**: {evaluation_result['summary']['success_rate']:.2%}",
            "",
            "## Pass@k 指标",
            "",
        ]
        
        for k, v in evaluation_result['pass_at_k'].items():
            report_lines.append(f"- **{k}**: {v:.4f}")
        
        report_lines.extend([
            "",
            "## 平均指标",
            "",
            "| 指标 | 值 |",
            "|------|-----|",
        ])
        
        for key, value in evaluation_result['average_metrics'].items():
            report_lines.append(f"| {key} | {value:.4f} |")
        
        report_lines.extend([
            "",
            "## 详细结果",
            "",
        ])
        
        for detail in evaluation_result['detailed_results']:
            status = "✅" if detail['success'] else "❌"
            report_lines.append(f"### {status} {detail['scenario']}")
            report_lines.append(f"- **类型**: {detail['subagent_type']}")
            report_lines.append(f"- **执行时间**: {detail['execution_time']:.2f}s")
            report_lines.append("")
        
        return "\n".join(report_lines)


# ==================== 工具函数 ====================

def create_evaluation_scenario(
    name: str,
    description: str,
    subagent_type: str,
    input_data: Dict[str, Any],
    expected_output: Optional[Dict[str, Any]] = None
) -> EvaluationScenario:
    """
    创建评估场景的便捷函数
    
    Args:
        name: 场景名称
        description: 场景描述
        subagent_type: 子智能体类型
        input_data: 输入数据
        expected_output: 期望输出
        
    Returns:
        评估场景对象
    """
    return EvaluationScenario(
        name=name,
        description=description,
        subagent_type=SubagentType(subagent_type),
        input_data=input_data,
        expected_output=expected_output
    )


def create_task_result(
    task_id: str,
    scenario_name: str,
    subagent_type: str,
    success: bool,
    output: Any,
    execution_time: float,
    error: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> TaskResult:
    """
    创建任务结果的便捷函数
    
    Args:
        task_id: 任务ID
        scenario_name: 场景名称
        subagent_type: 子智能体类型
        success: 是否成功
        output: 输出结果
        execution_time: 执行时间
        error: 错误信息
        metadata: 元数据
        
    Returns:
        任务结果对象
    """
    return TaskResult(
        task_id=task_id,
        scenario_name=scenario_name,
        subagent_type=subagent_type,
        success=success,
        output=output,
        execution_time=execution_time,
        error=error,
        metadata=metadata or {}
    )


# ==================== 示例用法 ====================

if __name__ == "__main__":
    # 创建评估器
    evaluator = SubagentEvaluator()
    
    # 创建示例场景
    scenario = create_evaluation_scenario(
        name="代码分析任务",
        description="分析Python代码的复杂度",
        subagent_type="code-analyzer",
        input_data={"code": "def hello(): print('hello')"},
        expected_output={"complexity": "low"}
    )
    
    # 创建示例结果
    result = create_task_result(
        task_id="task-001",
        scenario_name="代码分析任务",
        subagent_type="code-analyzer",
        success=True,
        output={"complexity": "low", "lines": 1},
        execution_time=1.5,
        metadata={"tools_used": ["ast_parser"]}
    )
    
    # 执行评估
    metrics = evaluator.evaluate_scenario(scenario, result)
    
    # 输出结果
    print("评估指标:")
    for key, value in metrics.to_dict().items():
        print(f"  {key}: {value:.4f}")
