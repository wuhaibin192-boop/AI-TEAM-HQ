# AI-TEAM-HQ

个人 AI 商业总部（Personal AI Business Headquarters）。

## 当前项目

- `app.py`：Streamlit 总经理工作台原型
- `requirements.txt`：应用运行依赖
- `TEAM_CHARTER.md`：AI 团队总章程
- `TASK_BOARD.md`：团队任务中心
- `docs/`：项目技术文档

## 本地运行

建议使用 Python 3.10 或更新版本：

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 当前阶段说明

当前工作台为第一阶段原型，使用内置示例任务数据，尚未连接数据库、GitHub 自动同步或外部业务系统。后续将逐步加入持久化任务管理、部门工作流和自动化能力。

## 安全

本仓库目前为公开仓库。请勿提交密码、API 密钥、访问令牌、客户隐私、报价底价或其他商业机密。需要保存的秘密配置应使用部署平台的 Secrets / 环境变量功能。
