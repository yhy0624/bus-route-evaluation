# AGENTS.md

## 项目目标

本仓库开发“公交线路工程评价系统”。系统接收线路名称、站点、线路轨迹或文件数据，
通过确定性 GIS 与规则计算生成可复核的指标、问题清单、地图和工程报告。

## 核心工程原则

- 数值指标必须由 Python、GIS 或数据库函数计算，不得由大模型猜测。
- 每个关键结论必须能追溯到输入数据、计算方法、规则版本和证据。
- 数据不足时必须输出限制，不得生成不存在的客流、班次或运营数据。
- 高德公交数据默认标记为 GCJ-02，不得与 WGS84/CGCS2000 图层直接混用。
- Provider、指标计算、规则、报告和界面保持解耦。
- 不在代码、测试、日志或提交历史中写入 API Key、令牌或真实敏感数据。
- 不进行与当前 Issue 无关的重构。

## 技术栈

- Python 3.11/3.12
- FastAPI
- Streamlit
- Pydantic
- GeoPandas / Shapely / pyproj
- Folium
- YAML 规则
- pytest
- 后续引入 PostgreSQL/PostGIS

## 目录职责

- `app/schemas.py`：领域数据结构和输入输出校验。
- `app/providers/`：外部线路、地图和开放数据适配器。
- `app/metrics.py`：确定性指标计算。
- `app/rules.py`：规则加载、验证和版本控制。
- `app/report.py`：基于结构化结果生成报告。
- `app/map_service.py`：地图和空间图层输出。
- `app/routers/`：FastAPI 路由，不承载复杂业务逻辑。
- `frontend/`：Streamlit 原型界面。
- `rules/`：版本化评价规则。
- `tests/`：单元和集成测试。
- `docs/`：架构、决策和开发计划。

## 开发流程

1. 开始任务前阅读 Issue、README、相关模块和测试。
2. 一项 Issue 使用一个分支：
   - `feat/<issue>-<topic>`
   - `fix/<issue>-<topic>`
   - `docs/<issue>-<topic>`
   - `chore/<issue>-<topic>`
3. 先说明改动计划，再修改代码。
4. 新增或修改行为时必须补充测试。
5. 运行 `pytest -q` 和 `python scripts/run_demo.py`。
6. 检查 `git diff`，确认无密钥、缓存和无关改动。
7. 提交信息遵循 Conventional Commits。

## 完成标准

- 满足 Issue 验收标准；
- 输入校验和错误信息清晰；
- 自动化测试通过；
- 文档或示例已更新；
- 没有提交 `.env`、密钥、缓存、构建产物；
- PR 描述包含改动、验证方法、限制和后续事项；
- 外部数据来源、坐标系和获取时间有记录。

## Review guidelines

- 检查是否存在大模型参与数值计算或无证据结论；
- 检查坐标系是否明确且处理一致；
- 检查 API Key、个人信息或敏感数据泄露；
- 检查指标公式、单位、阈值和规则版本是否可追溯；
- 检查环线、缺失 shape、重复站名、空数据和外部 API 失败；
- 检查路由层是否包含复杂业务逻辑；
- 检查新行为是否有测试；
- 检查是否混入当前 Issue 之外的修改。
