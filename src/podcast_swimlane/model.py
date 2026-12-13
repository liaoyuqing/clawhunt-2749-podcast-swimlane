"""S1-BP-018 播客生产发布与听众转化 —— 流程模型（单一事实源）。

泳道、步骤、连线、节目状态、阶段与转化漏斗指标全部定义在本模块；
diagram/ 下的 Mermaid 与 drawio 由本模块生成，SVG/PNG/PDF 由 render.py 按同一坐标系渲染，
docs/ 下的表格由 tests 与本模块逐行比对，避免图文与文档漂移。
"""

from __future__ import annotations

from dataclasses import dataclass

TITLE = "创始人播客生产发布与听众转化流程泳道图"
SUBTITLE = "S1-BP-018 · 7 条岗位泳道 · 29 个步骤 · 2 个排他网关 · 10 个节目状态 · 2 个定时事件 · 1 个子流程"
VERSION = "r1"
FOOTER = (
    "修订来源：初版，依据订单原文与统一技术约定；尚未收到访谈纪要或 SOP 卡片，"
    "S1-INT（调研与访谈工具）以接口桩先行，见 docs/07-revisions.md。"
    "图中示例节目、企业与嘉宾均为虚构，不含真实个人信息；AI 不计算任何金额。"
)


def L(*parts: str) -> str:
    """按行拼接多行标题，保证图、Mermaid、drawio、文档用同一份换行。"""
    return chr(10).join(parts)


@dataclass(frozen=True)
class Lane:
    key: str
    name: str
    duty: str


LANES = (
    Lane("M", "内容负责人（制片）", "立项、录制、校对与发布把关"),
    Lane("O", "运营", "选题来源、后期、发布与回收"),
    Lane("S", "会员经理", "会员企业关系、嘉宾邀约、线索初筛"),
    Lane("G", "嘉宾（会员企业代表／外部嘉宾）", "档期确认、录制参与、审阅删敏"),
    Lane("A", "管理层", "选题评审决策、对外表述终审"),
    Lane("I", "员工 AI 助手", "转写、章节轴、shownotes、金句卡"),
    Lane("P", "会员空间平台", "选题池、复核队列、排期、留资、线索"),
)

LANE_BY_KEY = {lane.key: lane for lane in LANES}

# 节点类型：start 起点 / end 终点 / task 步骤 / gateway 排他网关 /
# queue 复核队列 / timer 定时事件 / subprocess 子流程


@dataclass(frozen=True)
class Node:
    nid: str
    lane: str
    band: int
    col: int
    kind: str
    title: str
    state: str
    inputs: str
    outputs: str
    systems: str
    note: str = ""
    ac: str = ""


