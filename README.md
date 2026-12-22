# Opportunity Finder

Builds a web page every morning with remote jobs, US grants open to individuals and
hackathons with cash prizes. Free to run, no API keys, no extra Python packages.

## Setup (GitHub, free)
1. Create a new **public** repository, for example `opportunity-finder`.
2. **Add file > Upload files**: upload `bot.py` and `README.md`.
3. **Add file > Create new file**, name it exactly `.github/workflows/daily.yml`,
   paste in the contents of `daily.yml`, and commit.
4. **Settings > Pages > Source: GitHub Actions**.
5. **Actions > Daily opportunity finder > Run workflow**.
6. Your page: `https://YOUR-USERNAME.github.io/opportunity-finder/`

To try it on your laptop first: `python bot.py`, then open `site/index.html`.

## Things to know
- "Open to you" comes from the location text on the listing. Read the listing before applying.
- A grant open to "individuals" often still means US citizens or residents only.
  Expect few or none that you can use.
- Hackathons use an unofficial Devpost feed, so it may stop working.
- If a source fails, the page says so at the bottom.
- GitHub can pause schedules after 60 days with no repository activity.
  Re-enable it from the Actions tab.
- Never pay to apply, and never send money or PayPal logins to "release" a payment.
