import pandas as pd
import streamlit as st
import altair as alt

st.title("🏥 FAMILY MEDIC INFORMATION")

# ============================
# 1. Upload Data Karyawan (wajib)
# ============================
st.sidebar.header("Upload Data Karyawan & Medic")
karyawan_file = st.sidebar.file_uploader("Upload file data karyawan (CSV/Excel)", type=["csv", "xlsx"])
uploaded_file = st.sidebar.file_uploader("Upload file klaim medic (CSV/Excel)", type=["csv", "xlsx"])

if karyawan_file and uploaded_file:

    # === Load data karyawan ===
    if karyawan_file.name.endswith(".csv"):
        data_karyawan = pd.read_csv(karyawan_file)
    else:
        data_karyawan = pd.read_excel(karyawan_file)

    # === Load data klaim ===
    if uploaded_file.name.endswith(".csv"):
        data_claim = pd.read_csv(uploaded_file)
    else:
        data_claim = pd.read_excel(uploaded_file)

    # ============================
    # 2. Join data karyawan + klaim
    # ============================
    merged = pd.merge(
        data_karyawan,
        data_claim,
        on=["Emp ID"],
        how="outer"
    )

    # ============================
    # 2A. Membuat Anon ID
    # ============================
    merged["Anon ID"] = merged.groupby("Emp ID").ngroup() + 1
    data_claim["Anon ID"] = data_claim.groupby("Emp ID").ngroup() + 1

    # ============================
    # 3. Filter berdasarkan Receipt Date
    # ============================
    data_claim["Receipt Date"] = pd.to_datetime(data_claim["Receipt Date"], errors="coerce")

    min_date = data_claim["Receipt Date"].min()
    max_date = data_claim["Receipt Date"].max()

    st.subheader("📅 Receipt Date")
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", min_date)
    with col2:
        end_date = st.date_input("End Date", max_date)

    filtered_claim = data_claim.copy()
    if start_date and end_date:
        mask = (filtered_claim["Receipt Date"] >= pd.to_datetime(start_date)) & \
               (filtered_claim["Receipt Date"] <= pd.to_datetime(end_date))
        filtered_claim = filtered_claim.loc[mask]

    # ============================
    # 4. Filter berdasarkan Emp ID (Anon ID)
    # ============================
    anon_ids = merged["Anon ID"].unique()
    emp_options = ["Select All"] + [f"ID-{i}" for i in sorted(anon_ids)]

    selected_emp = st.selectbox("Pilih Employee ID (Anonim)", options=emp_options)

    if selected_emp == "Select All":
        filtered_claim_emp = filtered_claim.copy()
        merged_display = merged.copy()
    else:
        selected_number = int(selected_emp.replace("ID-", ""))
        filtered_claim_emp = filtered_claim[filtered_claim["Anon ID"] == selected_number]
        merged_display = merged[merged["Anon ID"] == selected_number]

    st.markdown("---")

    # ============================
    # 5. Summary Metrics
    # ============================
    st.subheader("Hasil Analisis")

    total_claims = filtered_claim_emp.shape[0]
    total_family = merged_display["Nama Lengkap"].nunique()

    if "Vendor Hospital" in filtered_claim_emp.columns and not filtered_claim_emp["Vendor Hospital"].isna().all():
        top_vendor = filtered_claim_emp["Vendor Hospital"].value_counts().idxmax()
    else:
        top_vendor = "Tidak ada data"

    # === CSS for metric box & tabel ===
    st.markdown("""
        <style>
        /* ---- Metric Box ---- */
        .metric-box {
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            font-weight: bold;
            border: 2px solid #0D47A1;
            margin-bottom: 15px;
            background-color: #0a0a0a;
        }
        .metric-title {
            font-size: 16px;
            color: white;
        }
        .metric-value {
            font-size: 26px;
            margin-top: 6px;
            color: white;
        }

        /* ---- Small Table (Medic Category, Hospitalization Type) ---- */
        .small-table {
            font-size: 14px;
            border-collapse: collapse;
            margin: auto;
            width: 100%;
            color: white;
        }
        .small-table th {
            background-color: #0D47A1;
            color: white;
            font-weight: bold;
            padding: 8px;
            border: 1px solid #444;
            text-align: center;
        }
        .small-table td {
            padding: 8px;
            border: 1px solid #444;
            text-align: center;
            background-color: #111;
            color: white;
        }
        </style>
    """, unsafe_allow_html=True)


    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"<div class='metric-box'>🧾<div class='metric-title'>Total Claims</div><div class='metric-value'>{total_claims}</div></div>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div class='metric-box'>👨‍👩‍👧<div class='metric-title'>Total Family</div><div class='metric-value'>{total_family}</div></div>", unsafe_allow_html=True)

    st.markdown(f"""
        <div class='metric-box'>
            🏥 <div class='metric-title'>Top Vendor</div>
            <div class='metric-value'>{top_vendor}</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ============================
    # 6. Distribusi Usia (Anonim)
    # ============================
    if selected_emp == "Select All":
        if not filtered_claim_emp.empty and "Usia" in filtered_claim_emp.columns:
            usia_data = filtered_claim_emp["Usia"].dropna()
            if not usia_data.empty:
                avg_usia = round(usia_data.mean(), 1)
                min_usia = int(usia_data.min())
                max_usia = int(usia_data.max())

                st.subheader("📊 Analisis Usia Claim")

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"<div class='metric-box'>📈<div class='metric-title'>Rata-rata Usia</div><div class='metric-value'>{avg_usia}</div></div>", unsafe_allow_html=True)
                with col2:
                    st.markdown(f"<div class='metric-box'>👶<div class='metric-title'>Usia Termuda</div><div class='metric-value'>{min_usia}</div></div>", unsafe_allow_html=True)
                with col3:
                    st.markdown(f"<div class='metric-box'>🎂<div class='metric-title'>Usia Tertua</div><div class='metric-value'>{max_usia}</div></div>", unsafe_allow_html=True)

                hist_chart = (
                    alt.Chart(usia_data.to_frame())
                    .mark_bar()
                    .encode(
                        x=alt.X("Usia:Q", bin=alt.Bin(maxbins=20)),
                        y="count():Q"
                    )
                    .properties(height=350, title="Histogram Usia Klaim")
                )
                st.altair_chart(hist_chart, use_container_width=True)

    # ============================
    # 7. Grafik Tren Klaim Bulanan (Anon ID)
    # ============================
    if not filtered_claim_emp.empty:
        filtered_claim_emp["Receipt Date"] = pd.to_datetime(filtered_claim_emp["Receipt Date"], errors="coerce")

        if filtered_claim_emp["Receipt Date"].notna().sum() > 0:
            filtered_claim_emp["MonthName"] = filtered_claim_emp["Receipt Date"].dt.strftime("%b")

            chart_data = (
                filtered_claim_emp.groupby(["MonthName", "Relation"])
                .size().reset_index(name="Total Claims")
            )

            month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

            line_chart = (
                alt.Chart(chart_data)
                .mark_line(point=True)
                .encode(
                    x=alt.X("MonthName:N",
                            sort=month_order,
                            title="Bulan",
                            axis=alt.Axis(labelAngle=0)),
                    y=alt.Y("Total Claims:Q", title="Total Claims"),
                    color="Relation:N"
                )
                .properties(title="Total Claims per Bulan")
            )
            st.altair_chart(line_chart, use_container_width=True)

    # ============================
    # 8. Donut Chart: Hospitalization Type (with table)
    # ============================
    if "Hospitalization Type" in filtered_claim_emp.columns:
        hosp_data = filtered_claim_emp["Hospitalization Type"].value_counts().reset_index()
        hosp_data.columns = ["Hospitalization Type", "Total"]

        st.markdown("### Hospitalization Type")

        col1, col2 = st.columns([3, 1])  # chart besar, tabel kecil

        with col1:
            hosp_chart = (
                alt.Chart(hosp_data)
                .mark_arc(innerRadius=60)
                .encode(
                    theta=alt.Theta("Total:Q"),
                    color=alt.Color(
                        "Hospitalization Type:N",
                        scale=alt.Scale(
                            domain=["Cashless", "Reimbursement"],
                            range=["#64B5F6", "#1976D2"]  # warna konsisten seperti screenshot
                        )
                    ),
                    tooltip=["Hospitalization Type", "Total"]
                )
                .properties(height=350)
            )
            st.altair_chart(hosp_chart, use_container_width=True)

        # === Tabel kecil di kanan ===
        with col2:
            st.markdown(
                hosp_data.to_html(index=False, classes="small-table"),
                unsafe_allow_html=True
            )


    # ============================
    # 9. Medical Type (Anonim)
    # ============================
    if "Med Type" in filtered_claim_emp.columns:
        filtered_claim_emp["EmpID_Status"] = (
            "ID-" + filtered_claim_emp["Anon ID"].astype(str) +
            " - " + filtered_claim_emp["Relation"]
        )

        family_data = (
            filtered_claim_emp.groupby(["EmpID_Status", "Med Type"])
            .size().reset_index(name="Total")
        )

        bar_chart = (
            alt.Chart(family_data)
            .mark_bar()
            .encode(
                x="Total:Q",
                y=alt.Y("EmpID_Status:N", sort="-x"),
                color="Med Type:N"
            )
            .properties(title="Claims Medical Type (Anonim)")
        )
        st.altair_chart(bar_chart, use_container_width=True)

    # ============================
    # 10. Medic Category
    # ============================
    if "Med Cat." in filtered_claim_emp.columns:
        cat_data = filtered_claim_emp["Med Cat."].value_counts().reset_index()
        cat_data.columns = ["Medic Category", "Total"]

        st.markdown("### Medic Category")

        col1, col2 = st.columns([3, 1])  # Chart lebih besar, tabel lebih kecil

        with col1:
            cat_chart = (
                alt.Chart(cat_data)
                .mark_arc(innerRadius=50)
                .encode(
                    theta=alt.Theta("Total:Q"),
                    color=alt.Color("Medic Category:N"),
                    tooltip=["Medic Category", "Total"]
                )
                .properties(height=350)
            )
            st.altair_chart(cat_chart, use_container_width=True)

        # === Tabel kecil di samping donut ===
        with col2:
            st.markdown(
                cat_data.to_html(index=False, classes="small-table"),
                unsafe_allow_html=True
            )


else:
    st.warning("📂 Silakan upload data karyawan dan klaim medic untuk memulai analisis.")
