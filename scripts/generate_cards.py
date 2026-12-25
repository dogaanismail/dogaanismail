"""Generate the SVG cards of the profile README from public GitHub data.

Only the Python standard library is necessary. Set GITHUB_TOKEN before you run it.
"""
import json
import os
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

USERNAME = os.environ.get("PROFILE_USERNAME", "dogaanismail")
ASSETS_DIRECTORY = Path(__file__).resolve().parent.parent / "assets"
ACTIVE_REPOSITORY_DAYS = 730
MAX_LANGUAGES = 5
# Notebook files contain outputs and markup files contain vendored themes, so their size is misleading.
EXCLUDED_LANGUAGES = {"Jupyter Notebook", "HTML", "CSS", "SCSS"}

FONT = "system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
THEMES = {
    "light": {
        "surface": "#ffffff", "ink": "#191919", "muted": "#666666", "border": "#e7e7e7", "axis": "#c2c2c2",
        "series": ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"], "other": "#c2c2c2",
    },
    "dark": {
        "surface": "#191919", "ink": "#efefef", "muted": "#9c9c9c", "border": "#303030", "axis": "#474747",
        "series": ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b"], "other": "#5c5c5c",
    },
}


def run_query(query, **variables):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def fetch_repositories():
    repositories, cursor = [], None
    while True:
        page = run_query(
            """query($login: String!, $cursor: String) { user(login: $login) {
              repositories(first: 100, after: $cursor, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
                pageInfo { hasNextPage endCursor }
                nodes { stargazerCount pushedAt
                  languages(first: 50, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
              } } }""",
            login=USERNAME, cursor=cursor,
        )["repositories"]
        repositories += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return repositories
        cursor = page["pageInfo"]["endCursor"]


def fetch_daily_contributions(today):
    years = run_query(
        "query($login: String!) { user(login: $login) { contributionsCollection { contributionYears } } }",
        login=USERNAME,
    )["contributionsCollection"]["contributionYears"]
    daily_contributions = {}
    for year in years:
        weeks = run_query(
            """query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {
              contributionsCollection(from: $from, to: $to) { contributionCalendar {
                weeks { contributionDays { date contributionCount } } } } } }""",
            login=USERNAME, **{"from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"},
        )["contributionsCollection"]["contributionCalendar"]["weeks"]
        for week in weeks:
            for day in week["contributionDays"]:
                contribution_date = date.fromisoformat(day["date"])
                if contribution_date <= today:
                    daily_contributions[contribution_date] = day["contributionCount"]
    return daily_contributions


def calculate_longest_streak(daily_contributions):
    longest = current = 0
    for day in sorted(daily_contributions):
        current = current + 1 if daily_contributions[day] else 0
        longest = max(longest, current)
    return longest


def calculate_language_shares(repositories, today):
    oldest_push = (today - timedelta(days=ACTIVE_REPOSITORY_DAYS)).isoformat()
    sizes = Counter()
    for repository in repositories:
        if (repository["pushedAt"] or "") >= oldest_push:
            for edge in repository["languages"]["edges"]:
                if edge["node"]["name"] not in EXCLUDED_LANGUAGES:
                    sizes[edge["node"]["name"]] += edge["size"]
    total = sum(sizes.values())
    if not total:
        raise RuntimeError("No language data was found")
    shares = [(name, size / total) for name, size in sizes.most_common(MAX_LANGUAGES)]
    remainder = 1 - sum(share for _, share in shares)
    return shares + ([("Other", remainder)] if remainder > 0.0005 else [])


def text(x, y, content, color, size=14, weight=400, anchor="start"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{content}</text>')


def wrap_card(height, title, body, theme):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" '
            f'role="img" aria-label="{title}" font-family="{FONT}"><title>{title}</title>'
            f'<rect x="0.5" y="0.5" width="839" height="{height - 1}" rx="12" fill="{theme["surface"]}" '
            f'stroke="{theme["border"]}"/>{"".join(body)}</svg>\n')


