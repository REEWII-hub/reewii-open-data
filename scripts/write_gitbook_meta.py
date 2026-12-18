site = """$schema: https://api.gitbook.com/gitbook-docs.yaml
site:
  title: ReeWii Docs
  structure:
    - type: space
      key: reewii-open-data
      title: ReeWii Open Data
      path: open-data
      default: true
      content:
        directory: ./gitbook
      language: en
"""
open(".gitbook-docs.yml", "w", encoding="utf-8", newline="").write(site)
open("gitbook-docs.yaml", "w", encoding="utf-8", newline="").write(site)
space = """root: ./
structure:
  readme: README.md
  summary: SUMMARY.md
"""
open("gitbook/.gitbook.yaml", "w", encoding="utf-8", newline="").write(space)
import os
if os.path.exists(".gitbook.yaml"):
    os.remove(".gitbook.yaml")
print("written", os.path.getsize(".gitbook-docs.yml"), os.path.getsize("gitbook/.gitbook.yaml"))