NODES = (
    Node(
        "ST", "O", 1, 0, "start",
        L("起点", "选题来源触发"),
        "",
        "会员需求、活动热点、会员企业故事",
        "候选选题线索",
        "CRM 会员数据中台、活动台账",
        note="三条来源各留记录，不允许口头指定选题",
    ),
    Node(
        "O1", "O", 1, 1, "task",
        L("O1 选题卡", "采集与录入"),
        "",
        "会员需求记录、活动热点清单、会员企业故事线索",
        "《选题卡》候选：主题、来源、目标听众、时效",
        "CRM 会员数据中台、知识库与 SOP 工作台、S1-INT 接口桩",
        note="来源字段必填，缺来源不得进池",
        ac="AC1",
    ),
    Node(
        "P1", "P", 1, 2, "task",
        L("P1 选题池登记", "状态＝选题中"),
        "选题中",
        "《选题卡》候选",
        "选题池记录（状态：选题中）",
        "会员空间平台 · 选题池",
        note="搁置件留池并记录搁置原因与重评月份",
        ac="AC1",
    ),
    Node(
        "O2", "O", 1, 3, "task",
        L("O2 评审会材料", "与排期"),
        "",
        "选题池当月候选",
        "评审包：选题卡、产能占位、建议时点",
        "知识库与 SOP 工作台",
        note="材料提前 3 个工作日发管理层",
        ac="AC1",
    ),
    Node(
        "A1", "A", 1, 4, "gateway",
        L("A1 月度选题评审", "◆排他网关 1：立项／搁置"),
        "选题中 → 已立项（立项）",
        "评审包",
        "立项决议或搁置原因",
        "管理驾驶舱 · 决策记录",
        note="二选一，不允许既立项又搁置；闸门条件见 docs/03",
        ac="AC1",
    ),
    Node(
        "M1", "M", 1, 5, "task",
        L("M1 立项：", "制片立项单"),
        "已立项",
        "立项决议",
        "立项单：主题、目标听众、排期、责任人",
        "知识库与 SOP 工作台",
        note="金额口径由人工在工单维护，AI 不计算金额",
        ac="AC1",
    ),
    Node(
        "S1", "S", 1, 6, "task",
        L("S1 嘉宾候选", "盘点"),
        "",
        "会员企业库（行业、故事标签、合作历史）",
        "嘉宾候选名单 3 至 5 位（含企业代表与外部嘉宾）",
        "CRM 会员数据中台",
        note="会员企业嘉宾优先，外部嘉宾需说明理由",
        ac="AC1",
    ),
    Node(
        "S2", "S", 1, 7, "task",
        L("S2 嘉宾邀约", "状态＝邀约中"),
        "已立项 → 邀约中",
        "嘉宾候选名单",
        "邀约记录与初步意向",
        "CRM 会员数据中台 · 活动记录",
        note="会员经理协助联系会员企业嘉宾；5 个工作日内首轮反馈",
        ac="AC1",
    ),
    Node(
        "S3", "S", 1, 8, "task",
        L("S3 录音与发布", "授权签署"),
        "邀约中 → 待录制",
        "邀约确认",
        "授权记录：电子签或邮件确认，附存证编号",
        "知识库与 SOP 工作台 · 授权台账",
        note="缺授权不得录制；要点见 docs/06-guest-authorization.md",
        ac="AC1",
    ),
    Node(
        "G1", "G", 1, 9, "task",
        L("G1 档期与", "背景资料确认"),
        "",
        "邀约与提纲草案",
        "档期确认、企业背景资料包",
        "会员企业联系人（线下／企业微信）",
        note="背景资料用于提纲，涉及未公开经营的资料不进知识库",
    ),
    Node(
        "M2", "M", 1, 10, "task",
        L("M2 录制前准备", "提纲·问题清单"),
        "",
        "背景资料包、立项单",
        "录制提纲、问题清单、敏感话题提示",
        "知识库与 SOP 工作台",
        note="提纲经嘉宾确认后再录，避免现场返工",
    ),
    Node(
        "M3", "M", 1, 11, "task",
        L("M3 录制", "主持与录音"),
        "待录制 → 后期中",
        "提纲、嘉宾到场",
        "原始音频、场记（发言人与时间点）",
        "录音设备、素材库",
        note="录制不直接对外直播；素材按节目编号归档",
    ),
    Node(
        "G2", "G", 1, 11, "task",
        L("G2 录制参与", "本人或授权代表"),
        "",
        "到场（本人或授权代表）",
        "口述内容、素材确认",
        "—",
        note="授权代表须在 S3 授权书中列明",
    ),
    Node(
        "O3", "O", 1, 12, "task",
        L("O3 后期剪辑", "与混音"),
        "后期中",
        "原始音频、场记",
        "成片音频（母带）、剪辑时间轴标记",
        "素材库、音频平台后台上传位",
        note="剪辑 5 个工作日内交付；删除段落在场记留痕",
    ),
    Node(
        "I1", "I", 1, 13, "task",
        L("I1 转写与", "章节时间轴"),
        "",
        "成片音频",
        "文字稿初稿、章节时间轴（含置信度标注）",
        "员工 AI 助手（内部模型网关）",
        note="AI 只产出草稿；不计算金额，不直接对外发送",
        ac="AC2",
    ),
    Node(
        "I2", "I", 1, 14, "task",
        L("I2 shownotes", "与金句卡草稿"),
        "",
        "文字稿初稿、成片音频",
        "shownotes 草稿、金句卡片草稿（带时间戳出处）",
        "员工 AI 助手（内部模型网关）",
        note="四类草稿一并入复核队列，不单独外发",
        ac="AC2",
    ),
    Node(
        "P2", "P", 2, 0, "queue",
        L("P2 复核队列", "（稿件待复核）"),
        "后期中 → 待审核",
        "AI 四类草稿：文字稿、shownotes、章节轴、金句卡",
        "待复核任务单（按节目聚合，含草稿版本号）",
        "会员空间平台 · 内容复核队列",
        note="不得直接对外发送：队列内仅内容负责人、制片与管理层可见",
        ac="AC2",
    ),
    Node(
        "M4", "M", 2, 1, "task",
        L("M4 内容负责人", "校对"),
        "待审核",
        "待复核任务单",
        "校对稿、修改说明（事实、口径、敏感表述）",
        "知识库与 SOP 工作台",
        note="AI 草稿不得原文直发；逐句核对时间戳与引述",
        ac="AC2",
    ),
    Node(
        "G3", "G", 2, 2, "gateway",
        L("G3 嘉宾审阅并删敏", "◆排他网关 2：同意／要求修改"),
        "待审核 → 待嘉宾确认",
        "校对稿、金句卡、章节轴",
        "同意结论或修改清单（含需删除段落）",
        "送审链接（7 日内有效）、会员企业联系人",
        note="删除项与理由留痕；未回复按超时升级会员经理",
        ac="AC1",
    ),
    Node(
        "A2", "A", 2, 3, "task",
        L("A2 对外表述", "终审"),
        "待审核（终审）",
        "嘉宾同意稿",
        "终审结论：可发布或退回",
        "管理驾驶舱 · 终审记录",
        note="条件分支：仅涉及对外表述（行业判断、合作表述）才走",
    ),
    Node(
        "P3", "P", 2, 4, "task",
        L("P3 发布排期", "状态＝已排期"),
        "待审核 → 已排期",
        "终审通过稿、封面与元数据",
        "排期单：三端时间点、报名入口配置、上架校验项",
        "会员空间平台 · 发布调度",
        note="报名入口链接在排期阶段预配置，O6 只做生效确认",
    ),
    Node(
        "O4", "O", 2, 5, "task",
        L("O4 多平台发布", "状态＝已发布"),
        "已排期 → 已发布",
        "排期单、成片音频、shownotes 定稿",
        "上线链接：音频平台、官网节目页、公众号",
        "音频平台后台、官网、公众号后台",
        note="三端链接回填排期单；发布时间即 T0",
        ac="AC3",
    ),
    Node(
        "O5", "O", 2, 6, "task",
        L("O5 文字稿与标签", "入知识库"),
        "",
        "校对稿、标签体系",
        "知识库条目：节目、嘉宾（虚构示例）、主题标签",
        "知识库与 SOP 工作台",
        note="只入已发布节目；未发布稿不进知识库",
    ),
    Node(
        "O6", "O", 2, 7, "task",
        L("O6 引导语与", "报名入口生效确认"),
        "",
        "shownotes 引导语、报名链接",
        "入口可用性确认：三端链接一致、表单可提交",
        "会员空间平台 · 报名入口、微信小程序",
        note="T0 当天完成；失败回退 P3 重配",
    ),
    Node(
        "P4", "P", 2, 8, "task",
        L("P4 官网／小程序", "留资表单"),
        "",
        "听众提交（表单或小程序报名）",
        "留资记录：来源节目、渠道标签、条款勾选、提交时间",
        "官网节目页、微信小程序会员端",
        note="条款勾选未通过不计入有效留资",
        ac="AC4",
    ),
    Node(
        "S4", "S", 2, 9, "task",
        L("S4 留资线索", "初筛与归属"),
        "",
        "留资记录",
        "有效线索：去重、可触达、归属会员企业或新企业",
        "资源对接与商机流转 · 线索池",
        note="48 小时内完成初筛；无效留资须写明原因",
        ac="AC4",
    ),
    Node(
        "P5", "P", 2, 10, "task",
        L("P5 线索写入", "招商线索表"),
        "",
        "有效线索",
        "招商线索单、派发记录（责任人、时限）",
        "资源对接与商机流转、招商业务员工作台",
        note="线索单必带来源节目，便于回溯内容质量",
        ac="AC4",
    ),
    Node(
        "SP1", "P", 2, 11, "subprocess",
        L("SP1 子流程", "招商接待与参观流程"),
        "线索阶段（子流程内状态不回写节目状态）",
        "招商线索单",
        "接待／参观记录回填（是否到访、意向等级）",
        "招商业务员工作台（子流程）",
        note="留资到线索的衔接用子流程符号指向招商接待与参观流程",
        ac="AC4",
    ),
    Node(
        "O7", "O", 2, 10, "timer",
        L("O7 定时数据回收", "T+7 天"),
        "已发布（跟踪中）",
        "已发布节目",
        "T+7 快照：播放量、官网访问、留资数",
        "管理驾驶舱 · 指标快照",
        note="定时事件，非人工触发；缺数标缺不估算",
        ac="AC3",
    ),
    Node(
        "O8", "O", 2, 11, "timer",
        L("O8 定时回收与归档", "T+30 天·状态＝已下架"),
        "已发布 → 已下架",
        "T+7 快照、T+30 数据",
        "T+30 报告、归档记录（只读）",
        "管理驾驶舱 · 归档",
        note="定时事件；归档后节目与数据只读",
        ac="AC3",
    ),
    Node(
        "N1", "I", 2, 0, "note",
        L("AI 草稿不得", "直接对外发送"),
        "",
        "四类草稿：文字稿、shownotes、章节轴、金句卡",
        "仅复核队列可见，需人工校对后才能外发",
        "内容复核队列",
        note="硬规则：草稿不自动外发，校对、嘉宾确认、终审通过后方可发布",
        ac="AC2",
    ),
    Node(
        "ED", "O", 2, 12, "end",
        L("终点", "发布后 30 天回收完成"),
        "已下架",
        "T+30 报告",
        "流程结束（数据归档）",
        "管理驾驶舱",
        note="流程终点：30 天数据回收完成并归档",
    ),
)

