import html


def format_rupiah(amount: int) -> str:
    """Format amount — IDR or USD based on session language."""
    try:
        import streamlit as st
        if st.session_state.get("lang") == "en":
            usd = amount / 16000
            if usd >= 100:
                return f"${usd:,.0f}"
            return f"${usd:.0f}" if usd >= 1 else f"${usd:.2f}"
    except Exception:
        pass
    return f"Rp {amount:,}".replace(",", ".")


def safe(text) -> str:
    return html.escape(str(text))
