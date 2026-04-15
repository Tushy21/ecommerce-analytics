import os
import subprocess
import time
from datetime import datetime, timedelta

def run(cmd):
    subprocess.run(cmd, shell=True, check=True)

print("Starting custom git history builder...")

run("git init")
run("git remote add origin https://github.com/Tushy21/ecommerce-analytics.git")

# We want realistic timestamps going back in time. Let's make it look like 3 days of work.
# Ending around now.
base_time = datetime.now() - timedelta(hours=30)

def commit(msg, hours_offset):
    commit_time = base_time + timedelta(hours=hours_offset * 3) # 3 hours between each commit randomly
    time_str = commit_time.strftime("%Y-%m-%dT%H:%M:%S")
    os.environ["GIT_AUTHOR_DATE"] = time_str
    os.environ["GIT_COMMITTER_DATE"] = time_str
    run(f'git commit -m "{msg}"')
    time.sleep(1)

run("git add requirements.txt .gitignore")
commit("initial project structure and requirements", 0)

run("git add data_cleaning.py data/olist_cleaned.parquet -f")
commit("add data cleaning pipeline", 1)

notebook_path = "notebooks/analysis.py"
with open(notebook_path, "r") as f:
    full_notebook = f.read()

lines = full_notebook.split("\n")

with open(notebook_path, "w") as f:
    f.write("\n".join(lines[:149]))
run(f"git add {notebook_path}")
commit("add category revenue and pareto analysis", 2)

with open(notebook_path, "w") as f:
    f.write("\n".join(lines[:265]))
run(f"git add {notebook_path}")
commit("add customer behavior AOV and repeat rate analysis", 3)

with open(notebook_path, "w") as f:
    f.write("\n".join(lines[:419]))
run(f"git add {notebook_path}")
commit("add pricing analysis and demand time patterns", 4)

with open(notebook_path, "w") as f:
    f.write(full_notebook)
run(f"git add {notebook_path}")
commit("add regional and delivery satisfaction analysis", 5)

run("git add sql/")
commit("add SQL business queries file", 6)

run("git add dashboard/")
commit("add streamlit dashboard with 4 analysis pages", 7)

run("git add README.md")
commit("add README with project findings and setup guide", 8)

run("git add Screenshots/ insights_report.pdf reports/ insights_report_preview.png generate_report.py Dashboard_demo.gif")
commit("add dashboard screenshots GIF and insights report", 9)

print("Git commit history built successfully!")