def render_activity_card(daily_contributions, stars, today, theme):
    window_start = today - timedelta(days=364)
    last_year_total = sum(count for day, count in daily_contributions.items() if day >= window_start)
    yearly = Counter()
    for day, count in daily_contributions.items():
        yearly[day.year] += count
    tiles = [(f"Contributions since {min(yearly)}", sum(daily_contributions.values())),
             ("In the last 365 days", last_year_total),
             ("Longest streak in days", calculate_longest_streak(daily_contributions)),
             ("Stars on my repositories", stars)]
    body = []
    for index, (label, value) in enumerate(tiles):
        x = 32 + index * 200
        body += [text(x, 62, f"{value:,}", theme["ink"], 32, 600), text(x, 86, label, theme["muted"])]

    baseline, plot_height, width = 262, 84, 24
    years = range(min(yearly), today.year + 1)
    slot, peak = 776 / len(years), max(yearly.values())
    body.append(text(32, 132, "Contributions per year", theme["ink"], 14, 600))
    for index, year in enumerate(years):
        value, center = yearly[year], 32 + (index + 0.5) * slot
        height = max(value / peak * plot_height, 2) if value else 0
        radius, x = min(4, height), center - width / 2
        if value:
            body.append(f'<path d="M{x:.1f} {baseline}V{baseline - height + radius:.1f}q0-{radius:.1f} {radius:.1f}-'
                        f'{radius:.1f}h{width - 2 * radius:.1f}q{radius:.1f} 0 {radius:.1f} {radius:.1f}V{baseline}z" '
                        f'fill="{theme["series"][0]}"/>')
        body += [text(center, baseline - height - 7, f"{value:,}", theme["ink"], 13, 600, "middle"),
                 text(center, baseline + 20, str(year), theme["muted"], 12, 400, "middle")]
    body.append(f'<path d="M32 {baseline + .5}H808" stroke="{theme["axis"]}"/>')
    body.append(text(808, 132, f"Updated {today.day} {today:%b %Y}", theme["muted"], 12, 400, "end"))
    return wrap_card(302, "GitHub activity: " + ", ".join(f"{label}: {value}" for label, value in tiles), body, theme)


def render_language_card(shares, theme):
    body = [text(32, 40, "Languages I use now", theme["ink"], 16, 600),
            text(808, 40, "Public repositories active in the last 2 years", theme["muted"], 12, 400, "end")]
    available_width, x = 776 - 2 * (len(shares) - 1), 32
    for index, (name, share) in enumerate(shares):
        color = theme["other"] if name == "Other" else theme["series"][index]
        width = share * available_width
        body.append(f'<rect x="{x:.1f}" y="60" width="{width:.1f}" height="16" '
                    f'rx="{min(4, width / 2):.1f}" fill="{color}"/>')
        x += width + 2
        column, row = index % 3, index // 3
        legend_x, legend_y = 32 + column * 262, 110 + row * 30
        body += [f'<circle cx="{legend_x + 5}" cy="{legend_y - 5}" r="5" fill="{color}"/>',
                 text(legend_x + 20, legend_y, name, theme["ink"]),
                 text(legend_x + 190, legend_y, f"{share:.1%}", theme["muted"], 14, 400, "end")]
    height = 110 + (len(shares) - 1) // 3 * 30 + 26
    return wrap_card(height, "Languages: " + ", ".join(f"{name} {share:.1%}" for name, share in shares), body, theme)


def main():
    today = datetime.now(timezone.utc).date()
    repositories = fetch_repositories()
    daily_contributions = fetch_daily_contributions(today)
    stars = sum(repository["stargazerCount"] for repository in repositories)
    shares = calculate_language_shares(repositories, today)
    ASSETS_DIRECTORY.mkdir(exist_ok=True)
    for theme_name, theme in THEMES.items():
        (ASSETS_DIRECTORY / f"activity-{theme_name}.svg").write_text(
            render_activity_card(daily_contributions, stars, today, theme), encoding="utf-8")
        (ASSETS_DIRECTORY / f"languages-{theme_name}.svg").write_text(
            render_language_card(shares, theme), encoding="utf-8")


if __name__ == "__main__":
    main()