NODE_BY_ID = {node.nid: node for node in NODES}


@dataclass(frozen=True)
class Edge:
    src: str
    dst: str
    label: str = ""
    kind: str = "flow"  # flow / back / bypass / timer


EDGES = (
    Edge("ST", "O1"),
    Edge("O1", "P1", "录入选题卡"),
    Edge("P1", "O2", "当月候选"),
    Edge("O2", "A1", "评审包"),
    Edge("A1", "M1", "立项"),
    Edge("A1", "P1", "搁置·回池", "back"),
    Edge("M1", "S1", "立项单"),
    Edge("S1", "S2", "候选名单"),
    Edge("S2", "S3", "有意向"),
    Edge("S3", "G1", "授权已签"),
    Edge("G1", "M2", "档期与资料"),
    Edge("M2", "M3", "提纲就绪"),
    Edge("M2", "G2", "到场参与"),
    Edge("M3", "O3", "录制完成"),
    Edge("G2", "O3", "素材确认"),
    Edge("O3", "I1", "音频与场记"),
    Edge("I1", "I2", "文字稿初稿"),
    Edge("I1", "P2", "文字稿入队"),
    Edge("I2", "P2", "草稿入队"),
    Edge("P2", "N1", "不得直接对外发送", "note"),
    Edge("P2", "M4", "待复核"),
    Edge("M4", "G3", "送审稿"),
    Edge("G3", "A2", "同意·涉及对外表述"),
    Edge("G3", "P3", "同意·不涉及", "bypass"),
    Edge("G3", "M4", "要求修改·退回", "back"),
    Edge("A2", "P3", "终审通过"),
    Edge("P3", "O4", "到点发布"),
    Edge("O4", "O5", "发布完成"),
    Edge("O5", "O6", "文字稿入库"),
    Edge("O6", "P4", "报名入口就位"),
    Edge("P4", "S4", "留资提交"),
    Edge("S4", "P5", "有效线索"),
    Edge("P5", "SP1", "子流程移交"),
    Edge("O4", "O7", "定时 T+7 天", "timer"),
    Edge("O4", "O8", "定时 T+30 天", "timer"),
    Edge("O7", "O8", "继续跟踪", "timer"),
    Edge("O8", "ED", "回收完成"),
)

