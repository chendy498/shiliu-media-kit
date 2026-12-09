# Notices and attributions

## Third-party software

This project uses third-party software under their respective licenses. Consult each upstream repository and pinned dependency metadata for the exact license texts and notices:

- yt-dlp — Unlicense (upstream declaration); used as an external Python dependency.
- FFmpeg — license depends on the selected build configuration; inspect the exact binary build configuration before redistribution.
- Next.js, React, FastAPI, SQLAlchemy, PostgreSQL, Redis, Celery, Deno and other dependencies retain their own licenses.
- Candidate projects such as gallery-dl, Cobalt and MeTube are documented in `docs/UPSTREAMS.md`; they are not bundled as source in this release unless explicitly stated there.

## Upstream project review

`docs/UPSTREAMS.md` and `docs/LICENSE_AUDIT.md` record the projects reviewed during implementation planning and the decisions about whether their code was adopted. Where upstream code is copied in a future change, include the applicable copyright notice, license text and modification notices.

## Product and design references

Product requirements and workflows were informed by publicly accessible media utility products, including https://www.henghengmao.net/. This project uses its own product name and should use independently created visual assets, copy, and branding. Do not imply affiliation or endorsement by any referenced site.

## Project license

No project-wide license is granted by this notice. Until a root `LICENSE` file is added by the maintainers, rights in original project contributions remain with their respective copyright holders. Third-party components remain governed by their own licenses.
