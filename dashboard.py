import pandas as pd
import requests
import streamlit as st

from app.config import API_BASE_URL


st.set_page_config(page_title="Gasolina IA", page_icon="G", layout="wide")


@st.cache_data(ttl=120)
def load_dashboard() -> dict:
    response = requests.get(f"{API_BASE_URL}/api/dashboard", timeout=10)
    response.raise_for_status()
    return response.json()


def main() -> None:
    st.title("Gasolina IA - Previsao de Tendencia")
    st.caption("MVP academico com coleta automatica, NLP simples, indicadores economicos e Machine Learning.")

    col_refresh, col_report = st.columns([1, 1])
    with col_refresh:
        if st.button("Atualizar previsao agora", type="primary"):
            requests.post(f"{API_BASE_URL}/api/coletar", timeout=120)
            st.cache_data.clear()
            st.rerun()
    with col_report:
        if st.button("Exportar relatorio XLSX"):
            response = requests.post(f"{API_BASE_URL}/api/relatorio", timeout=60)
            st.success(f"Relatorio gerado: {response.json()['arquivo']}")

    data = load_dashboard()
    prediction = data.get("previsao_atual") or {}
    indicator = data.get("indicador_atual") or {}
    summary = data.get("resumo_gasolina") or {}

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Tendencia prevista", prediction.get("tendency", "-"))
    k2.metric("Confianca", _pct(prediction.get("confidence")))
    k3.metric("Dolar", _money(indicator.get("usd_brl")))
    k4.metric("Brent", _usd(indicator.get("brent_usd")))
    k5.metric("Gasolina media BR", _money(summary.get("avg_price")))

    prob_frame = pd.DataFrame(
        [
            {"classe": "alta", "probabilidade": prediction.get("prob_up", 0)},
            {"classe": "queda", "probabilidade": prediction.get("prob_down", 0)},
            {"classe": "estabilidade", "probabilidade": prediction.get("prob_stable", 0)},
        ]
    )
    st.subheader("Probabilidades da IA")
    st.bar_chart(prob_frame.set_index("classe"))

    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("Historico de indicadores")
        indicators = pd.DataFrame(data.get("historico_indicadores", []))
        if not indicators.empty:
            indicators = indicators.sort_values("collected_at")
            st.line_chart(indicators, x="collected_at", y=["usd_brl", "brent_usd", "wti_usd", "gasoline_avg_brl"])
        else:
            st.info("Sem indicadores suficientes ainda.")

    with right:
        st.subheader("Historico de previsoes")
        predictions = pd.DataFrame(data.get("historico_previsoes", []))
        if not predictions.empty:
            st.dataframe(
                predictions[["created_at", "tendency", "confidence", "explanation"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Nenhuma previsao registrada.")

    st.subheader("Noticias e variaveis NLP")
    news = pd.DataFrame(data.get("noticias", []))
    if not news.empty:
        st.dataframe(
            news[["published_at", "source", "title", "risk_score", "sentiment_score", "url"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Noticias ainda nao coletadas.")

    st.subheader("Preco medio por estado")
    states = pd.DataFrame(data.get("precos_por_estado", []))
    if not states.empty:
        st.bar_chart(states.sort_values("avg_price"), x="state", y="avg_price")
        st.dataframe(states, use_container_width=True, hide_index=True)

    with st.expander("Fontes consultadas"):
        st.json(data.get("ultima_importacao"))
        st.json(indicator.get("source_summary"))


def _pct(value) -> str:
    return "-" if value is None else f"{float(value) * 100:.1f}%"


def _money(value) -> str:
    return "-" if value is None else f"R$ {float(value):.2f}"


def _usd(value) -> str:
    return "-" if value is None else f"US$ {float(value):.2f}"


if __name__ == "__main__":
    main()
