from __future__ import annotations

from app.schemas import EvaluationResult


def build_markdown_report(result: EvaluationResult) -> str:
    metric_rows = "\n".join(
        f"| {metric.name} | {metric.value if metric.value is not None else '无法计算'} | "
        f"{metric.unit} | {metric.status} | {metric.explanation} |"
        for metric in result.metrics
    )

    if result.issues:
        issue_sections = "\n\n".join(
            (
                f"### {index}. {issue.location}\n\n"
                f"- 问题类型：{issue.issue_type}\n"
                f"- 严重程度：{issue.severity}\n"
                f"- 判断：{issue.description}\n"
                f"- 建议：{issue.recommendation}"
            )
            for index, issue in enumerate(result.issues, start=1)
        )
    else:
        issue_sections = "在当前有限指标和规则范围内，未识别出明确异常。"

    limitations = "\n".join(f"- {item}" for item in result.limitations)

    return f"""# {result.route.city}{result.route.route_name}工程评价初步报告

## 1. 评价对象

- 城市：{result.route.city}
- 线路：{result.route.route_name}
- 方向：{result.route.direction}
- 站点数量：{result.route.stop_count}
- 坐标体系：{result.route.coordinate_system}
- 数据来源：{result.route.source}
- 规则版本：{result.rule_version}

## 2. 综合结果

- 综合得分：**{result.score}**
- 初步等级：**{result.grade}**

该得分只反映当前首版规则包含的线路形态和站距指标，不等同于完整公交线路工程评价结论。

## 3. 指标结果

| 指标 | 数值 | 单位 | 状态 | 说明 |
|---|---:|---|---|---|
{metric_rows}

## 4. 主要问题与优化方向

{issue_sections}

## 5. 评价限制

{limitations}

## 6. 后续补充数据建议

建议补充真实线路轨迹、发车班次、GPS运行时间、刷卡或断面客流、人口与就业栅格、土地利用、轨道站点和其他公交线路数据，再开展覆盖、衔接、重复系数、供需匹配和运营效率评价。
"""
