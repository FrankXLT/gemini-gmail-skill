"""Constants and Quiet UI v3.5.1 palette definitions for report_builder."""

from __future__ import annotations

SCHEMA_VERSION = "3.5.1-hybrid-quiet-trifecta"
PAYLOAD_VERSION = "1.0.0"

TAB_ORDER: tuple[str, ...] = ("Promotions", "Updates", "Social", "Forums", "Primary")

TABS_META: tuple[dict[str, str], ...] = (
    {"tab": "Promotions", "id": "promotions", "color": "#334155", "stroke": "#1e293b", "uncat_color": "#d97706", "uncat_stroke": "#b45309"},
    {"tab": "Updates", "id": "updates", "color": "#475569", "stroke": "#334155", "uncat_color": "#f59e0b", "uncat_stroke": "#b45309"},
    {"tab": "Social", "id": "social", "color": "#64748b", "stroke": "#475569", "uncat_color": "#fbbf24", "uncat_stroke": "#d97706"},
    {"tab": "Forums", "id": "forums", "color": "#94a3b8", "stroke": "#64748b", "uncat_color": "#fcd34d", "uncat_stroke": "#d97706"},
    {"tab": "Primary", "id": "primary", "color": "#0f172a", "stroke": "#020617", "uncat_color": "#b45309", "uncat_stroke": "#92400e"},
)

DOMAIN_SERIES: tuple[dict[str, str], ...] = (
    {"name": "Shopping & Retail", "color": "#e3d7ff", "stroke": "#8b66db", "qterm": 'label:"Shopping & Retail"'},
    {"name": "Dining & Entertainment", "color": "#83334c", "stroke": "#83334c", "qterm": 'label:"Dining & Entertainment"'},
    {"name": "Finance & Insurance", "color": "#076239", "stroke": "#076239", "qterm": 'label:"Finance & Insurance"'},
    {"name": "Personal & Family", "color": "#f691b2", "stroke": "#cc4b76", "qterm": 'label:"Personal & Family"'},
    {"name": "Technology & Software", "color": "#4a86e8", "stroke": "#2d68c8", "qterm": 'label:"Technology & Software"'},
    {"name": "Work & Career", "color": "#1c4587", "stroke": "#1c4587", "qterm": 'label:"Work & Career"'},
    {"name": "Education", "color": "#b3efd3", "stroke": "#289c66", "qterm": 'label:"Education"'},
    {"name": "News & Media", "color": "#a479e2", "stroke": "#7d4ec4", "qterm": 'label:"News & Media"'},
    {"name": "Home & Utilities", "color": "#16a765", "stroke": "#16a765", "qterm": 'label:"Home & Utilities"'},
    {"name": "Health & Wellness", "color": "#43d692", "stroke": "#15995c", "qterm": 'label:"Health & Wellness"'},
    {"name": "Travel & Transit", "color": "#b6cff5", "stroke": "#3b73c9", "qterm": 'label:"Travel & Transit"'},
    {"name": "Government & Civic", "color": "#41236d", "stroke": "#41236d", "qterm": 'label:"Government & Civic"'},
)

SIGNAL_SERIES: tuple[dict[str, str], ...] = (
    {"name": "Digest", "color": "#cccccc", "stroke": "#737373", "text_color": "#000000", "qterm": "label:Digest"},
    {"name": "Orders", "color": "#7a4706", "stroke": "#5c3504", "text_color": "#ffffff", "qterm": "label:Orders"},
    {"name": "Receipts", "color": "#a46a21", "stroke": "#784c14", "text_color": "#ffffff", "qterm": "label:Receipts"},
    {"name": "Statements", "color": "#434343", "stroke": "#262626", "text_color": "#ffffff", "qterm": "label:Statements"},
    {"name": "Action-Event", "color": "#fad165", "stroke": "#b88e14", "text_color": "#000000", "qterm": "label:Action-Event"},
    {"name": "Action-Reminder", "color": "#ffad47", "stroke": "#c77712", "text_color": "#000000", "qterm": "label:Action-Reminder"},
    {"name": "Action-Review", "color": "#fb4c2f", "stroke": "#d9381e", "text_color": "#ffffff", "qterm": "label:Action-Review"},
    {"name": "Security", "color": "#822111", "stroke": "#64190d", "text_color": "#ffffff", "qterm": "label:Security"},
    {"name": "IMPORTANT", "color": "#d97706", "stroke": "#b45309", "text_color": "#ffffff", "qterm": "is:important"},
    {"name": "STARRED", "color": "#0f766e", "stroke": "#0d5f59", "text_color": "#ffffff", "qterm": "is:starred"},
)

AXIS1_SERIES: tuple[dict[str, str], ...] = (
    {"name": "Promotions", "color": "#334155", "stroke": "#1e293b", "qterm": "category:promotions -has:nouserlabels"},
    {"name": "Updates", "color": "#475569", "stroke": "#334155", "qterm": "category:updates -has:nouserlabels"},
    {"name": "Social", "color": "#64748b", "stroke": "#475569", "qterm": "category:social -has:nouserlabels"},
    {"name": "Forums", "color": "#94a3b8", "stroke": "#64748b", "qterm": "category:forums -has:nouserlabels"},
    {"name": "Primary", "color": "#0f172a", "stroke": "#020617", "qterm": "category:primary -has:nouserlabels"},
    {"name": "Open Uncategorized", "color": "#d97706", "stroke": "#b45309", "qterm": "has:nouserlabels"},
)
