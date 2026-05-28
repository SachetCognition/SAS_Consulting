"""Clinical box plot engine - replaces PROC SGRENDER + GTL template."""
import plotly.graph_objects as go
from pyspark.sql import DataFrame, functions as F
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class ClinicalBoxPlot:
    """Generates PhUSE-style box plots. Replaces the triple-nested macro loop."""

    def __init__(self, data: DataFrame, config: dict) -> None:
        self.data = data
        self.config = config

    def generate_all(self, output_dir: str) -> list[str]:
        """Generate box plots for all parameter/timepoint combinations."""
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        params = self.data.select("paramcd", "param").distinct().collect()
        output_files: list[str] = []

        for param_row in params:
            param_data = self.data.filter(F.col("paramcd") == param_row.paramcd)
            timepoints = param_data.select("atptn", "atpt").distinct().collect()

            for tp_row in timepoints:
                tp_data = param_data.filter(F.col("atptn") == tp_row.atptn)
                output_file = self._render_boxplot(tp_data, param_row, tp_row, output_dir)
                if output_file:
                    output_files.append(output_file)

        logger.info(f"Generated {len(output_files)} box plot PDFs")
        return output_files

    def _render_boxplot(
        self, data: DataFrame, param, timepoint, output_dir: str
    ) -> str | None:
        """Render a single box plot page."""
        pdf_data = data.toPandas()
        if pdf_data.empty:
            return None

        m_var = self.config.get("m_var", "aval")
        t_var = self.config.get("t_var", "trtp")

        fig = go.Figure()
        treatments = pdf_data[t_var].unique()

        for trt in sorted(treatments):
            trt_data = pdf_data[pdf_data[t_var] == trt]
            fig.add_trace(
                go.Box(
                    y=trt_data[m_var],
                    x=trt_data["avisit"] if "avisit" in trt_data.columns else trt_data.index,
                    name=str(trt),
                    boxpoints="outliers",
                    marker_size=4,
                )
            )

        lo_var = self.config.get("lo_var")
        hi_var = self.config.get("hi_var")
        if lo_var and lo_var in pdf_data.columns:
            lo_val = (
                pdf_data[lo_var].dropna().iloc[0]
                if not pdf_data[lo_var].dropna().empty
                else None
            )
            if lo_val:
                fig.add_hline(
                    y=lo_val, line_dash="dash", line_color="red", annotation_text="Lower Ref"
                )
        if hi_var and hi_var in pdf_data.columns:
            hi_val = (
                pdf_data[hi_var].dropna().iloc[0]
                if not pdf_data[hi_var].dropna().empty
                else None
            )
            if hi_val:
                fig.add_hline(
                    y=hi_val, line_dash="dash", line_color="red", annotation_text="Upper Ref"
                )

        fig.update_layout(
            title=f"Box Plot - {param.param} by Visit, Timepoint: {timepoint.atpt}",
            xaxis_title="Visit",
            yaxis_title=param.param,
            boxmode="group",
            width=1100,
            height=700,
        )

        output_file = f"{output_dir}/{param.paramcd}_tp_{timepoint.atptn}.pdf"
        fig.write_image(output_file)
        return output_file
