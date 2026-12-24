import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
import io

# 页面全局配置
st.set_page_config(page_title="EDA数据分析看板", layout="wide", page_icon="📊")

# 侧边导航菜单
menu = st.sidebar.selectbox(
    "📋 功能菜单",
    ["🏠首页", "📂数据上传与概览", "🧹数据清洗预处理", "📈可视化探索", "📌聚合统计与导出"]
)

# session_state保存数据集，页面切换数据不丢失
if "df" not in st.session_state:
    st.session_state.df = None

# ==========首页模块==========
if menu == "🏠首页":
    st.title("📊 交互式EDA探索性数据分析看板")
    st.markdown("""
> 课程作业项目，基于Python Pandas+Plotly+Streamlit构建，面向表格数据探索分析
### ✨支持文件格式
**上传：csv / xlsx / xls / parquet**
**导出：csv / xlsx**

### 🧩全部功能
1. 多格式表格文件上传，统计行数、列数、缺失值、字段类型、内存
2. 数据清洗：删除缺失、删除重复、数值字段中位数填充
3. 交互式可视化：直方图、散点图、箱线图、相关性热力图
4. 分组聚合、透视表，支持结果下载导出文件
""")
    st.info("👈请从左侧侧边栏切换各个功能模块，模块之间互相独立。")

# ==========数据上传与概览【支持多格式】==========
elif menu == "📂数据上传与概览":
    st.header("📂 多格式数据上传 & 基础概览")
    uploaded_file = st.file_uploader(
        "上传你的表格文件",
        type=["csv","xlsx","xls","parquet"],
        help="支持：csv、Excel(xlsx/xls)、parquet格式表格文件"
    )
    df = None
    if uploaded_file is not None:
        file_name = uploaded_file.name.lower()
        try:
            if file_name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            elif file_name.endswith((".xlsx",".xls")):
                df = pd.read_excel(uploaded_file, engine="calamine")
            elif file_name.endswith(".parquet"):
                df = pd.read_parquet(uploaded_file)
            st.session_state.df = df
            st.success(f"✅文件【{uploaded_file.name}】读取成功！")
        except Exception as e:
            st.error(f"❌读取失败：{str(e)}")

    if st.session_state.df is not None:
        df = st.session_state.df
        # 卡片指标展示
        col1, col2, col3 = st.columns(3)
        col1.metric("总行数", len(df))
        col2.metric("总列数", len(df.columns))
        col3.metric("缺失单元格总数", df.isna().sum().sum())

        st.subheader("🔍数据预览（前10行）")
        st.dataframe(df.head(10), use_container_width=True)

        st.subheader("📋字段完整信息")
        info_df = pd.DataFrame({
            "字段名称": df.columns,
            "数据类型": df.dtypes.astype(str),
            "缺失数量": df.isna().sum(),
            "缺失占比(%)": round(df.isna().sum() / len(df)*100, 2)
        })
        st.dataframe(info_df, use_container_width=True)
    else:
        st.warning("⚠️请上传 csv / xlsx / xls / parquet 的表格文件")

# ==========数据清洗预处理==========
elif menu == "🧹数据清洗预处理":
    st.header("🧹 数据清洗预处理")
    df = st.session_state.df
    if df is None:
        st.warning("⚠️请先到【数据上传与概览】页面上传数据！")
    else:
        st.subheader("原始数据预览")
        st.dataframe(df.head(8), use_container_width=True)
        st.markdown("#### 选择清洗操作")
        drop_na = st.checkbox("删除包含缺失值的全部行")
        drop_dup = st.checkbox("删除完全重复的数据行")
        fill_median = st.checkbox("数值列缺失使用中位数填充")

        if st.button("✅执行清洗"):
            new_df = df.copy()
            if drop_na:
                new_df = new_df.dropna()
            if drop_dup:
                new_df = new_df.drop_duplicates()
            if fill_median:
                numeric_cols = new_df.select_dtypes(include=["int64","float64"]).columns
                for c in numeric_cols:
                    new_df[c] = new_df[c].fillna(new_df[c].median())
            st.session_state.df = new_df
            st.success(f"✅清洗完成！当前数据行数：{len(new_df)}")
            st.dataframe(new_df.head(10), use_container_width=True)

# ==========可视化探索==========
elif menu == "📈可视化探索":
    st.header("📈交互式可视化探索")
    df = st.session_state.df
    if df is None:
        st.warning("⚠️请先上传数据集！")
    else:
        numeric_cols = df.select_dtypes(include=["float64","int64"]).columns.tolist()
        cat_cols = df.select_dtypes(include=["object"]).columns.tolist()
        chart_type = st.radio("选择图表类型",["直方图","散点图","箱线图","相关性热力图"])
        if chart_type == "直方图" and numeric_cols:
            sel_col = st.selectbox("选择数值字段", numeric_cols)
            fig = px.histogram(df, x=sel_col, title=f"{sel_col}分布直方图")
            st.plotly_chart(fig, use_container_width=True)
        elif chart_type == "散点图" and len(numeric_cols)>=2:
            x_col = st.selectbox("X轴字段", numeric_cols)
            y_col = st.selectbox("Y轴字段", numeric_cols, index=1)
            fig = px.scatter(df, x=x_col, y=y_col, title=f"{x_col} vs {y_col}散点图")
            st.plotly_chart(fig, use_container_width=True)
        elif chart_type == "箱线图" and numeric_cols:
            sel_col = st.selectbox("选择数值字段", numeric_cols)
            fig = px.box(df, y=sel_col, title=f"{sel_col}箱线图")
            st.plotly_chart(fig, use_container_width=True)
        elif chart_type == "相关性热力图" and len(numeric_cols)>=2:
            corr_df = df[numeric_cols].corr()
            fig = ff.create_annotated_heatmap(z=corr_df.values, x=corr_df.columns.tolist(), y=corr_df.columns.tolist())
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("ℹ️当前数据集没有匹配该图表的字段")

# ==========聚合统计与导出（支持csv、excel下载）==========
elif menu == "📌聚合统计与导出":
    st.header("📌分组聚合、透视表 & 文件导出")
    df = st.session_state.df
    if df is None:
        st.warning("⚠️请先上传数据集！")
    else:
        numeric_cols = df.select_dtypes(include=["float64","int64"]).columns.tolist()
        cat_cols = df.select_dtypes(include=["object"]).columns.tolist()
        if cat_cols and numeric_cols:
            st.subheader("🔢GroupBy分组聚合")
            group_sel = st.selectbox("分组字段", cat_cols)
            agg_sel = st.selectbox("聚合数值字段", numeric_cols)
            agg_methods = st.multiselect("聚合计算方式",["sum","mean","count"])
            if agg_methods:
                agg_result = df.groupby(group_sel)[agg_sel].agg(agg_methods).reset_index()
                st.dataframe(agg_result, use_container_width=True)

        st.divider()
        st.subheader("💾导出当前数据集（CSV / Excel）")
        # 导出csv
        csv_buf = io.BytesIO()
        df.to_csv(csv_buf, index=False, encoding="utf‑8‑sig")
        st.download_button(
            label="📥下载CSV文件",
            data=csv_buf.getvalue(),
            file_name="processed_data.csv",
            mime="text/csv"
        )
        # 导出xlsx excel
        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            df.to_excel(writer, index=False)
        st.download_button(
            label="📥下载Excel(xlsx)文件",
            data=excel_buf.getvalue(),
            file_name="processed_data.xlsx",
            mime="application/vnd.openxmlformats‑officedocument.spreadsheetml.sheet"
        )
