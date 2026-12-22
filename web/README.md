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