# 节目状态枚举（10 个，顺序与订单原文一致）

WALK_STATES = ("选题中", "已立项", "邀约中", "待录制", "后期中", "待审核", "待嘉宾确认", "已排期", "已发布", "已下架")


@dataclass(frozen=True)
class State:
    key: str
    name: str
    meaning: str
    enter: str
    leave: str
    systems: str


STATES = (
    State("pool", "选题中", "已入选题池、未立项；可被月度评审再次取出", "P1 选题池登记", "A1 立项（→已立项）或继续搁置", "会员空间平台 · 选题池"),
    State("approved", "已立项", "立项单已下达、制片启动，尚未与嘉宾锁定", "A1 立项决议 + M1 立项单", "S2 首轮邀约发出（→邀约中）；候选全拒退回本状态", "知识库与 SOP 工作台"),
    State("inviting", "邀约中", "正在联系嘉宾、确认档期与授权", "S2 邀约记录", "S3 授权签署 + G1 档期确认（→待录制）", "CRM 会员数据中台 · 活动记录"),
    State("ready", "待录制", "授权齐备、档期锁定，等待录制", "S3 授权签署完成", "M3 录制完成（→后期中）", "知识库与 SOP 工作台 · 授权台账"),
    State("post", "后期中", "剪辑混音中；AI 草稿尚未入队", "M3 录制完成", "草稿入复核队列（→待审核）；校对判退回到本状态", "素材库、音频平台后台"),
    State("reviewing", "待审核", "复核队列内校对、终审环节的统称", "P2 草稿入复核队列", "M4 校对通过（→待嘉宾确认）；A2 终审通过（→已排期）", "会员空间平台 · 内容复核队列"),
    State("guest", "待嘉宾确认", "送审稿在嘉宾手中，等待同意或修改", "M4 校对通过并发出送审", "G3 同意；G3 要求修改（→待审核）", "送审链接、会员企业联系人"),
    State("scheduled", "已排期", "终审通过、三端时间点与报名入口已配置", "A2 终审通过 + P3 排期单", "O4 到点发布（→已发布）；撤档（→已下架）", "会员空间平台 · 发布调度"),
    State("published", "已发布", "三端已上线，T+7 与 T+30 定时回收进行中", "O4 多平台发布完成", "O8 T+30 回收完成或主动下架（→已下架）", "音频平台、官网、公众号、管理驾驶舱"),
    State("archived", "已下架", "已归档、只读；数据保留供回溯", "O8 T+30 归档或撤档/下架", "终态，无离开", "管理驾驶舱 · 归档"),
)

