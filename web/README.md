# Modern web UI (optional advanced lab)

Five AWS services: S3, Lambda, IAM, CloudWatch, API Gateway. Keep the original S3 trigger lab running.

```mermaid
flowchart LR
 B[Browser] --> A[API Gateway HTTP API]
 A --> P[API Lambda]
 P -->|Presigned URL| B
 B -->|PUT JPEG| I[S3 input]
 I --> L[Compression Lambda]
 L --> O[S3 output]
 B -->|GET presigned result| O
```

1. Create a second Python 3.12 Lambda named image-compressor-api. Paste api.py into lambda_function.py, deploy. Set INPUT_BUCKET and OUTPUT_BUCKET to existing bucket names. No Pillow layer needed for API function.
2. Attach basic logging role and inline permissions: s3:PutObject on input bucket objects; s3:GetObject on output bucket objects; s3:ListBucket on output bucket ARN (needed for missing object HEAD to return 404).
3. API Gateway > Create HTTP API > Lambda integration to API function > POST /compress > $default stage with auto-deploy. Enable CORS for http://localhost:8000, POST, OPTIONS, Content-Type. Use invoke URL plus /compress.
4. On input S3 bucket > Permissions > CORS, allow origin http://localhost:8000, PUT, all headers. On output bucket allow same origin, GET, all headers. Keep both buckets private.
5. From web directory run python3 -m http.server 8000. Open http://localhost:8000, paste endpoint, select JPEG and compress.
6. Compare previews, size, percentage and download. Check both Lambda log groups if errors occur.
7. Delete HTTP API and API Lambda/role/log group after demo, then follow original cleanup.

Demo only: endpoint is unauthenticated, so do not expose publicly or leave running. Client size limit is not server-enforced. Use authentication, quotas, server-side upload constraints and lifecycle rules before production. Progress bar shows stages, not byte-level transfer. AWS deployment has not been tested.

## GitHub Pages deployment (after securing the API)

![Architecture](../docs/architecture.svg)

1. Copy web/index.html into docs/index.html in the main branch.
2. Repository Settings > Pages > Deploy from a branch > main > /docs > Save.
3. Expected URL: https://atulkamble.github.io/lambda-image-compressor/ (not verified live).
4. Add https://atulkamble.github.io to API Gateway and both S3 CORS configurations. Origins exclude the repository path.
5. Open the page, enter the HTTPS API endpoint and test with a small JPEG.
6. Verify browser developer tools Network tab, output S3 object, and both Lambda log groups.

Do not expose the unauthenticated API publicly. Configure authentication and enforce upload limits before connecting a public frontend. The existing UI is a local classroom demo; authentication requires additional frontend/backend work.

## Teaching flow
Explain static hosting versus dynamic compute, presigned URLs, event-driven compression, least-privilege IAM, asynchronous polling, and monitoring. Demonstrate original and output size comparison. Finish with cleanup and cost awareness.
