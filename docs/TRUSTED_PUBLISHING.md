# PyPI Trusted Publishing

ILLI AI publishes distributions through PyPI Trusted Publishing (GitHub Actions OIDC). The workflow does not use a stored PyPI API token.

## PyPI publisher configuration

In the PyPI project settings, open **Publishing** and ensure the GitHub Actions publisher is configured with exactly:

| PyPI field | Required value |
|---|---|
| Owner | `Farhanillahiclass` |
| Repository | `illi-ai-assistant` |
| Workflow filename | `publish-pypi.yml` |
| Environment name | `pypi` |

The workflow path is `.github/workflows/publish-pypi.yml`; PyPI's workflow filename field takes the workflow file name `publish-pypi.yml`.

## Workflow identity and permissions

The publishing job uses the GitHub Actions environment `pypi` and has the job-scoped `id-token: write` permission required to request an OIDC token. The `pypa/gh-action-pypi-publish` action exchanges that token with PyPI. No username/password secrets should be added to the workflow.

The workflow runs only for a published, non-draft, non-prerelease GitHub Release whose tag starts with `v`. Before requesting a token, it verifies that the release tag matches the package version in `pyproject.toml` and that the version is not already present on PyPI. A published version must never be uploaded again.

## v1.2.8 deployment incident

GitHub Actions run [50858779259](https://github.com/Farhanillahiclass/illi-ai-assistant/actions/runs/50858779259) successfully checked out the source, built the distributions, and passed `twine check`. PyPI then rejected the valid OIDC token with `invalid-publisher`.

The run's verified claims were:

- `repository_owner`: `Farhanillahiclass`
- `repository`: `Farhanillahiclass/illi-ai-assistant`
- `workflow_ref`: `Farhanillahiclass/illi-ai-assistant/.github/workflows/publish-pypi.yml@refs/tags/v1.2.8`
- `environment`: `pypi`
- `sub`: `repo:Farhanillahiclass/illi-ai-assistant:environment:pypi`

These match the expected GitHub identity. Therefore, the failure indicates that the Trusted Publisher registered in the PyPI project settings did not match one or more of the values above (commonly a typo, missing or different environment, wrong workflow file name, or stale owner/repository). Check and correct the PyPI publisher configuration; do not rerun or re-upload v1.2.8.

## Future release checklist

1. Update `pyproject.toml` to a new, unused version.
2. Update the application version and relevant release notes consistently.
3. Run tests, build distributions, and run `twine check`.
4. Create a new Git tag matching the package version, for example `v1.2.9`.
5. Publish a non-prerelease GitHub Release from that tag.
6. Confirm the PyPI project publisher values above before release.
7. Check the Actions run; the workflow rejects tag/version mismatches and versions already on PyPI before publishing.

Never rerun the v1.2.8 upload workflow to try to make its old run green. Version 1.2.8 is already published; the old run is a historical failed deployment attempt.