STATE_BY_KEY = {state.key: state for state in STATES}


@dataclass(frozen=True)
class Transition:
    src: str
    dst: str
    event: str
    owner: str
    system: str
    check: str


TRANSITIONS = (
    Transition("pool", "approved", "A1 立项决议", "管理层", "管理驾驶舱 · 决策记录", "有立项单、目标听众与建议时点"),
    Transition("pool", "pool", "A1 搁置（排他网关另一支）", "管理层", "选题池", "必须写明搁置原因与重评月份，否则退回补录"),
    Transition("approved", "inviting", "S2 发出首轮邀约", "会员经理", "CRM 会员数据中台", "至少 1 位嘉宾回复有意向"),
    Transition("inviting", "approved", "候选全部拒邀", "会员经理", "CRM 会员数据中台", "立项单备注重排期，回到已立项重新盘点"),
    Transition("inviting", "ready", "S3 授权签署 + G1 档期确认", "会员经理", "授权台账", "授权书含录音、剪辑、转写、多平台发布与二次传播范围"),
    Transition("ready", "post", "M3 录制完成并移交素材", "内容负责人", "素材库", "音频可完整回放、场记含发言人与时间点"),
    Transition("post", "reviewing", "I1/I2 草稿入复核队列", "员工 AI 助手", "内容复核队列", "四类草稿齐全、带版本号与时间戳出处"),
    Transition("reviewing", "guest", "M4 校对通过并发出送审", "内容负责人", "复核队列", "校对修改说明齐全，敏感表述已标注"),
    Transition("reviewing", "post", "M4 校对判退", "内容负责人", "复核队列", "退因写清（内容不实或音质问题），需重新剪辑"),
    Transition("guest", "reviewing", "G3 同意但涉及对外表述，转 A2 终审", "管理层", "终审记录", "行业判断、合作表述等对外口径必须终审"),
    Transition("guest", "reviewing", "G3 要求修改", "嘉宾", "送审链接", "修改清单与删除项归档，退回校对"),
    Transition("guest", "scheduled", "G3 同意且不涉及对外表述", "嘉宾", "送审链接", "同意记录留痕（电子签或邮件）"),
    Transition("reviewing", "scheduled", "A2 终审通过 + P3 排期锁定", "管理层", "发布调度", "封面、元数据、报名入口配置齐备"),
    Transition("scheduled", "published", "O4 到点发布三端上线", "运营", "音频平台、官网、公众号", "三端链接可访问、shownotes 与成片一致"),
    Transition("scheduled", "archived", "撤档（运营决策）", "运营", "发布调度", "撤档原因记录，可不通知听众"),
    Transition("published", "archived", "O8 T+30 定时回收完成并归档，或主动下架", "运营", "管理驾驶舱 · 归档", "T+30 报告已生成，归档后只读"),
)


