# Offgrid Research Notes

This is the source for the GitHub Pages blog. The repository remains the source for the model index, pinned checkpoint sizes and benchmark data. Only the blog pages, stylesheet, logo, chart and sitemap are deployed by the blog workflow.

## Publish

1. Push `blog/`, `scripts/build_blog.py`, and `.github/workflows/blog.yml` to the default branch. The build reuses the Offgrid Research logo and Kimi vs DeepSeek chart in `assets/`.
2. In the GitHub repo, go to **Settings → Pages** and select **GitHub Actions** as the source.
3. Go to **Actions → Publish Offgrid Research Notes → Run workflow**, and use the default branch. Open the URL from the deployment when the run finishes. Run the same workflow again after editing an article.
4. Check the landing page, both posts and `sitemap.xml` while signed out. Add the published URL to the repo’s **About → Website** field and link directly to the posts when sharing them.

The build takes the site URL and repository name from Actions, so there is no owner name to edit when moving the repo. GitHub Pages availability depends on the repository visibility and plan.

## Preview in Codespaces

```bash
preview=$(mktemp -d)
python3 scripts/build_blog.py --output "$preview/site" --site http://localhost:8000 --repo "$(gh repo view --json url --jq .url)"
python3 -m http.server 8000 --directory "$preview/site"
```

Open port 8000 from the Codespaces Ports tab. For published URLs, the workflow generates a sitemap from the actual site address.
