import json
import urllib.request

CF_HANDLE = "Inzaghii"
LC_HANDLE = "Ishankk_17"


def get_cf_solved():
    url = f"https://codeforces.com/api/user.status?handle={CF_HANDLE}"
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read().decode())
    solved = set()
    for sub in data.get("result", []):
        if sub.get("verdict") == "OK":
            p = sub.get("problem", {})
            solved.add((p.get("contestId"), p.get("index")))
    return len(solved)


def get_lc_solved():
    url = "https://leetcode.com/graphql"
    query = """
    query userProblemsSolved($username: String!) {
      matchedUser(username: $username) {
        submitStatsGlobal {
          acSubmissionNum { difficulty count }
        }
      }
    }
    """
    payload = json.dumps({
        "query": query,
        "variables": {"username": LC_HANDLE},
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode())
    nums = data["data"]["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]
    return next(item["count"] for item in nums if item["difficulty"] == "All")


cf = get_cf_solved()
lc = get_lc_solved()
total = cf + lc

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="86" viewBox="0 0 420 86">
  <rect width="420" height="86" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1"/>
  <text x="20" y="28" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">PROBLEMS SOLVED (AUTO-UPDATED)</text>
  <text x="20" y="64" fill="#58a6ff" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="28" font-weight="700">{total}</text>
  <text x="115" y="54" fill="#c9d1d9" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">LeetCode: {lc}</text>
  <text x="115" y="70" fill="#c9d1d9" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">Codeforces: {cf}</text>
  <rect x="275" y="42" width="125" height="6" rx="3" fill="#21262d"/>
  <rect x="275" y="42" width="{round(125 * (lc / total)) if total else 0}" height="6" rx="3" fill="#ffa116"/>
  <rect x="{275 + (round(125 * (lc / total)) if total else 0)}" y="42" width="{125 - (round(125 * (lc / total)) if total else 0)}" height="6" rx="3" fill="#1f8acb"/>
</svg>"""

with open("cp-stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)
