PORT ?= 4000
QUALITY ?= 82
TEST_SITE := .jekyll-cache/test-site

.DEFAULT_GOAL := help
.PHONY: help serve build test clean webp status

help: ## Show the available commands
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-8s %s\n", $$1, $$2}'

serve: ## Preview the site with live reload (PORT=4000)
	jekyll serve --livereload --port $(PORT)

build: ## Build the site into _site, as in production
	JEKYLL_ENV=production jekyll build

# Uses its own folder: a running "make serve" rewrites _site with localhost URLs
test: ## Build the site, then check translations, SEO tags and links
	JEKYLL_ENV=production jekyll build --quiet --destination $(TEST_SITE)
	SITE_DIR=$(TEST_SITE) python3 tests/test_site.py

clean: ## Remove the generated files
	jekyll clean

webp: ## Convert an image to WebP (IMG=assets/photo.jpg QUALITY=82)
	@test -n "$(IMG)" || { echo "Usage: make webp IMG=assets/photo.jpg [QUALITY=82]"; exit 1; }
	cwebp -q $(QUALITY) -m 6 -metadata none "$(IMG)" -o "$(basename $(IMG)).webp"

status: ## Show the state of the latest GitHub Pages build
	@gh api repos/{owner}/{repo}/pages/builds/latest --jq '"\(.status)  \(.commit[0:7])  \(.updated_at)"'
