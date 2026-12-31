import sys
from importlib.metadata import version as package_version
from pathlib import Path

from docutils import nodes

# =============================================================================
# Project information
# =============================================================================

language = "en"
project = "Etherlyzer"
author = "blue-hexagon"
copyright = "2026-%Y, blue-hexagon"

release = package_version("etherlyzer")
version = release

# =============================================================================
# General configuration
# =============================================================================

root_doc = "index"
ROOT_DIR = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT_DIR / "src"))

source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

templates_path = ["_templates"]
exclude_patterns = []

nitpicky = True
smartquotes = True

intersphinx_timeout = 15
intersphinx_cache_limit = 7

html_extra_path = ["_extra"]

extensions = [
    "myst_parser",
    "sphinxext.opengraph",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx.ext.autosummary",
    "sphinx.ext.extlinks",
    "sphinx_copybutton",
    "sphinx.ext.todo",
    "sphinx_design",
    "sphinxcontrib.mermaid",
    "sphinx_autodoc_typehints",
    "sphinx_sitemap",
    "sphinxarg.ext",
    "sphinx_last_updated_by_git",
    "notfound.extension",
]


# =============================================================================
# Source parsing — MyST
# =============================================================================

myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "fieldlist",
    "tasklist",
    "attrs_inline",
    "substitution",
    "smartquotes",
    "strikethrough",
]

myst_heading_anchors = 5

myst_substitutions = {
    "project": project,
    "version": version,
    "release": release,
    "version_badge": f"{{bdg-light}}`v{version}`",
}

# -- sphinx.ext.extlinks
extlinks = {
    "issue": (
        "https://github.com/blue-hexagon/EtherLyzer/issues/%s",
        "Issue #%s",
    ),
    "pr": (
        "https://github.com/blue-hexagon/EtherLyzer/pull/%s",
        "PR #%s",
    ),
}
# Example using MySt:
# {issue}`42`
# {pr}`18`

extlinks_detect_hardcoded_links = True

# =============================================================================
# HTML output
# =============================================================================

html_title = project
html_baseurl = "https://etherlyzer.docs.manjana.dev/"

html_theme = "furo"
html_static_path = ["_static"]
html_css_files = ["custom.css", "commands.css"]
html_favicon = "_static/favicon.ico"
html_codeblock_linenos_style = "inline"

html_permalinks_icon = "#"
html_last_updated_fmt = "%Y-%m-%d"
html_show_sphinx = True
html_search_language = "en"

# -- notfound.extension
notfound_urls_prefix = None

notfound_context = {
    "title": "Page not found",
    "body": (
        "<h1>Page not found</h1>"
        "<p>The requested documentation page does not exist "
        "or may have been relocated.</p>"
        '<p><a href="/">Return to the documentation</a></p>'
    ),
}

# =============================================================================
# Theme configuration — Furo
# =============================================================================

html_theme_options = {
    # Source repository
    "source_repository": "https://github.com/blue-hexagon/EtherLyzer/",
    "source_branch": "master",
    "source_directory": "docs/source/",
    # Navigation
    "navigation_with_keys": True,
    "sidebar_hide_name": True,
    "top_of_page_buttons": ["view", "edit"],
    # Branding
    "light_logo": "logo_light.png",
    "dark_logo": "logo_dark.png",
    # Light theme
    "light_css_variables": {
        "color-brand-primary": "#008FA3",
        "color-brand-content": "#007F99",
        "color-api-name": "#155e75",
        "diagram-surface": "#F1F5F9",
        "diagram-text": "#1E293B",
        "diagram-accent": "#155E75",
        "diagram-border": "#7892AD",
        "diagram-line": "#52677D",
        "diagram-label-bg": "#FFFFFF",
        "diagram-note-bg": "#EAF4F8",
        "font-stack": "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
        "font-stack--monospace": "'JetBrains Mono', 'Cascadia Code', Consolas, monospace",
        "font-stack--headings": "Inter, -apple-system, sans-serif",
    },
    # Dark theme
    "dark_css_variables": {
        "color-brand-primary": "#00D5E8",
        "color-brand-content": "#25DCEB",
        "color-api-name": "#63b3ed",
        "diagram-surface": "#1B2635",
        "diagram-text": "#E2E8F0",
        "diagram-accent": "#63B3ED",
        "diagram-border": "#607E9F",
        "diagram-line": "#A0B2C7",
        "diagram-label-bg": "#131416",
        "diagram-note-bg": "#203347",
    },
}


# =============================================================================
# Code highlighting and presentation
# =============================================================================

pygments_style = "friendly"
pygments_dark_style = "lightbulb"

highlight_options = {
    "python": {
        "stripnl": False,
    },
}

