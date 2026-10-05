"""
utils/icons.py
---------------
A small, dependency-free inline SVG icon set used throughout the app in
place of emoji. Icons are plain stroke-based SVGs (no external CDN, no
image files) so they render identically everywhere and stay crisp at any
size.

Usage:
    from utils.icons import icon, icon_heading

    st.markdown(icon_heading("dashboard", "Home Dashboard", tag="h1"), unsafe_allow_html=True)
    kpi_card(col, icon("dollar-sign"), "Total Sales", "₹1,234")
"""

from __future__ import annotations

# Each entry is the inner <path>/<shape> markup for a 24x24 viewBox, stroke-based icon.
_ICON_PATHS: dict[str, str] = {
    "dashboard": '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/>'
                 '<rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><line x1="20" y1="20" x2="15.5" y2="15.5"/>',
    "trending-up": '<polyline points="3,17 9,11 13,15 21,6"/><polyline points="14,6 21,6 21,13"/>',
    "trending-down": '<polyline points="3,7 9,13 13,9 21,18"/><polyline points="14,18 21,18 21,11"/>',
    "users": '<circle cx="9" cy="8" r="3.2"/><path d="M3.5 20c0-3.3 2.9-5.5 5.5-5.5s5.5 2.2 5.5 5.5"/>'
             '<circle cx="17" cy="8.5" r="2.6"/><path d="M15.5 14.7c2.4.4 4.5 2.3 4.5 5.3"/>',
    "package": '<path d="M3 8.2 12 4l9 4.2v8.6L12 21l-9-4.2z"/><polyline points="3,8.2 12,12.4 21,8.2"/>'
               '<line x1="12" y1="12.4" x2="12" y2="21"/>',
    "activity": '<polyline points="2,13 7,13 9.5,6 14.5,20 17,13 22,13"/>',
    "dollar-sign": '<line x1="12" y1="2" x2="12" y2="22"/>'
                   '<path d="M17 6.5c0-1.9-2.2-3-5-3s-5 1.2-5 3 2.2 2.7 5 3 5 1.1 5 3-2.2 3-5 3-5-1.1-5-3"/>',
    "rupee-sign": '<line x1="6" y1="3" x2="18" y2="3"/><line x1="6" y1="8" x2="18" y2="8"/>'
                  '<path d="M6 3c5.5 0 8.5 1.7 8.5 5s-3 5-8.5 5"/>'
                  '<line x1="6" y1="13" x2="18" y2="13"/><line x1="6" y1="13" x2="18" y2="21"/>',
    "bar-chart": '<line x1="5" y1="20" x2="5" y2="11"/><line x1="12" y1="20" x2="12" y2="4"/>'
                 '<line x1="19" y1="20" x2="19" y2="14"/>',
    "shopping-cart": '<circle cx="9.5" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/>'
                      '<path d="M2.5 3h2.7l2.4 12.2a2 2 0 0 0 2 1.6h8.7a2 2 0 0 0 2-1.6L21.5 7H6"/>',
    "filter": '<polygon points="4,4 20,4 14,12.5 14,19 10,21 10,12.5"/>',
    "refresh": '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><polyline points="20,4 20,11 13,11"/>',
    "download": '<path d="M12 3v13"/><polyline points="7,11 12,16 17,11"/><line x1="4" y1="20" x2="20" y2="20"/>',
    "info": '<circle cx="12" cy="12" r="9.3"/><line x1="12" y1="11" x2="12" y2="16.5"/>'
            '<circle cx="12" cy="7.7" r="1" fill="currentColor" stroke="none"/>',
    "alert-triangle": '<path d="M12 3.5 22 20H2z"/><line x1="12" y1="9.5" x2="12" y2="14"/>'
                       '<circle cx="12" cy="17" r="1" fill="currentColor" stroke="none"/>',
    "check-circle": '<circle cx="12" cy="12" r="9.3"/><polyline points="8,12.5 11,15.5 16.5,9"/>',
    "database": '<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 1.7 3.6 3 8 3s8-1.3 8-3v-13"/>'
                '<path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "award": '<circle cx="12" cy="8.5" r="5.5"/><polyline points="8.5,13.2 6.5,21 12,18 17.5,21 15.5,13.2"/>',
    "truck": '<rect x="1.5" y="7" width="13" height="10" rx="1"/>'
             '<path d="M14.5 10.5H18l3.5 3.5V17h-3.5"/>'
             '<circle cx="6" cy="18.5" r="1.7"/><circle cx="17.5" cy="18.5" r="1.7"/>',
    "layers": '<polygon points="12,3 21,8 12,13 3,8"/><polyline points="3,13 12,18 21,13"/>'
              '<polyline points="3,17.5 12,22.5 21,17.5"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/>',
    "compass": '<circle cx="12" cy="12" r="9.3"/><polygon points="15.5,8.5 13.2,13.2 8.5,15.5 10.8,10.8"/>',
    "sparkles": '<path d="M11 3l1.3 4.2L16.5 8.5 12.3 9.8 11 14l-1.3-4.2L5.5 8.5l4.2-1.3z"/>'
                '<path d="M18.5 14l0.8 2.5 2.5 0.8-2.5 0.8-0.8 2.5-0.8-2.5-2.5-0.8 2.5-0.8z"/>',
    "external-link": '<path d="M9.5 5H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4.5"/>'
                      '<polyline points="14,3 21,3 21,10"/><line x1="10.5" y1="13.5" x2="21" y2="3"/>',
    "logo": '<circle cx="12" cy="12" r="9.5"/><line x1="8.2" y1="15" x2="8.2" y2="10.5"/>'
            '<line x1="11.7" y1="15" x2="11.7" y2="8"/><line x1="15.2" y1="15" x2="15.2" y2="12"/>',
}


def icon(name: str, size: int = 18, color: str = "currentColor", stroke_width: float = 1.9) -> str:
    """Return an inline <svg> string for the given icon name."""
    path = _ICON_PATHS.get(name, _ICON_PATHS["sparkles"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{stroke_width}" '
        f'stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px">{path}</svg>'
    )


def icon_heading(name: str, text: str, tag: str = "h2", size: int = 22, gap: int = 10) -> str:
    """Return HTML for a heading with an inline icon — pass to st.markdown(..., unsafe_allow_html=True)."""
    return (
        f'<{tag} style="display:flex;align-items:center;gap:{gap}px;margin:0;">'
        f'{icon(name, size=size)}<span>{text}</span></{tag}>'
    )


def icon_label(name: str, text: str, size: int = 16, gap: int = 8) -> str:
    """Return HTML for an inline icon + text label (e.g. for sidebar section headers)."""
    return (
        f'<div style="display:flex;align-items:center;gap:{gap}px;font-weight:600;'
        f'font-size:15px;margin-bottom:2px;">{icon(name, size=size)}<span>{text}</span></div>'
    )
