"""
============================================================================
SIMULASI MONTE CARLO — ESTIMASI WAKTU PEMBANGUNAN GEDUNG FITE 5 LANTAI
Modul Praktikum 5 | Pemodelan dan Simulasi (MODSIM) 2026
============================================================================
Jalankan: streamlit run app_gedung_fite.py
============================================================================
"""

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import warnings
warnings.filterwarnings('ignore')

# =========================================================
# KONFIGURASI STREAMLIT
# =========================================================

st.set_page_config(
    page_title="Monte Carlo Gedung FITE",
    page_icon="🏗️",
    layout="wide"
)

st.title("🏗️ Simulasi Monte Carlo")
st.subheader("Estimasi Waktu Pembangunan Gedung FITE 5 Lantai")

# =========================================================
# MODEL TAHAPAN KONSTRUKSI
# =========================================================

class TahapanKonstruksi:

    def __init__(self, name, optimistic, most_likely, pessimistic, dependencies=None):
        self.name = name
        self.optimistic = optimistic
        self.most_likely = most_likely
        self.pessimistic = pessimistic
        self.dependencies = dependencies or []

    def sample_duration(self, n):

        return np.random.triangular(
            self.optimistic,
            self.most_likely,
            self.pessimistic,
            n
        )


# =========================================================
# MODEL SIMULASI MONTE CARLO
# =========================================================

class MonteCarloSimulation:

    def __init__(self, stages, n_simulations=10000):

        self.stages = stages
        self.n_simulations = n_simulations
        self.results = None

    def run(self):

        N = self.n_simulations
        durations = pd.DataFrame(index=range(N))

        for name, stage in self.stages.items():
            durations[name] = stage.sample_duration(N)

        start = pd.DataFrame(index=range(N))
        finish = pd.DataFrame(index=range(N))

        for name, stage in self.stages.items():

            deps = stage.dependencies

            if len(deps) == 0:
                start[name] = 0
            else:
                start[name] = finish[deps].max(axis=1)

            finish[name] = start[name] + durations[name]

        durations["Total"] = finish.max(axis=1)

        self.results = durations

        return durations


# =========================================================
# KONFIGURASI DEFAULT TAHAPAN
# =========================================================

stages_config = {

    "Perizinan": TahapanKonstruksi(
        "Perizinan", 1, 2, 4
    ),

    "Pondasi": TahapanKonstruksi(
        "Pondasi", 1.5, 2, 3.5,
        dependencies=["Perizinan"]
    ),

    "Struktur": TahapanKonstruksi(
        "Struktur", 4, 6, 9,
        dependencies=["Pondasi"]
    ),

    "Arsitektur": TahapanKonstruksi(
        "Arsitektur", 1.5, 3, 5,
        dependencies=["Struktur"]
    ),

    "MEP": TahapanKonstruksi(
        "MEP", 1.5, 2.5, 4,
        dependencies=["Struktur"]
    ),

    "Lab": TahapanKonstruksi(
        "Lab", 1.5, 2.5, 5,
        dependencies=["Arsitektur","MEP"]
    ),

    "Finishing": TahapanKonstruksi(
        "Finishing", 0.5, 1, 2.5,
        dependencies=["Lab"]
    )
}

# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("⚙️ Pengaturan")

n_sim = st.sidebar.slider(
    "Jumlah Simulasi",
    1000,
    20000,
    10000,
    1000
)

seed = st.sidebar.number_input(
    "Random Seed",
    0,
    9999,
    42
)

run = st.sidebar.button("🚀 Jalankan Simulasi")

# =========================================================
# JALANKAN SIMULASI
# =========================================================

if run:

    np.random.seed(seed)

    simulator = MonteCarloSimulation(
        stages_config,
        n_sim
    )

    results = simulator.run()

    total = results["Total"]

    mean = total.mean()
    median = np.median(total)
    std = total.std()

    st.success("Simulasi selesai!")

    # =====================================================
    # METRIK
    # =====================================================

    col1,col2,col3 = st.columns(3)

    col1.metric("Mean Durasi", f"{mean:.1f} bulan")
    col2.metric("Median Durasi", f"{median:.1f} bulan")
    col3.metric("Std Deviasi", f"{std:.1f}")

    # =====================================================
    # HISTOGRAM
    # =====================================================

    st.subheader("Distribusi Durasi Proyek")

    fig = go.Figure()

    fig.add_trace(go.Histogram(
        x=total,
        nbinsx=50,
        marker_color="steelblue"
    ))

    fig.add_vline(
        x=mean,
        line_dash="dash",
        line_color="red"
    )

    fig.update_layout(
        xaxis_title="Durasi (bulan)",
        yaxis_title="Frekuensi"
    )

    st.plotly_chart(fig,use_container_width=True)

    # =====================================================
    # PROBABILITAS DEADLINE
    # =====================================================

    st.subheader("Probabilitas Deadline")

    deadlines = [16,20,24]

    for d in deadlines:

        prob = np.mean(total <= d)

        st.write(
            f"Deadline {d} bulan → Probabilitas selesai: **{prob:.2%}**"
        )

    # =====================================================
    # TABEL DURASI TAHAPAN
    # =====================================================

    st.subheader("Rata-rata Durasi Tahapan")

    stage_means = []

    for s in stages_config.keys():

        stage_means.append({
            "Tahapan":s,
            "Durasi Rata-rata":results[s].mean()
        })

    df = pd.DataFrame(stage_means)

    st.dataframe(df)

else:

    st.info("Klik tombol **Jalankan Simulasi** di sidebar.")