@dataclass(frozen=True)
class Stage:
    key: str
    name: str
    band: int
    col_from: int
    col_to: int
    entry: str
    exit: str
    sla: str


STAGES = (
    Stage("A0", "选题与立项", 1, 0, 4, "选题中", "已立项 或 继续搁置", "月度评审每月 1 次，材料提前 3 个工作日"),
    Stage("A1", "邀约与授权", 1, 5, 9, "已立项", "待录制", "邀约 5 个工作日、授权 3 个工作日"),
    Stage("A2", "录制与后期", 1, 10, 12, "待录制", "后期中", "录制 1 天、后期 5 个工作日"),
    Stage("A3", "AI 草稿与入队", 1, 13, 14, "后期中", "待审核", "草稿 T+1 生成并全部入队"),
    Stage("A4", "校对·送审·终审", 2, 0, 3, "待审核", "已排期", "校对 2 个工作日、嘉宾审阅 3 个工作日、终审 2 个工作日"),
    Stage("A5", "发布与知识库", 2, 4, 7, "已排期", "已发布", "T0 发布、T+1 入知识库"),
    Stage("A6", "转化与回收", 2, 8, 12, "已发布", "已下架", "T+7 与 T+30 两个定时节点"),
)


@dataclass(frozen=True)
class Metric:
    mid: str
    name: str
    formula: str
    source: str
    when: str
    owner: str
    caution: str


METRICS = (
    Metric("F1", "节目产能", "发布节目数 ÷ 统计月份数", "发布调度 · 节目表 status=已发布 与 published_at", "D0 起算，按月汇总", "运营", "撤档与下架节目不计入当月产能"),
    Metric("F2", "听众触达量", "音频播放数 + 节目页浏览数 + 公众号阅读数", "音频平台后台、官网埋点、公众号后台", "T+7、T+30", "运营", "三端口径不同，只加总不合并去重；须标注取数时间"),
    Metric("F3", "节目页访问量", "官网节目页 UV + 小程序节目页 UV", "官网埋点、小程序页面统计", "T+7、T+30", "运营", "按 episode_id 过滤，排除站内推荐位流量"),
    Metric("F4", "留资提交数", "表单提交成功条数（含条款勾选）", "留资表 lead_intake · submitted_at", "T+7、T+30", "会员经理", "重复提交按联系人去重并在表中保留原始记录"),
    Metric("F5", "有效留资率", "有效留资数 ÷ 留资提交数", "留资表 valid_flag", "T+7、T+30", "会员经理", "有效＝可触达 + 企业可识别 + 条款已勾选"),
    Metric("F6", "线索产出数", "写入招商线索表的线索条数", "线索表 lead · created_at, source_episode_id", "T+7、T+30", "会员经理", "同企业同需求重复线索合并，只计首条"),
    Metric("F7", "留资转线索率", "线索产出数 ÷ 留资提交数", "留资表、线索表对账", "T+30", "会员经理", "分母为发布后 30 天内的提交数"),
    Metric("F8", "线索转接待率", "已安排接待或参观的线索数 ÷ 线索产出数", "线索表 handoff_at、子流程回填 visit_flag", "T+30 及之后月度", "招商业务员", "子流程回填缺失时标缺，不按 0 计"),
    Metric("F9", "单期平均留资", "留资提交数 ÷ 发布节目数", "留资表、节目表", "T+30", "运营", "用于比较选题与嘉宾类型的内容效果"),
    Metric("F10", "AI 草稿一次通过率", "一次校对通过稿数 ÷ 送审稿数", "复核队列 · draft_version 与 review_result", "T+1、月末", "内容负责人", "只评价草稿质量，不与听众指标混算"),
    Metric("F11", "授权齐备率", "已签授权节目数 ÷ 已录制节目数", "授权台账 · authorization_status", "月末", "会员经理", "缺授权即不计入已录制，避免口径失真"),
    Metric("F12", "文字稿入库率", "入知识库节目数 ÷ 已发布节目数", "知识库条目、节目表", "T+1、月末", "运营", "只计已发布节目，草稿不计"),
)

