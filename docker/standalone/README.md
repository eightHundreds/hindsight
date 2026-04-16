# Standalone Single-Image Deployment

Use the dedicated `standalone-external-auth` target when you want a single
container with:

- API server
- Control Plane UI
- Embedded PostgreSQL (`pg0`)
- API key authentication enabled
- External LLM / embedding / reranker providers configured at runtime

## Build

```bash
docker build -f docker/standalone/Dockerfile \
  --target standalone-external-auth \
  --build-arg INCLUDE_LOCAL_MODELS=false \
  --build-arg PRELOAD_ML_MODELS=false \
  -t hindsight-custom .
```

## Run

```bash
docker run --rm -it \
  -p 8888:8888 \
  -p 9999:9999 \
  -e HINDSIGHT_API_TENANT_API_KEY=change-me \
  -e HINDSIGHT_API_LLM_PROVIDER=openai \
  -e HINDSIGHT_API_LLM_API_KEY=sk-... \
  -e HINDSIGHT_API_LLM_MODEL=gpt-4o-mini \
  -e HINDSIGHT_API_EMBEDDINGS_PROVIDER=openai \
  -e HINDSIGHT_API_EMBEDDINGS_OPENAI_API_KEY=sk-... \
  -e HINDSIGHT_API_RERANKER_PROVIDER=cohere \
  -e HINDSIGHT_API_RERANKER_COHERE_API_KEY=... \
  -v "$HOME/.hindsight-custom:/home/hindsight/.pg0" \
  hindsight-custom
```

## Notes

- The container exits early if `HINDSIGHT_API_TENANT_API_KEY` is missing.
- The Control Plane automatically reuses `HINDSIGHT_API_TENANT_API_KEY` unless
  you set `HINDSIGHT_CP_DATAPLANE_API_KEY` explicitly.
- `HINDSIGHT_API_EMBEDDINGS_PROVIDER` and `HINDSIGHT_API_RERANKER_PROVIDER`
  must be set to external providers for this target.
- File upload and MCP stay enabled unless you disable them with the usual
  Hindsight environment variables.

## Publish From Your Fork

This repo includes a fork-friendly workflow at
[`publish-custom-image.yml`](../../.github/workflows/publish-custom-image.yml).
It only publishes the custom single image and leaves the upstream release
workflow untouched.

### Recommended setup

1. Fork the repository to your own GitHub account.
2. In your fork, enable Actions workflow write access:
   `Settings -> Actions -> General -> Workflow permissions -> Read and write permissions`
3. Push your branch with the custom Docker changes.

### Manual publish

In your fork, open `Actions -> Publish Custom Hindsight Image` and run it with:

- `tag=latest` to publish `ghcr.io/<your-account>/hindsight:latest`
- `tag=0.1.0` with `push_latest=true` to publish both `:0.1.0` and `:latest`

### Tag-driven publish

Push a tag like this from your fork:

```bash
git tag image-v0.1.0
git push origin image-v0.1.0
```

That publishes:

- `ghcr.io/<your-account>/hindsight:0.1.0`
- `ghcr.io/<your-account>/hindsight:latest`
