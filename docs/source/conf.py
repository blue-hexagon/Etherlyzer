import os
import sys
from importlib.metadata import version

# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = "Etherlyzer"
copyright = "2026, blue-hexagon"
author = "blue-hexagon"
release = version("etherlyzer")
version = release

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}
extensions = [
    "myst_parser",
    "sphinxext.opengraph",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx.ext.autosummary",
    "sphinx_copybutton",
    "sphinx.ext.todo",
    "sphinx_design",
    "sphinxcontrib.mermaid",
    "sphinx_autodoc_typehints",
    "sphinx_sitemap",
    "sphinxarg.ext",
]

templates_path = ["_templates"]

sphinxarg_full_subcommand_name = True
sphinxarg_build_commands_index = True
sphinxarg_commands_index_in_toctree = False


def page_template(app, pagename, templatename, context, doctree):
    if pagename.startswith("cli/"):
        context["body"] = (
            '<div class="cli-argparse">'
            + context.get("body", "")
            + "</div>"
        )

    if pagename == "commands-index":
        return "command-index.html"

    return templatename

def setup(app):
    app.connect("html-page-context", page_template)
    app.add_css_file("css/commands.css")


# MERMAID
# mermaid_version = "11.9.0"
html_baseurl = "https://etherlyzer.docs.manjana.dev/"
# ---------------------------------------------------------------------------
# Mermaid — global diagram appearance
# ---------------------------------------------------------------------------

mermaid_output_format = "raw"

# Let the extension choose the theme according to the page's colour mode.
mermaid_light_theme = "default"
mermaid_dark_theme = "dark"

DIAGRAM_FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"

mermaid_config = {
    "fontFamily": DIAGRAM_FONT,
    "themeVariables": {
        "fontFamily": DIAGRAM_FONT,
        "fontSize": "15px",
    },
    # UML class diagrams
    "class": {
        "hideEmptyMembersBox": True,
        "diagramPadding": 16,
        "nodeSpacing": 40,
        "rankSpacing": 50,
        "padding": 12,
    },
    # Flowcharts
    "flowchart": {
        "nodeSpacing": 40,
        "rankSpacing": 50,
        "diagramPadding": 16,
        "padding": 14,
        "curve": "linear",
    },
    # Sequence diagrams
    "sequence": {
        "actorMargin": 50,
        "messageMargin": 35,
        "boxMargin": 12,
        "mirrorActors": False,
        "showSequenceNumbers": True,
    },
}

# Viewing controls — sphinxcontrib-mermaid 2.x
mermaid_zoom = True
mermaid_fullscreen = True
mermaid_fit = "auto"
mermaid_max_height = "75vh"
mermaid_toolbar = "hover"

ogp_site_url = html_baseurl
ogp_site_name = "EtherLyzer"
ogp_description_length = 200
ogp_enable_meta_description = True

sitemap_show_lastmod = True
sitemap_indent = 2

todo_include_todos = False
nitpicky = True
html_css_files = [
    "custom.css",
    "commands.css"
]
html_permalinks_icon = "#"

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
myst_substitutions = {
    "project": project,
    "version": version,
    "release": release,
    "version_badge": f"{{bdg-light}}`v{version}`",
}
# pygments_style = "friendly"
# pygments_dark_style = "dracula"
pygments_style = "friendly"
pygments_dark_style = "lightbulb"
highlight_options = {
    "python": {
        "stripnl": False,
    }
}
html_favicon = "_static/favicon.ico"
html_last_updated_fmt = "%Y-%m-%d %H:%M:%S"
copybutton_prompt_text = r">>> |\.\.\. |\$ |PS [^>]*> "
copybutton_prompt_is_regexp = True
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}
# html_title = f"{project} Docs"

html_theme_options = {
    # GitHub integration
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
    # Light mode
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
    },
    # Dark mode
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
    # Optional announcement banner
    # "announcement": "EtherLyzer documentation — v0.10.0",
}

html_title = project
autosummary_generate = True

autodoc_default_options = {
    "members": True,
    "member-order": "bysource",
    "show-inheritance": True,
}
autodoc_typehints = "description"
autodoc_member_order = "bysource"

always_document_param_types = True
typehints_use_rtype = False
napoleon_use_rtype = False

python_maximum_signature_line_length = 88
python_trailing_comma_in_multi_line_signatures = True
python_use_unqualified_type_names = True
viewcode_follow_imported_members = True
myst_heading_anchors = 5

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output
html_theme = "furo"
templates_path = ["_templates"]
html_static_path = ["_static"]
exclude_patterns = []

sys.path.insert(0, os.path.abspath("../../src"))  # ruff: PTH100
html_show_sphinx = True
html_search_language = "en"
toc_object_entries = True
toc_object_entries_show_parents = "hide"
add_module_names = False
python_display_short_literal_types = True

smartquotes = True

viewcode_line_numbers = True
numfig = True
numfig_secnum_depth = 2
numfig_format = {
    "figure": "Figure %s",
    "table": "Table %s",
    "code-block": "Listing %s",
}
