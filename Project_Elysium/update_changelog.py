import subprocess
import re
import datetime
import os
import sys

CHANGELOG_FILE = "Elysium_Changelog_Roadmap.md"

CHANGELOG_PATTERNS = [r"^(feat|fix|docs|style|refactor|perf|test|chore)($$.+$$)?:"]
ROADMAP_PATTERNS = [r"roadmap", r"milestone", r"plan", r"future"]

def run_command(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error running {' '.join(command)}: {e.stderr}")
        return None

def is_git_repo():
    return run_command(["git", "rev-parse", "--is-inside-work-tree"]) == "true"

def get_git_commits():
    raw_output = run_command(["git", "log", "--reverse", "--pretty=format:%H|%ad|%s", "--date=iso"])
    if not raw_output:
        return []
    commits = []
    for line in raw_output.split('\n'):
        parts = line.split('|', 2)
        if len(parts) == 3:
            h, d, m = parts
            commits.append({
                "hash": h,
                "date": datetime.datetime.fromisoformat(d),
                "message": m
            })
    return commits

def filter_commits(commits, patterns):
    return [c for c in commits if any(re.search(p, c["message"], re.IGNORECASE) for p in patterns)]

def generate_markdown(changelog_commits, roadmap_commits):
    lines = [
        "# Project Elysium - Automated Changelog & Roadmap",
        f"\n*Last updated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
        "\n## 📜 Changelog",
        "Recent changes and technical updates."
    ]
    if changelog_commits:
        for c in reversed(changelog_commits):
            date_str = c["date"].strftime('%Y-%m-%d')
            lines.append(f"- **{date_str}**: {c['message']} (`{c['hash'][:7]}`)")
    else:
        lines.append("- No changelog entries found.")

    lines.append("\n## 🗺️ Roadmap")
    lines.append("Strategic milestones and planning commits.")
    if roadmap_commits:
        for c in reversed(roadmap_commits):
            date_str = c["date"].strftime('%Y-%m-%d')
            lines.append(f"- **{date_str}**: {c['message']} (`{c['hash'][:7]}`)")
    else:
        lines.append("- No roadmap entries found.")

    return "\n".join(lines)

def main():
    if not is_git_repo():
        print("Error: Not a git repository.")
        sys.exit(1)

    commits = get_git_commits()
    changelog_list = filter_commits(commits, CHANGELOG_PATTERNS)
    roadmap_list = filter_commits(commits, ROADMAP_PATTERNS)

    new_content = generate_markdown(changelog_list, roadmap_list)

    existing_content = ""
    if os.path.exists(CHANGELOG_FILE):
        with open(CHANGELOG_FILE, "r", encoding="utf-8") as f:
            existing_content = f.read()

    def strip_timestamp(text):
        return re.sub(r"Last updated:.*", "", text)

    if strip_timestamp(new_content) == strip_timestamp(existing_content):
        print("No new relevant commits found. Skipping update.")
        return

    with open(CHANGELOG_FILE, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Updating {CHANGELOG_FILE}...")
    run_command(["git", "add", CHANGELOG_FILE])
    run_command(["git", "commit", "-m", "docs: update changelog and roadmap [skip ci]"])
    # Uncomment below to push automatically
    # run_command(["git", "push"])

if __name__ == "__main__":
    main()
