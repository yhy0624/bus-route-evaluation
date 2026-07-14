# 贡献与开发规范

## 分支策略

`main` 始终保持可运行，禁止直接在 `main` 上开发功能。

每个 GitHub Issue 对应一个短生命周期分支：

```text
feat/12-excel-import
fix/18-circular-route
docs/4-api-guide
chore/2-ci
```

通过 Pull Request 合并到 `main`，优先使用 Squash merge。

## 提交信息

采用 Conventional Commits：

```text
feat: add Excel route importer
fix: reject duplicate stop sequences
test: add Amap response parser cases
docs: describe coordinate system constraints
chore: add GitHub Actions CI
refactor: extract route evaluation service
```

## 本地检查

```powershell
pytest -q
python scripts/run_demo.py
```

## Pull Request 要求

PR 应包含：

- 关联 Issue；
- 改动范围；
- 验收方法；
- 测试结果；
- 数据来源或规则变化；
- 已知限制；
- 涉及界面、地图时提供截图。

不得提交 `.env`、API Key、令牌、真实敏感数据、虚拟环境和缓存。
