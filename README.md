# 公交线路工程评价 MVP

这是“公交评价智能体”的第一阶段可运行骨架。首版坚持：

- 指标由确定性 Python 程序计算；
- 阈值和扣分规则放在 YAML 中；
- 大模型暂不参与数值计算；
- 数据不足时明确输出限制；
- 高德公交查询作为可选数据入口；
- Streamlit 用于快速交互，FastAPI 用于服务化。

## 首版已实现

1. 手工输入或 JSON 导入公交线路与站点；
2. 高德公交线路关键字查询适配器；
3. 站点顺序和坐标校验；
4. 相邻站距计算；
5. 线路长度估算；
6. 起终点直线距离；
7. 非直线系数；
8. 异常站距识别；
9. 规则评分及问题清单；
10. 交互地图；
11. Markdown 初步评价报告；
12. FastAPI 接口和自动接口文档；
13. 基础单元测试；
14. Docker Compose 启动方式。

> 注意：当线路没有真实 shape/polyline 时，线路长度按相邻站点直线连接估算，
> 不能代替实际道路里程。高德坐标通常为 GCJ-02，不应与 WGS84 图层直接叠加。

## 本地运行

建议 Python 3.11 或 3.12。

### 1. 创建虚拟环境

Windows PowerShell：

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux：

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

Windows：

```powershell
Copy-Item .env.example .env
```

没有高德 Key 也可以运行示例线路。需要在线查询时，在 `.env` 中填写：

```env
AMAP_WEB_SERVICE_KEY=你的高德Web服务Key
```

### 4. 启动 FastAPI

```bash
uvicorn app.main:app --reload --port 8000
```

接口文档：

```text
http://127.0.0.1:8000/docs
```

### 5. 启动 Streamlit

另开一个终端：

```bash
streamlit run frontend/streamlit_app.py
```

默认地址：

```text
http://localhost:8501
```

## 命令行演示

```bash
python scripts/run_demo.py
```

## 测试

```bash
pytest -q
```

## Docker Compose

```bash
docker compose up --build
```

- Streamlit：http://localhost:8501
- FastAPI：http://localhost:8000/docs

## API 示例

```bash
curl http://127.0.0.1:8000/health
```

```bash
curl -X POST http://127.0.0.1:8000/api/v1/evaluations \
  -H "Content-Type: application/json" \
  --data-binary @data/sample_route.json
```

```bash
curl "http://127.0.0.1:8000/api/v1/routes/amap/search?city=北京&keywords=1路"
```

## 下一阶段

1. GCJ-02 / WGS84 / CGCS2000 坐标处理；
2. Excel、GTFS、GeoJSON 导入；
3. 真实线路 shape 与道路匹配；
4. 轨道站、POI、人口栅格空间分析；
5. 300 米和 500 米覆盖计算；
6. PostGIS 数据库；
7. Word/PDF 模板；
8. 标准与历史报告知识库；
9. OpenAI Structured Outputs；
10. Agent 工具编排和自动质量校验。
