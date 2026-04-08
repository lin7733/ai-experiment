import streamlit as st
import pandas as pd
import csv
import time
import random

# ==================================
# 页面基础设置
# ==================================

st.set_page_config(
    page_title="AI辅助决策实验",
    layout="centered"
)

# ==================================
# 读取题库
# ==================================

data = pd.read_csv(r"D:\学习资料\大四\毕业论文\实验\experiment_questions.csv")

# ==================================
# 辅助函数：将0/1转换为Pass/Fail
# ==================================

def to_label(val):
    return "Pass" if int(val) == 0 else "Fail"

def to_confidence(val):
    val = int(val)
    if val < 60:
        return 40, "（不太确定）"
    elif val < 80:
        return 70, "（较为确定）"
    else:
        return 95, "（非常确定）"

# ==================================
# Session 初始化
# ==================================

if "page" not in st.session_state:
    st.session_state.page = "intro"

if "question_order" not in st.session_state:
    st.session_state.question_order = []

if "index" not in st.session_state:
    st.session_state.index = 0

# ==================================
# 实验说明页
# ==================================

if st.session_state.page == "intro":

    st.title("AI辅助质量检测决策实验")

    st.write("""
欢迎参加本实验。

在本实验中，你将完成 **60个质量检测任务**。

在每个任务中：

- 系统会展示产品的 **各项质检指标数据**
- 提供 **AI检测建议** 及 **AI置信度**
- 有时会提供 **AI解释信息**

你的任务是根据 AI 建议以及自己的判断，决定该产品是否合格。

请尽量 **认真判断**。

实验数据仅用于学术研究，所有信息 **匿名处理**。
""")

    st.divider()

    user_id = st.text_input("请输入被试编号")

    exp_type = st.selectbox(
        "请选择实验类型",
        ["预实验", "正式实验"]
    )

    if st.button("开始实验"):

        if user_id == "":
            st.warning("请输入被试编号")

        else:

            st.session_state.user_id = user_id
            st.session_state.exp_type = exp_type

            # 随机题目顺序
            order = list(range(len(data)))
            random.shuffle(order)

            st.session_state.question_order = order
            st.session_state.index = 0
            st.session_state.page = "experiment"
            st.session_state.start_time = time.time()

            st.rerun()

# ==================================
# 实验页面
# ==================================

elif st.session_state.page == "experiment":

    if st.session_state.index >= len(data):

        st.title("实验结束")
        st.success("感谢您的参与！")
        st.balloons()

    else:

        q_index = st.session_state.question_order[st.session_state.index]
        question = data.iloc[q_index]

        st.title("AI辅助决策任务")

        st.write("被试编号：", st.session_state.user_id)
        st.write("实验类型：", st.session_state.exp_type)

        # ==================================
        # 进度条
        # ==================================

        progress = (st.session_state.index + 1) / len(data)
        st.progress(progress)
        st.write("当前进度：", st.session_state.index + 1, "/", len(data))

        st.divider()

        # ==================================
        # 产品质检指标展示
        # ==================================

        st.subheader("产品质检数据")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("尺寸偏差 (mm)", f"{question['dimension_deviation_mm']:.3f}")
            st.metric("气孔数量", int(question['pore_count']))

        with col2:
            st.metric("划痕等级", int(question['scratch_level']))
            st.metric("材料不稳定性 (%)", f"{question['material_instability_percent']:.2f}")

        st.divider()

        # ==================================
        # AI建议
        # ==================================

        st.subheader("AI检测建议")

        ai_label = to_label(question["AI_suggestion"])
        conf_val, conf_desc = to_confidence(question["AI_confidence"])
        st.write("AI判断结果：", ai_label)
        st.write("AI置信度：", f"{conf_val}% — {conf_desc}")

        # ==================================
        # AI透明度解释
        # ==================================

        transparency = str(question["transparency_level"]).strip().lower()

        if transparency == "high":
            st.info("AI解释：系统基于多个质量检测指标进行综合分析得出判断结果")
        else:
            st.info("AI未提供额外解释信息")

        st.divider()

        # ==================================
        # 用户判断
        # ==================================

        user_choice = st.radio(
            "你的判断是：",
            ["Pass", "Fail"]
        )

        # ==================================
        # 信任评分
        # ==================================

        trust = st.slider(
            "你对AI建议的信任程度",
            0, 100, 50
        )

        # ==================================
        # 提交按钮
        # ==================================

        if st.button("提交答案"):

            response_time = time.time() - st.session_state.start_time

            true_label = to_label(question["true_label"])

            if user_choice == true_label:
                st.success("你的判断正确")
                correct = 1
            else:
                st.error("你的判断错误")
                correct = 0

            # ==================================
            # 保存实验数据
            # ==================================

            file_exists = False
            try:
                open("experiment_results.csv", "r")
                file_exists = True
            except:
                file_exists = False

            with open(
                "experiment_results.csv",
                "a",
                newline="",
                encoding="utf-8"
            ) as f:

                writer = csv.writer(f)

                if not file_exists:
                    writer.writerow([
                        "user_id",
                        "exp_type",
                        "question_id",
                        "dimension_deviation_mm",
                        "scratch_level",
                        "pore_count",
                        "material_instability_percent",
                        "transparency_level",
                        "AI_confidence",
                        "AI_suggestion",
                        "user_choice",
                        "trust",
                        "true_label",
                        "correct",
                        "response_time"
                    ])

                writer.writerow([
                    st.session_state.user_id,
                    st.session_state.exp_type,
                    int(question["question_id"]),
                    question["dimension_deviation_mm"],
                    int(question["scratch_level"]),
                    int(question["pore_count"]),
                    question["material_instability_percent"],
                    question["transparency_level"],
                    conf_val,
                    ai_label,
                    user_choice,
                    trust,
                    true_label,
                    correct,
                    round(response_time, 2)
                ])

            st.session_state.index += 1
            st.session_state.start_time = time.time()
            st.rerun()