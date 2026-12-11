"""Recompute body_sha256 for every post in _data/blog.json from the BUILT pages.

The body is the text between <!-- article-body:start --> and <!-- article-body:end -->
(markers live in _layouts/blog-post.html around {{ content }}), stripped — exactly what
scripts/check_site.py hashes in _site. Run `bundle exec jekyll build` FIRST, then this
script after ANY article body edit (including <img> src/width/height changes), then
rebuild and verify with check_site.py.

Usage: python3 tools/rehash_bodies.py [post_id ...]   (no args = all posts)
"""
import json
import os
import sys
from hashlib import sha256

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START = "<!-- article-body:start -->"
END = "<!-- article-body:end -->"


def main():
    data_path = os.path.join(ROOT, "_data", "blog.json")
    data = json.load(open(data_path, encoding="utf-8"))
    only = set(sys.argv[1:])
    changed = []
    for post in data["posts"]:
        if only and post["id"] not in only:
            continue
        path = os.path.join(ROOT, "_site", post["url"].lstrip("/"))
        html = open(path, encoding="utf-8").read()
        assert html.count(START) == html.count(END) == 1, f"markers missing/duplicate: {post['url']}"
        body = html[html.index(START) + len(START):html.index(END)].strip()
        digest = sha256(body.encode("utf-8")).hexdigest()
        if digest != post["body_sha256"]:
            post["body_sha256"] = digest
            changed.append(post["id"])
    if changed:
        with open(data_path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    print(f"rehashed {len(changed)} post(s): {', '.join(changed) if changed else '(none changed)'}")


if __name__ == "__main__":
    main()