MONEY_RULE = "AI 不计算任何金额；本流程只统计计数与比率，金额口径由人工在工单维护"

STEP_KINDS = ("task", "gateway", "queue", "timer", "subprocess")
STEPS = tuple(node for node in NODES if node.kind in STEP_KINDS)
GATEWAYS = tuple(node for node in NODES if node.kind == "gateway")
TIMERS = tuple(node for node in NODES if node.kind == "timer")
SUBPROCESSES = tuple(node for node in NODES if node.kind == "subprocess")


def nodes_of(lane_key: str):
    return tuple(node for node in NODES if node.lane == lane_key)


def nodes_of_band(band: int):
    return tuple(node for node in NODES if node.band == band)


def incoming(nid: str):
    return tuple(edge for edge in EDGES if edge.dst == nid)


def outgoing(nid: str):
    return tuple(edge for edge in EDGES if edge.src == nid)


def problems() -> list:
    """模型自检；返回问题清单，空列表表示通过。"""
    found = []
    ids = [node.nid for node in NODES]
    if len(ids) != len(set(ids)):
        found.append("节点 id 重复")
    for node in NODES:
        if node.lane not in LANE_BY_KEY:
            found.append("未知泳道 " + node.nid)
        if node.kind not in ("start", "end", "task", "gateway", "queue", "timer", "subprocess", "note"):
            found.append("未知节点类型 " + node.nid)
        if node.band not in (1, 2) or node.col < 0 or node.col > 14:
            found.append("坐标越界 " + node.nid)
    seats = [(node.band, node.lane, node.col) for node in NODES]
    if len(seats) != len(set(seats)):
        found.append("同一泳道同一列有两个节点")
    for edge in EDGES:
        if edge.src not in NODE_BY_ID or edge.dst not in NODE_BY_ID:
            found.append("连线端点不存在 " + edge.src + "->" + edge.dst)
        if edge.src == edge.dst:
            found.append("自环连线 " + edge.src)
    if len(GATEWAYS) != 2:
        found.append("排他网关数量应为 2")
    if len(TIMERS) != 2:
        found.append("定时事件数量应为 2")
    if len(SUBPROCESSES) != 1:
        found.append("子流程符号数量应为 1")
    if len(STATES) != 10:
        found.append("节目状态应为 10 个")
    if len(STATES) != len({state.name for state in STATES}):
        found.append("节目状态名称重复")
    for name in WALK_STATES:
        if name not in {state.name for state in STATES}:
            found.append("缺少订单原文状态 " + name)
    keys = {state.key for state in STATES}
    for tr in TRANSITIONS:
        if tr.src not in keys or tr.dst not in keys:
            found.append("状态迁移引用未知状态 " + tr.src + "->" + tr.dst)
    for stage in STAGES:
        if stage.col_from > stage.col_to:
            found.append("阶段列区间倒置 " + stage.key)
    for metric in METRICS:
        if not metric.formula or not metric.source or not metric.when:
            found.append("指标定义不完整 " + metric.mid)
    return found


def validate() -> None:
    found = problems()
    if found:
        raise ValueError("模型自检失败：" + "; ".join(found))


validate()