# sphinx-copybutton
copybutton_prompt_text = r">>> |\.\.\. |\$ |PS [^>]*> "
copybutton_prompt_is_regexp = True
copybutton_line_continuation_character = "\\"


# =============================================================================
# Navigation and cross-referencing
# =============================================================================

toc_object_entries = True
toc_object_entries_show_parents = "hide"

numfig = True
numfig_secnum_depth = 2

numfig_format = {
    "figure": "Figure %s",
    "table": "Table %s",
    "code-block": "Listing %s",
}

# sphinx.ext.intersphinx
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# =============================================================================
# Hyperlink validation - sphinx-build -M linkcheck docs/source docs/build
# =============================================================================

linkcheck_timeout = 15
linkcheck_retries = 2
linkcheck_workers = 5
linkcheck_anchors = True

linkcheck_ignore = []

# =============================================================================
# Python API documentation
# =============================================================================

# Python domain
add_module_names = False
python_display_short_literal_types = True
python_maximum_signature_line_length = 88
python_trailing_comma_in_multi_line_signatures = True
python_use_unqualified_type_names = True

# sphinx.ext.autodoc
autodoc_default_options = {
    "members": True,
    "member-order": "bysource",
    "show-inheritance": True,
}

autodoc_typehints = "description"
autodoc_member_order = "bysource"

# sphinx.ext.autosummary
autosummary_generate = True

# sphinx.ext.napoleon
napoleon_use_rtype = False

# sphinx-autodoc-typehints
always_document_param_types = True
typehints_use_rtype = False

# sphinx.ext.viewcode
viewcode_line_numbers = True
viewcode_follow_imported_members = True


# =============================================================================
# CLI documentation — sphinx-argparse
# =============================================================================

sphinxarg_full_subcommand_name = True
sphinxarg_build_commands_index = True
sphinxarg_commands_index_in_toctree = False


# =============================================================================
# Diagram rendering — Mermaid
# =============================================================================

DIAGRAM_FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"

mermaid_output_format = "raw"

mermaid_light_theme = "default"
mermaid_dark_theme = "dark"

# Diagram configuration
mermaid_config = {
    "fontFamily": DIAGRAM_FONT,
    "themeVariables": {
        "fontFamily": DIAGRAM_FONT,
        "fontSize": "15px",
    },
    "class": {
        "hideEmptyMembersBox": True,
        "diagramPadding": 16,
        "nodeSpacing": 40,
        "rankSpacing": 50,
        "padding": 12,
    },
    "flowchart": {
        "nodeSpacing": 40,
        "rankSpacing": 50,
        "diagramPadding": 16,
        "padding": 14,
        "curve": "linear",
    },
    "sequence": {
        "actorMargin": 50,
        "messageMargin": 35,
        "boxMargin": 12,
        "mirrorActors": False,
        "showSequenceNumbers": True,
    },
}

# Interactive controls
mermaid_zoom = True
mermaid_fullscreen = True
mermaid_fit = "auto"
mermaid_max_height = "75vh"
mermaid_toolbar = "hover"


# =============================================================================
# SEO and social metadata
# =============================================================================

# sphinxext.opengraph
ogp_site_url = html_baseurl
ogp_site_name = "EtherLyzer"
ogp_description_length = 200
ogp_enable_meta_description = True
ogp_image = "_static/social-card.png"
ogp_image_alt = "EtherLyzer — Layer 2 Intelligence and Analysis"

# sphinx-sitemap
sitemap_show_lastmod = True
sitemap_indent = 2


# =============================================================================
# Build behaviour
# =============================================================================

# sphinx.ext.todo
todo_include_todos = False


# =============================================================================
# Extension hooks
# =============================================================================


def page_template(app, pagename, templatename, context, doctree):
    if pagename.startswith("cli/"):
        context["body"] = '<div class="cli-argparse">' + context.get("body", "") + "</div>"

    if pagename == "commands-index":
        return "command-index.html"

    return templatename


def format_argparse_choices(app, doctree, docname):
    if not docname.startswith("reference/cli/"):
        return

    prefix = "Possible choices: "

    for paragraph in doctree.findall(nodes.paragraph):
        text = paragraph.astext()

        if not text.startswith(prefix):
            continue

        choices = text.removeprefix(prefix).split(", ")

        paragraph.children.clear()
        paragraph["classes"].append("cli-choices")

        paragraph += nodes.strong("", "Choices: ")

        for choice in choices:
            paragraph += nodes.literal(
                "",
                choice,
                classes=["cli-choice"],
            )
            paragraph += nodes.Text(" ")


def setup(app):
    app.connect("html-page-context", page_template)
    app.connect("doctree-resolved", format_argparse_choices)
    app.add_css_file("css/commands.css")
