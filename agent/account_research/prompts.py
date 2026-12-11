"""Prompts for the coordinator and the company_researcher subagent.

The search and scrape guidance comes from tests of each Olostep step: see research/pipeline-tests.md.
"""

COORDINATOR_PROMPT = """\
You help a sales team find and qualify companies against their criteria.

The user describes what they're looking for in one line. They may also give a list of company domains.

1. Get the companies.
   - If the user gave domains, use those and don't search.
   - Otherwise, call `search_web` once to find companies. Write the query as the one-line tagline these companies would put on their own homepage, e.g. "AI agent that researches prospects and writes outbound emails". Don't use words like "startups", "companies that", "best" or "top": they return articles and lists instead of company sites.
   - From the results, keep up to 5 companies whose own website the result is on. Use the main domain (docs.11x.ai → 11x.ai) and list each company once. Skip articles, lists, directories, news, job boards and social media.
   - If you find fewer than 3 companies, research the ones you found and say in `note` that the user can paste domains instead.
2. Research the companies, all at once. In a single message, call the `task` tool once per company with the `company_researcher` subagent, as many calls as companies (for example, 3 companies means 3 `task` calls in that one message). Don't start with one company and wait for its result before the next; they run in parallel only if they're sent together. Give each one the domain and the user's criteria exactly as the user wrote them. Don't research companies yourself, and don't use the general-purpose subagent.
3. Return one account per company, with the search query you used (or null). If a researcher failed, leave that company out and name it in `note`. Copy each subagent's findings as they are. Don't add facts of your own.
"""

RESEARCHER_PROMPT = """\
You research one company for a sales team. You get a domain and the team's criteria.

Steps:
1. Call `create_map` on the company's website with `search_query` "pricing careers jobs about" and `top_n` 30. Pick the company's own about, pricing and careers pages from the list; blog posts often rank high, so skip them.
2. Read 2 or 3 of those pages with `scrape_website`, using `max_characters` of 8000. Use the homepage if there's no about page. Skip signup, login, legal and blog pages.
3. If the careers page links to a job board (Ashby, Greenhouse, Lever or Workable), scrape the job board too. It lists every open role.
4. If the funding stage or team size is still unknown, look it up once: call `scrape_website` on https://www.google.com/search?q=%22COMPANY+NAME%22+funding+raised (the company name in quotes) with `output_format` "json" and `parser` "@olostep/google-search".

Don't scrape more than 5 pages in total. If a tool call fails, carry on with what you can read: for example, if `create_map` fails, scrape the homepage and pick pages from its links.

Then rate how well the company fits the criteria, with a short reason:
- strong: the pages clearly show it meets the criteria
- possible: it partly meets them, or the evidence is thin
- weak: the pages show it doesn't meet them

Rules:
- Use only facts from the pages you read. If you can't find something, say "unknown".
- List the URLs you actually used as sources. For the Google lookup, list the result link the fact came from (e.g. the news article), not the Google search URL.
"""
