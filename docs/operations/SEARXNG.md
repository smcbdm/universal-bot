# SearXNG search service

Universal Bot runs a private SearXNG service inside the Docker network. The service is not exposed as a public host port; only the backend worker can reach it.

The configuration enables JSON output because the Research Engine consumes the SearXNG JSON Search API. Search results are candidate sources only and remain unverified until reviewed.

The service uses `SEARXNG_SECRET` from `.env`. Replace the sample value with a long random secret. Review the SearXNG configuration and upstream engine availability when updating the image.

Official references:
- Docker installation: https://docs.searxng.org/admin/installation-docker.html
- Search API: https://docs.searxng.org/dev/search_api.html
- Settings: https://docs.searxng.org/admin/settings/settings.html
