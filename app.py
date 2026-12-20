import streamlit as st
from datetime import date

st.set_page_config(
    page_title="AI Team HQ",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: rgba(120,120,120,.07); padding: 12px; border-radius: 12px;}
div[data-testid="stDataFrame"] {border-radius: 10px;}
</style>
""", unsafe_allow_html=True)

st.title("🏢 AI 团队总经理工作台")
st.caption("AI-TEAM-HQ · 个人业务指挥中心 · 第一阶段原型")

with st.sidebar:
    st.header("导航")
    page = st.radio(
        "选择工作区",
        ["总览", "任务中心", "部门架构", "审批与安全"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption(f"系统日期：{date.today().isoformat()}")
    st.caption("当前版本：0.1.0 · 原型")

tasks = [
    {"编号": "HQ-001", "任务": "建立 AI 团队总章程", "部门": "总经理办公室", "优先级": "P1", "状态": "已完成"},
    {"编号": "HQ-002", "任务": "建立团队任务中心", "部门": "总经理办公室", "优先级": "P1", "状态": "已完成"},
    {"编号": "HQ-003", "任务": "检查仓库安全与可见性策略", "部门": "自动化技术部 / 风控部", "优先级": "P0", "状态": "待用户确认"},
    {"编号": "HQ-004", "任务": "规划仓库目录与项目基础文件", "部门": "自动化技术部", "优先级": "P1", "状态": "进行中"},
    {"编号": "HQ-005", "任务": "建立 AI 团队首页 / 总经理工作台原型", "部门": "总经理办公室 / 自动化技术部", "优先级": "P1", "状态": "进行中"},
    {"编号": "HQ-006", "任务": "建立 BAGVANTA 部门工作流清单", "部门": "外贸经营部", "优先级": "P1", "状态": "待办"},
    {"编号": "HQ-007", "任务": "建立 MAINLINE 部门工作流清单", "部门": "金融研究部", "优先级": "P1", "状态": "待办"},
    {"编号": "HQ-008", "任务": "评估低成本自动化方案", "部门": "自动化技术部", "优先级": "P2", "状态": "待办"},
    {"编号": "HQ-009", "任务": "建立每日团队工作汇报模板", "部门": "总经理办公室", "优先级": "P2", "状态": "待办"},
]

departments = [
    ("🧭", "总经理办公室", "任务拆解、优先级、协调与汇报"),
    ("📊", "商业分析部", "市场研究、商业机会与可行性分析"),
    ("🌍", "外贸经营部 · BAGVANTA", "商品、报价、客户、订单与外贸"),
    ("📈", "金融研究部 · MAINLINE", "行情研究、策略观察、模拟交易与复盘"),
    ("📣", "营销推广部", "品牌内容、社媒营销与获客计划"),
    ("🛠️", "自动化技术部", "代码、数据、应用与自动化流程"),
    ("🛡️", "财务与风控部", "预算、成本、毛利、风险与预警"),
]

if page == "总览":
    st.subheader("运营总览")
    completed = sum(t["状态"] == "已完成" for t in tasks)
    active = sum(t["状态"] == "进行中" for t in tasks)
    waiting = sum(t["状态"] == "待用户确认" for t in tasks)
    todo = sum(t["状态"] == "待办" for t in tasks)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("任务总数", len(tasks))
    c2.metric("已完成", completed)
    c3.metric("进行中", active)
    c4.metric("待确认", waiting)

    st.markdown("### 当前重点")
    st.info("先完成工作台基础页面，再逐步接入可持久化任务数据和自动化流程。")
    st.markdown("### 最近任务")
    st.dataframe(tasks, use_container_width=True, hide_index=True)

    st.markdown("### 七个职能部门")
    cols = st.columns(2)
    for i, (icon, name, desc) in enumerate(departments):
        with cols[i % 2]:
            st.markdown(f"**{icon} {name}**")
            st.caption(desc)

elif page == "任务中心":
    st.subheader("任务中心")
    status_filter = st.multiselect(
        "按状态筛选",
        ["待办", "进行中", "待用户确认", "已完成", "已阻塞"],
        default=["待办", "进行中", "待用户确认", "已完成"],
    )
    filtered = [t for t in tasks if t["状态"] in status_filter]
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.caption("当前为原型内置示例数据。下一阶段将接入统一数据文件或数据库，实现任务新增、编辑和状态持久化。")

elif page == "部门架构":
    st.subheader("部门架构")
    for icon, name, desc in departments:
        with st.container(border=True):
            st.markdown(f"**{icon} {name}**")
            st.write(desc)
    st.caption("各部门职责以仓库中的 TEAM_CHARTER.md 为准。")

else:
    st.subheader("审批与安全")
    st.warning("以下操作必须先取得用户明确批准。")
    st.markdown("""
- 对外发送客户邮件、私信、报价、合同或其他承诺
- 发布品牌内容、联系潜在客户或代表品牌公开发言
- 购买服务、付款、广告投放或产生其他费用
- 删除重要数据、覆盖正式文件、修改生产环境或权限
- 任何真实证券交易或涉及真实资金的操作
""")
    st.success("当前 MAINLINE 仅用于研究与模拟交易，不执行真实证券买卖。")
    st.caption("不要把密码、API 密钥、访问令牌、客户隐私或商业机密提交到公开仓库。")

st.divider()
st.caption("AI Team HQ · 由用户掌握最终决策权 · 当前为基础原型，尚未连接数据库或外部自动化服务")
