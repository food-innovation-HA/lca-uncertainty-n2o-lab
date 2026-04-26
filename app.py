import streamlit as st
import plotly.express as px

from uncertainty_core import simulate_emissions, summarise_distribution

st.set_page_config(
    page_title="N₂O Uncertainty Lab",
    layout="wide",
)

st.title("N₂O Uncertainty Lab – IPCC-style Emission Factors")

st.markdown(
    """
This tool demonstrates why **uncertainty analysis** matters in LCA using a single
emission pathway: nitrous oxide (N₂O) emissions from fertiliser application.

We treat the emission factor (EF) as **IPCC-style**: a central value with a wide
uncertainty range, represented by a **lognormal distribution**.
"""
)

inputs_col, results_col = st.columns([1, 2])

DEFAULT_EF_MEAN = 0.01
DEFAULT_EF_LOWER = DEFAULT_EF_MEAN / 3.0
DEFAULT_EF_UPPER = DEFAULT_EF_MEAN * 3.0

with inputs_col:
    st.header("Inputs")

    n_applied = st.number_input(
        "Nitrogen applied (kg N/ha)",
        min_value=0.0,
        value=100.0,
        step=10.0,
    )

    st.markdown("### Emission factor (EF) – IPCC-style default")

    st.markdown(
        f"""
**Default central EF:** 1% of applied N  
**Default 95% range:** factor of 3  
≈ {DEFAULT_EF_LOWER:.4f}–{DEFAULT_EF_UPPER:.4f} of N applied
"""
    )

    advanced = st.checkbox(
        "Advanced: manually edit EF and 95% confidence interval",
        value=False,
    )

    if advanced:
        ef_mean = st.number_input(
            "EF mean (fraction of N applied)",
            min_value=0.0,
            value=DEFAULT_EF_MEAN,
            step=0.001,
            format="%.4f",
        )
        ef_lower = st.number_input(
            "EF lower 95% (fraction of N applied)",
            min_value=0.0,
            value=DEFAULT_EF_LOWER,
            step=0.001,
            format="%.4f",
        )
        ef_upper = st.number_input(
            "EF upper 95% (fraction of N applied)",
            min_value=0.0,
            value=DEFAULT_EF_UPPER,
            step=0.001,
            format="%.4f",
        )
    else:
        ef_mean = DEFAULT_EF_MEAN
        ef_lower = DEFAULT_EF_LOWER
        ef_upper = DEFAULT_EF_UPPER

    n_iter = st.slider(
        "Number of Monte Carlo runs",
        min_value=500,
        max_value=20000,
        value=5000,
        step=500,
    )

    run_sim = st.button("Run Monte Carlo simulation")

with results_col:
    st.header("Results")

    if run_sim and n_applied > 0:
        emissions = simulate_emissions(
            n_applied_kg_per_ha=n_applied,
            ef_mean_fraction=ef_mean,
            ef_lower_95_fraction=ef_lower,
            ef_upper_95_fraction=ef_upper,
            n_iter=n_iter,
        )

        summary = summarise_distribution(emissions)
        deterministic = ef_mean * n_applied

        st.subheader("Deterministic vs stochastic result")

        st.markdown(
            f"""
- **Deterministic point estimate:** {deterministic:.3f} kg N₂O–N/ha  
- **Monte Carlo median:** {summary['median']:.3f} kg N₂O–N/ha  
- **5th–95th percentile:** {summary['p5']:.3f}–{summary['p95']:.3f} kg N₂O–N/ha  
- **Mean of simulations:** {summary['mean']:.3f} kg N₂O–N/ha
"""
        )

        st.subheader("Distribution of simulated emissions")

        fig = px.histogram(
            x=emissions,
            nbins=40,
            labels={"x": "N₂O–N emissions (kg/ha)"},
            title="Monte Carlo distribution of N₂O–N emissions",
        )

        fig.add_vline(
            x=deterministic,
            line_color="red",
            line_dash="dash",
            annotation_text="Deterministic EF × N",
        )

        fig.add_vline(
            x=summary["p5"],
            line_color="gray",
            line_dash="dot",
            annotation_text="5th percentile",
        )

        fig.add_vline(
            x=summary["p95"],
            line_color="gray",
            line_dash="dot",
            annotation_text="95th percentile",
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            """
The deterministic calculation treats the EF as a fixed truth.  
The Monte Carlo distribution shows the wide range of plausible outcomes under
IPCC-style uncertainty — illustrating why single-number LCA results can be misleading.
"""
        )
    else:
        st.info("Set inputs and click **Run Monte Carlo simulation** to see results.")
