from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import httpx
import streamlit as st
from streamlit_folium import st_folium

from app.map_service import build_route_map
from app.metrics import evaluate_route
from app.schemas import AmapRouteCandidate, EvaluationResult, RouteInput

SAMPLE_FILE = ROOT / "data" / "sample_route.json"
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="公交线路工程评价 MVP", layout="wide")
st.title("公交线路工程评价 MVP")
st.caption("首版：线路形态、站距、非直线系数、规则评分、地图和初步报告。")

if "route_payload" not in st.session_state:
    st.session_state.route_payload = json.loads(
        SAMPLE_FILE.read_text(encoding="utf-8")
    )
if "evaluation" not in st.session_state:
    st.session_state.evaluation = None

tab_input, tab_amap = st.tabs(["示例与 JSON 输入", "高德线路搜索"])

with tab_input:
    st.subheader("线路数据")
    payload_text = st.text_area(
        "Route JSON",
        value=json.dumps(
            st.session_state.route_payload, ensure_ascii=False, indent=2
        ),
        height=450,
    )

    col_run, col_reset = st.columns(2)
    with col_run:
        run_clicked = st.button(
            "运行评价", type="primary", use_container_width=True
        )
    with col_reset:
        reset_clicked = st.button("恢复示例", use_container_width=True)

    if reset_clicked:
        st.session_state.route_payload = json.loads(
            SAMPLE_FILE.read_text(encoding="utf-8")
        )
        st.session_state.evaluation = None
        st.rerun()

    if run_clicked:
        try:
            payload = json.loads(payload_text)
            route = RouteInput.model_validate(payload)
            st.session_state.route_payload = payload

            try:
                response = httpx.post(
                    f"{API_BASE_URL}/api/v1/evaluations",
                    json=payload,
                    timeout=30,
                )
                response.raise_for_status()
                result = EvaluationResult.model_validate(response.json())
                st.success("已通过 FastAPI 完成评价。")
            except Exception:
                result = evaluate_route(route)
                st.warning("FastAPI 未连接，已切换为本地计算。")

            st.session_state.evaluation = result.model_dump()
        except Exception as exc:
            st.error(f"输入或计算失败：{exc}")

with tab_amap:
    st.subheader("按城市和线路名称查询")
    st.info(
        "需要在 API 服务的 .env 中配置 AMAP_WEB_SERVICE_KEY。"
        "高德返回坐标通常为 GCJ-02。"
    )

    city = st.text_input("城市", value="北京")
    keywords = st.text_input("线路名称", value="1路")

    if st.button("搜索高德线路"):
        try:
            response = httpx.get(
                f"{API_BASE_URL}/api/v1/routes/amap/search",
                params={"city": city, "keywords": keywords},
                timeout=30,
            )
            response.raise_for_status()
            candidates = [
                AmapRouteCandidate.model_validate(item)
                for item in response.json()
            ]
            st.session_state["amap_candidates"] = [
                item.model_dump() for item in candidates
            ]
        except Exception as exc:
            st.error(f"搜索失败：{exc}")

    candidates_data = st.session_state.get("amap_candidates", [])
    if candidates_data:
        labels = [
            f"{item['name']}｜{item.get('start_stop')} → "
            f"{item.get('end_stop')}｜{len(item['stops'])}站"
            for item in candidates_data
        ]
        selected_index = st.selectbox(
            "候选线路",
            range(len(labels)),
            format_func=lambda index: labels[index],
        )
        selected = AmapRouteCandidate.model_validate(
            candidates_data[selected_index]
        )
        st.json(selected.model_dump(), expanded=False)

        if st.button("载入该线路并评价", type="primary"):
            route = selected.to_route_input(city)
            st.session_state.route_payload = route.model_dump(mode="json")
            st.session_state.evaluation = evaluate_route(route).model_dump()
            st.rerun()

result_data = st.session_state.evaluation

if result_data:
    result = EvaluationResult.model_validate(result_data)
    route = RouteInput.model_validate(st.session_state.route_payload)

    st.divider()
    st.subheader("评价结果")

    col_score, col_grade, col_stops, col_issues = st.columns(4)
    col_score.metric("综合得分", result.score)
    col_grade.metric("初步等级", result.grade)
    col_stops.metric("站点数量", result.route.stop_count)
    col_issues.metric("问题数量", len(result.issues))

    metric_table = [
        {
            "指标": item.name,
            "数值": item.value,
            "单位": item.unit,
            "状态": item.status,
            "说明": item.explanation,
        }
        for item in result.metrics
    ]
    st.dataframe(metric_table, use_container_width=True, hide_index=True)

    left, right = st.columns([3, 2])
    with left:
        st.markdown("### 线路地图")
        route_map = build_route_map(route, result)
        st_folium(route_map, width=None, height=560)

    with right:
        st.markdown("### 问题清单")
        if result.issues:
            for issue in result.issues:
                with st.expander(f"{issue.severity.upper()}｜{issue.location}"):
                    st.write(issue.description)
                    st.write("建议：", issue.recommendation)
                    st.json(issue.evidence)
        else:
            st.success("当前规则范围内未识别出明确异常。")

        st.markdown("### 限制")
        for item in result.limitations:
            st.write(f"- {item}")

    st.markdown("### 初步报告")
    st.markdown(result.report_markdown)
    st.download_button(
        "下载 Markdown 报告",
        data=result.report_markdown.encode("utf-8"),
        file_name=f"{result.route.city}_{result.route.route_name}_初步评价报告.md",
        mime="text/markdown",
    )
