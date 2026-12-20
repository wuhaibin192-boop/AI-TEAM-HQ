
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
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
[data-testid="stMetric"] {
    background: rgba(120,120,120,.07);
    padding: 14px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.title("🏢 AI 团队总经理工作台")
st.caption("AI-TEAM-HQ · 个人 AI 商业总部 · Version 0.2.0")

# =========================
# 部门架构
# =========================

departments = [
    ("🧭", "总经理办公室", "任务调度、战略规划、团队协调"),
    ("📊", "商业分析部", "市场研究、商业机会、竞争分析"),
    ("🌍", "外贸经营部 BAGVANTA", "产品、报价、客户、订单"),
    ("📈", "金融研究部 MAINLINE", "A股研究、策略分析、模拟交易"),
    ("📣", "营销推广部", "品牌建设、Facebook、海外获客"),
    ("🛠️", "自动化技术部", "程序开发、数据、自动化"),
    ("🛡️", "财务与风控部", "成本、预算、利润、风险"),
]

# =========================
# 当前任务
# =========================

tasks = [
    {
        "编号": "HQ-001",
        "任务": "建立AI团队总章程",
        "部门": "总经理办公室",
        "优先级": "P1",
        "状态": "已完成",
    },
    {
        "编号": "HQ-002",
        "任务": "建立团队任务中心",
        "部门": "总经理办公室",
        "优先级": "P1",
        "状态": "已完成",
    },
    {
        "编号": "HQ-003",
        "任务": "检查仓库安全与可见性",
        "部门": "自动化技术部",
        "优先级": "P0",
        "状态": "待用户确认",
    },
    {
        "编号": "HQ-004",
        "任务": "建立项目基础文件",
        "部门": "自动化技术部",
        "优先级": "P1",
        "状态": "已完成",
    },
    {
        "编号": "HQ-005",
        "任务": "建立总经理工作台原型",
        "部门": "总经理办公室",
        "优先级": "P1",
        "状态": "已完成（原型）",
    },
    {
        "编号": "HQ-006",
        "任务": "建立BAGVANTA工作流程",
        "部门": "外贸经营部",
        "优先级": "P1",
        "状态": "待办",
    },
    {
        "编号": "HQ-007",
        "任务": "建立MAINLINE工作流程",
        "部门": "金融研究部",
        "优先级": "P1",
        "状态": "待办",
    },
    {
        "编号": "HQ-008",
        "任务": "评估低成本自动化方案",
        "部门": "自动化技术部",
        "优先级": "P2",
        "状态": "待办",
    },
    {
        "编号": "HQ-009",
        "任务": "建立每日团队工作汇报",
        "部门": "总经理办公室",
        "优先级": "P2",
        "状态": "待办",
    },
]

# =========================
# 左侧导航
# =========================

with st.sidebar:
    st.title("AI TEAM HQ")

    page = st.radio(
        "工作区域",
        [
            "总经理驾驶舱",
            "团队任务中心",
            "部门管理",
            "审批与风控",
            "系统说明",
        ],
    )

    st.divider()
    st.caption("系统日期")
    st.write(date.today().isoformat())
    st.caption("当前版本：0.2.0")

# =========================
# 总经理驾驶舱
# =========================

if page == "总经理驾驶舱":

    st.header("总经理驾驶舱")

    completed = sum(
        t["状态"].startswith("已完成") for t in tasks
    )
    active = sum(
        t["状态"] == "进行中" for t in tasks
    )
    waiting = sum(
        t["状态"] == "待用户确认" for t in tasks
    )
    pending = sum(
        t["状态"] == "待办" for t in tasks
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("任务总数", len(tasks))
    c2.metric("已完成", completed)
    c3.metric("进行中", active)
    c4.metric("待确认", waiting)

    st.divider()

    st.subheader("当前经营重点")

    st.info(
        "第一阶段：完成AI团队基础设施，"
        "建立总经理工作台，再逐步接入各业务部门。"
    )

    st.subheader("任务进度")

    st.write(f"已完成：{completed}")
    st.progress(completed / len(tasks))

    st.write(f"待办：{pending}")
    st.write(f"进行中：{active}")
    st.write(f"等待用户确认：{waiting}")

    st.divider()

    st.subheader("七大职能部门")

    for icon, name, desc in departments:
        with st.container(border=True):
            st.markdown(f"### {icon} {name}")
            st.caption(desc)

# =========================
# 团队任务中心
# =========================

elif page == "团队任务中心":

    st.header("团队任务中心")

    statuses = [
        "待办",
        "进行中",
        "待用户确认",
        "已完成",
        "已完成（原型）",
        "已阻塞",
    ]

    selected = st.multiselect(
        "筛选任务状态",
        statuses,
        default=statuses,
    )

    filtered = [
        t for t in tasks
        if t["状态"] in selected
    ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "当前版本使用内置示例数据，"
        "尚未接入数据库。后续版本将支持任务新增、"
        "修改、保存和自动分配。"
    )

# =========================
# 部门管理
# =========================

elif page == "部门管理":

    st.header("部门管理")

    for icon, name, desc in departments:

        with st.container(border=True):
            st.subheader(f"{icon} {name}")
            st.write(desc)

    st.info(
        "各部门的具体职责以 TEAM_CHARTER.md "
        "团队总章程为准。"
    )

# =========================
# 审批与风控
# =========================

elif page == "审批与风控":

    st.header("审批与风控")

    st.warning("以下事项必须取得用户明确批准：")

    approvals = [
        "向客户发送邮件、报价和合同",
        "发布Facebook及其他社交媒体内容",
        "联系海外客户或代表品牌公开发言",
        "购买服务、支付费用和广告投放",
        "删除重要数据或修改正式系统",
        "任何真实证券交易",
    ]

    for item in approvals:
        st.markdown(f"- {item}")

    st.divider()

    st.success(
        "MAINLINE当前仅用于市场研究和模拟交易，"
        "不执行真实证券买卖。"
    )

    st.info(
        "所有自动化必须遵守最小权限原则，"
        "不得擅自对外承诺或产生费用。"
    )

# =========================
# 系统说明
# =========================

elif page == "系统说明":

    st.header("系统说明")

    st.markdown("""
    ### AI Team HQ

    个人AI商业管理总部。

    当前规划：

    1. AI总经理：统一调度团队任务。
    2. 商业分析部：研究商业机会。
    3. BAGVANTA：全球箱包批发业务。
    4. MAINLINE：A股智能研究系统。
    5. 营销推广部：品牌和海外营销。
    6. 自动化技术部：开发和维护系统。
    7. 财务与风控部：预算和风险管理。

    ### 当前技术状态

    - 前端：Streamlit
    - 语言：Python
    - 当前数据：内置示例任务
    - 数据库：尚未接入
    - 自动化：尚未接入

    后续逐步接入数据库、AI模型、
    外部业务数据和自动化工作流。
    """)

st.divider()

st.caption(
    "AI TEAM HQ · 用户拥有最终决策权 · Version 0.2.0"
)
