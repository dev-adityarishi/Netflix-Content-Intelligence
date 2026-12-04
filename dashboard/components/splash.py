"""
Netflix-style splash screen shown once per browser session before the
dashboard loads. Controlled by st.session_state so it doesn't reappear
on every page interaction or filter change.
"""

import streamlit as st


def render_splash() -> bool:
    """
    Returns:
        True  -> Splash screen is showing; caller should stop rendering
                 the dashboard until the user clicks Enter Dashboard.
        False -> User has entered; render the dashboard normally.
    """
    if st.session_state.get("entered_dashboard"):
        return False

    st.markdown(_SPLASH_CSS, unsafe_allow_html=True)

    st.markdown(
        """
        <div class="splash-wrap">
            <div class="splash-logo">NETFLIX</div>
            <div class="splash-tagline">
                CONTENT INTELLIGENCE DASHBOARD
            </div>
            <div class="splash-sub">
                Executive analytics on Netflix's global content library —
                cleaning, feature engineering, and business insights,
                fully interactive.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, mid, _ = st.columns([1.2, 1, 1.2])

    with mid:
        if st.button(
            "▶ Enter Dashboard",
            use_container_width=True,
            key="enter_dashboard_btn",
        ):
            st.session_state["entered_dashboard"] = True
            st.rerun()

    return True


_SPLASH_CSS = """
<style>
.splash-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 62vh;
    text-align: center;
}

.splash-logo {
    color: #E50914;
    font-size: 4.2rem;
    font-weight: 900;
    letter-spacing: 6px;
    opacity: 0;
    animation: splash-logo-in 1.1s ease-out forwards;
    text-shadow: 0 0 40px rgba(229, 9, 20, 0.45);
}

.splash-tagline {
    color: #F5F5F1;
    font-size: 1.15rem;
    font-weight: 700;
    letter-spacing: 4px;
    margin-top: 0.6rem;
    opacity: 0;
    animation: splash-fade-in 1s ease-out 0.6s forwards;
}

.splash-sub {
    color: #B3B3B3;
    font-size: 0.95rem;
    max-width: 520px;
    margin-top: 1rem;
    opacity: 0;
    animation: splash-fade-in 1s ease-out 1.1s forwards;
}

@keyframes splash-logo-in {
    0% {
        opacity: 0;
        transform: scale(0.85);
    }
    60% {
        opacity: 1;
        transform: scale(1.03);
    }
    100% {
        opacity: 1;
        transform: scale(1);
    }
}

@keyframes splash-fade-in {
    0% {
        opacity: 0;
        transform: translateY(10px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

div[data-testid="stButton"] button {
    background-color: #E50914;
    color: white;
    font-weight: 700;
    border: none;
    border-radius: 6px;
    padding: 0.6rem 1rem;
    opacity: 0;
    animation: splash-fade-in 1s ease-out 1.5s forwards;
    transition: transform 0.15s ease,
                background-color 0.15s ease;
}

div[data-testid="stButton"] button:hover {
    background-color: #F6121D;
    transform: translateY(-1px);
}
</style>
"""
