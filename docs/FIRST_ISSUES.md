# 第一批 GitHub Issues

先创建以下 8 个 Issue，不要一次铺开全部长期功能。

## Issue 1：仓库初始化与基线验证

- 当前 MVP 推送到 `main`
- README 可按步骤运行
- `pytest -q` 通过
- `python scripts/run_demo.py` 通过
- `.env` 不在 Git 记录中

## Issue 2：启用 GitHub Actions CI

- PR 自动运行 Python 3.11 和 3.12 测试
- 测试失败时 PR 显示失败
- README 增加 CI 说明

## Issue 3：增强 RouteInput 数据校验

- 拒绝重复 sequence
- 拒绝重复的非空 stop_id
- 拒绝连续重复坐标
- 错误消息能定位问题
- 新增测试

## Issue 4：增加 Excel 线路导入

- 提供 Excel 模板字段说明
- 导入线路和有序站点
- 转换为 RouteInput
- 错误定位到行号
- 新增测试与样例

## Issue 5：高德响应解析测试

- 使用本地脱敏 fixture
- 覆盖正常、无结果、缺字段和错误码
- 不包含真实 Key

## Issue 6：线路评价服务拆分

- 距离、站距、形态和评分职责清晰
- API 路由不包含计算逻辑
- 现有行为不回归

## Issue 7：规则文件 Schema 校验

- 验证缺字段、错误类型和阈值冲突
- 明确错误消息
- 规则版本进入评价结果
- 新增测试

## Issue 8：GIS 300/500 米缓冲区

- 使用适当投影进行米制缓冲
- 输出各站点及合并覆盖面
- 可导出 GeoJSON
- 明确 GCJ-02 限制
- 新增空间计算测试
