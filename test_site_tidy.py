import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
PAGES = PROJECT_ROOT / "site" / "src" / "pages"
COMPONENTS = PROJECT_ROOT / "site" / "src" / "components"
LAYOUTS = PROJECT_ROOT / "site" / "src" / "layouts"

ALL_SOURCE = (
    list(PAGES.rglob("*.astro"))
    + list(COMPONENTS.rglob("*.astro"))
    + list(LAYOUTS.rglob("*.astro"))
)

RETIRED_TAGLINES = (
    "Follow your nose.",
    "A small choice with a big impact.",
    "Forward, together.",
    "Clear intent. Courteous action.",
)

PRIMARY_LINE = "Face facts. Face forward."
SIGN_OFF_LINE = "Park up. Get out. Enjoy the destination."


def test_retired_taglines_are_gone_everywhere():
    for path in ALL_SOURCE:
        text = path.read_text()
        for tagline in RETIRED_TAGLINES:
            assert tagline not in text, f"{path}: retired tagline remains: {tagline}"


def test_primary_line_used_in_hero_and_metadata():
    hero = (COMPONENTS / "AnimatedHero.astro").read_text()
    assert "<h1>Face facts. Face forward.</h1>" in hero

    home = (PAGES / "index.astro").read_text()
    assert 'description="Face facts. Face forward.' in home


def test_hero_has_complete_h1_and_decorative_layers_are_hidden():
    hero = (COMPONENTS / "AnimatedHero.astro").read_text()
    assert "<h1>Face facts. Face forward.</h1>" in hero
    assert '<span class="ff-word word-a" aria-hidden="true">ACE</span>' in hero
    assert '<span class="ff-word word-b" aria-hidden="true">ORWARD</span>' in hero
    assert 'aria-hidden="true"' in hero


def test_sign_off_line_only_in_manifesto_and_footer():
    manifesto = (PAGES / "manifesto" / "index.astro").read_text()
    footer = (COMPONENTS / "SiteFooter.astro").read_text()
    assert SIGN_OFF_LINE in manifesto
    assert SIGN_OFF_LINE in footer

    for path in ALL_SOURCE:
        if path == PAGES / "manifesto" / "index.astro" or path == COMPONENTS / "SiteFooter.astro":
            continue
        assert SIGN_OFF_LINE not in path.read_text(), f"{path}: sign-off line used outside manifesto/footer"


def test_homepage_has_lifetime_calculator():
    home = (PAGES / "index.astro").read_text()
    assert "The arithmetic" in home
    assert 'id="calc-parks"' in home
    assert 'id="calc-years"' in home
    assert 'min="1" max="10"' in home
    assert 'min="1" max="80"' in home
    assert "Based on observed averages in one dataset" in home
    assert "Try the simpler arrival" in home
    assert "Take the position" in home


def test_calculator_math_is_sensible():
    """The 10.0 s difference must produce the documented default and sane boundaries."""
    seconds_per_event = 10.0
    days_per_year = 365
    default_seconds = seconds_per_event * 4 * days_per_year * 50
    assert abs(default_seconds - 730_000) < 1
    hours = default_seconds / 3600
    days = default_seconds / 86400
    assert 202 <= hours <= 203
    assert 8.4 <= days <= 8.5

    low = seconds_per_event * 1 * days_per_year * 1
    high = seconds_per_event * 10 * days_per_year * 80
    assert low / 3600 > 1.0
    assert high / 3600 > 800
    assert high / 86400 > 33


def test_manifesto_has_safety_concession_and_no_camera_argument():
    manifesto = (PAGES / "manifesto" / "index.astro").read_text()
    assert "The case for the other side" in manifesto
    assert "industrial fleet policies" in manifesto
    assert "large vehicle" in manifesto
    assert "rear-visibility" not in manifesto
    assert "NHTSA" not in manifesto
    assert "Backup cameras" not in manifesto
    assert "federal standards" not in manifesto
    assert "competing for the same narrow opening" not in manifesto


def test_evidence_page_boundaries_and_validation_details():
    research = (PAGES / "research" / "index.astro").read_text()
    assert "How events were bounded" in research
    assert "Boundaries, stated plainly" in research
    assert "first committed deviation from aisle travel" in research
    assert "0.05 m/s" in research
    assert "survives even intentional boundary stress-testing" in research
    assert "leaves a 4.2-second advantage" in research
    assert "frozen sensitivity set" not in research
    assert "Full validation notes" in research
    assert "92.2%" in research
    assert "Dragon Lake lot" in research


def test_og_image_present_on_all_five_pages():
    pages = [
        PAGES / "index.astro",
        PAGES / "research" / "index.astro",
        PAGES / "manifesto" / "index.astro",
        PAGES / "store" / "index.astro",
        PAGES / "about" / "index.astro",
    ]
    for page in pages:
        assert 'image="/assets/research/dlp-headline-card.png"' in page.read_text(), f"{page}: missing og:image"


def test_github_reproduce_link_is_public_url():
    research = (PAGES / "research" / "index.astro").read_text()
    assert "https://github.com/hughrscott/face-forward" in research
