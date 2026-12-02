import os
import shutil
import argparse
from pathlib import Path

from common import run, conan_versions, latest_v1_folder, latest_v2_folder, latest_v2_version
from create_redirects import create_redirects


parser = argparse.ArgumentParser()

parser.add_argument('--sources-folder',
                    help='Folder where the docs were created', required=True)

parser.add_argument('--gh-pages-folder',
                    help='Folder to clone the gh-pages branch to', required=True)

args = parser.parse_args()

output_folder = os.path.join(args.sources_folder, "output")
pages_folder = args.gh_pages_folder

docs_repo_url = 'https://github.com/conan-io/docs.git'
run(f"git clone --single-branch -b gh-pages --depth 1 {docs_repo_url} {pages_folder}")

# FIXME: this is to not break all links from https://docs.conan.io/en/latest/
# we copy all the /1 folder to /en/latest and then replace all html files
# there with redirects to https://docs.conan.io/en/latest/1
# remove when most of the traffic in the docs is for 2.X docs

# First check if we generated any docs in `latest_v1_folder`
path_latest_v1 = Path(os.path.join(output_folder, latest_v1_folder))
if path_latest_v1.exists():
    run(f"mkdir -p {output_folder}/en/latest")
    run(f"cp -R {output_folder}/{latest_v1_folder}/* {output_folder}/en/latest")
    create_redirects(path_html=f"{output_folder}/en/latest", new_slug="1")

# 2 folder is the same as the latest 2.X, copy the generated html files to 2 folder
path_latest_v2 = Path(os.path.join(output_folder, latest_v2_version))
if path_latest_v2.exists():
    run(f"cp -R {output_folder}/{latest_v2_version} {output_folder}/{latest_v2_folder}")

    # regenerate 404 file
    run(f"cp {output_folder}/{latest_v2_folder}/404.html {pages_folder}/404.html")

    path_404 = f"{pages_folder}/404.html"

    with open(path_404, 'r') as file_404 :
        contents_404 = file_404.read()

    prefix = 'https://docs.conan.io'
    prefix_latest = f"{prefix}/{latest_v2_folder}"

    contents_404 = contents_404.replace('href="_', f"href=\"{prefix_latest}/_")
    contents_404 = contents_404.replace('src="_', f"src=\"{prefix_latest}/_")
    contents_404 = contents_404.replace('alt="_', f"alt=\"{prefix_latest}/_")
    contents_404 = contents_404.replace('internal" href="', f"internal\" href=\"{prefix_latest}/")
    contents_404 = contents_404.replace('"search.html"', f"\"{prefix_latest}/search.html\"")
    contents_404 = contents_404.replace('"genindex.html"', f"\"{prefix_latest}/genindex.html\"")

    # The global 404.html is served for any URL, so document.baseURI varies
    # and the relative bundle path breaks. Pin it to the latest 2.x absolute.
    contents_404 = contents_404.replace(
        'new URL("pagefind/", document.baseURI).href',
        f'"{prefix_latest}/pagefind/"',
    )

    with open(path_404, 'w') as file:
        file.write(contents_404)

# Replace each regenerated folder instead of copying over it. Otherwise pages
# removed or renamed in the sources keep being served with their old content.
# The PDF is only rebuilt for some branches, so keep the published one when
# this build didn't produce it.
for folder in list(conan_versions) + [latest_v2_folder, "en/latest"]:
    built_folder = os.path.join(output_folder, folder)
    if os.path.isdir(built_folder):
        published_folder = os.path.join(pages_folder, folder)
        published_pdf = os.path.join(published_folder, "conan.pdf")
        if os.path.exists(published_pdf) and not os.path.exists(os.path.join(built_folder, "conan.pdf")):
            shutil.copy2(published_pdf, built_folder)
        shutil.rmtree(published_folder, ignore_errors=True)

run(f"cp -R {output_folder}/* {pages_folder}")

# Pages moved in the 2.x docs, relative to /2/. Old URLs are still linked from
# search engines and remembered by LLMs. GitHub Pages can't send HTTP redirects,
# so the body and the .html.md stub also name the new URL for clients that
# don't follow meta refresh.
moved_v2_pages = {
    "devops.html": "devops/devops.html",
    "devops/versioning.html": "devops/versioning/versioning.html",
    "examples/tools/autotools/autotools_toolchain/build_project_autotools_toolchain.html":
        "examples/tools/autotools/build_project_autotools_toolchain.html",
    "examples/tools/meson/mesontoolchain/build_simple_meson_project.html":
        "examples/tools/meson/build_simple_meson_project.html",
    "examples/tools/system/package_manager.html": "examples/tools/system/system_package/package_manager.html",
    "reference/workspace_files.html": "reference/workspace.html",
}
redirect_html = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Page moved</title>
    <link rel="canonical" href="{url}">
    <script>location.replace("{url}" + location.hash);</script>
    <meta http-equiv="refresh" content="0; url={url}">
</head>
<body>
    <p>This page has moved to <a href="{url}">{url}</a>.</p>
</body>
</html>
"""
for old, new in moved_v2_pages.items():
    url = f"https://docs.conan.io/{latest_v2_folder}/{new}"
    old_path = os.path.join(pages_folder, latest_v2_folder, old)
    if os.path.exists(old_path):  # a real page is back at that path, or /2/ wasn't rebuilt
        continue
    os.makedirs(os.path.dirname(old_path), exist_ok=True)
    with open(old_path, "w", encoding="utf-8") as f:
        f.write(redirect_html.format(url=url))
    with open(f"{old_path}.md", "w", encoding="utf-8") as f:
        f.write(f"This page has moved to {url}.md\n")

# llms.txt lives in this repo (master branch), not in the release branches.
# Copy it to the site root and the latest 2.x folder (/2/).
script_dir = os.path.dirname(os.path.abspath(__file__))
repo_root = os.path.dirname(os.path.dirname(script_dir))
llms_txt_src = os.path.join(repo_root, "llms.txt")

if os.path.exists(llms_txt_src):
    with open(llms_txt_src, "r", encoding="utf-8") as f:
        llms_txt_content = f.read()
    llms_txt_content = llms_txt_content.replace("@LATEST_CONAN_VERSION@", latest_v2_version)

    for dest in (os.path.join(pages_folder, "llms.txt"),
                 os.path.join(pages_folder, latest_v2_folder, "llms.txt")):
        with open(dest, "w", encoding="utf-8") as f:
            f.write(llms_txt_content)

# llms-full.txt is generated by generate_documentation.py inside the latest
# 2.x build. Copy it to the site root too.
llms_full_src = os.path.join(pages_folder, latest_v2_folder, "llms-full.txt")
if os.path.exists(llms_full_src):
    shutil.copy2(llms_full_src, os.path.join(pages_folder, "llms-full.txt"))

# Copy sitemap.xml from the latest 2.x folder to the site root so search
# engines can discover it at the conventional https://docs.conan.io/sitemap.xml
sitemap_src = os.path.join(pages_folder, latest_v2_folder, "sitemap.xml")
if os.path.exists(sitemap_src):
    shutil.copy2(sitemap_src, os.path.join(pages_folder, "sitemap.xml"))

# robots.txt lives in this repo (master branch), copy it to the site root.
robots_txt_src = os.path.join(repo_root, "robots.txt")
if os.path.exists(robots_txt_src):
    shutil.copy2(robots_txt_src, os.path.join(pages_folder, "robots.txt"))

# gh-pages prepared to push
