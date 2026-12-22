# AWS Lambda Image Compressor

Automatically compress JPEG photos on upload, without managing a server.

## 0. Fundamentals — read before starting

No prior serverless experience is required. Start with the basic lab, then build the optional web application.

| Concept | Simple meaning | Role in this project |
|---|---|---|
| Server | Computer that runs application code | AWS manages the servers for us |
| Serverless | Run code without provisioning or managing servers | Lambda executes only when invoked |
| AWS Region | Geographic area containing AWS infrastructure | Use us-east-1 for all lab resources |
| Amazon S3 | Object storage service | Stores original and compressed photos |
| Bucket | Container for S3 objects | Two private buckets: input and output |
| Object / key | Stored file / its unique name within a bucket | JPEG and its filename or UUID |
| AWS Lambda | Event-driven compute service | Runs compression code |
| Function | Deployable unit of code and configuration | image-compressor |
| Runtime | Language execution environment | Python 3.12 |
| Handler | Entry point invoked by Lambda | lambda_function.lambda_handler |
| Event | Data describing what happened | S3 ObjectCreated notification with bucket and key |
| Trigger | Configuration connecting an event source to a function | Input bucket invokes compression Lambda |
| Execution role | IAM role assumed by Lambda | Grants access to S3 and CloudWatch |
| IAM policy | JSON rules defining allowed actions and resources | GetObject on input; PutObject on output |
| Resource policy | Permissions attached to a resource | Allows S3 to invoke Lambda |
| Environment variable | Configuration supplied outside source code | OUTPUT_BUCKET |
| Lambda layer | ZIP containing reusable dependencies | Supplies Pillow |
| Boto3 | AWS SDK for Python | Reads and writes S3 objects |
| Pillow | Python image processing library | Re-encodes JPEG at quality 50 |
| Memory / timeout | Resource allocation / maximum invocation duration | 512 MB / 30 seconds |
| CloudWatch Logs | Service for viewing application logs | Shows original and output byte counts |
| JPEG compression | Reducing image file size, usually with some quality loss | Smaller photo without changing dimensions |
| Asynchronous execution | Caller does not wait for processing to finish | S3 triggers Lambda in background |
| Retry / duplicate event | An event may be delivered more than once | Same output key may be overwritten |

### Web application fundamentals (advanced lab)

| Component | Simple meaning | Role in this project |
|---|---|---|
| Frontend | Interface running in the browser | Upload, preview, size comparison and download |
| HTML / CSS / JavaScript | Structure / styling / browser behavior | Static web files with dynamic browser interactions |
| GitHub Pages | Static website hosting | Hosts frontend, not Python |
| Backend | Code handling application operations | Two Lambda functions: API and compression |
| API Gateway | Managed HTTP entry point | POST /compress invokes API Lambda |
| HTTP / HTTPS | Web request protocol / encrypted variant | Browser communicates over HTTPS |
| JSON | Structured text data format | API requests and responses |
| POST / PUT / GET | HTTP methods for submitting / uploading / retrieving data | Request URL, upload JPEG, download result |
| Presigned URL | Temporary signed permission for a specific S3 operation | Browser uploads and downloads without AWS credentials |
| CORS | Browser rules for cross-origin requests | Allow the exact frontend origin on API and S3 |
| Authentication | Verifying caller identity | Required before public API exposure; not implemented yet |
| Authorization | Checking what a caller may access | IAM and scoped signed URLs; per-user controls needed for production |
| Polling | Repeated status requests | Browser checks whether compressed object exists |
| UUID | Random unique identifier | Separates uploaded jobs |
| Lifecycle rule | Automatic object expiration policy | Recommended to remove temporary images |
| HTTPS origin | Scheme, hostname and optional port | https://atulkamble.github.io (no repository path) |

### Lambda configuration quick reference

| Setting | Lab value | Why |
|---|---|---|
| Runtime | Python 3.12 | Runs Python handler and compatible Pillow wheel |
| Architecture | x86_64 | Must match compiled Pillow dependency |
| Memory | 512 MB | Starting allocation for small JPEGs |
| Timeout | 30 seconds | Limits execution time |
| Trigger | S3 ObjectCreated | Automatically processes uploads |
| Output | Separate private S3 bucket | Avoids recursive invocation |
| Quality | 50 | Demonstrates lossy JPEG compression; savings vary |

### Remember these differences

| Compare | Key difference |
|---|---|
| EC2 vs Lambda | Manage a virtual machine vs invoke a managed function |
| S3 vs Lambda | Store files vs execute code |
| IAM vs CORS | AWS authorization vs browser cross-origin policy; CORS is not authentication |
| API Gateway vs Lambda | Receive HTTP requests vs execute business logic |
| Basic vs advanced lab | 4 AWS services vs 5 AWS services; GitHub Pages is external hosting |

**First explain:** upload → event → function → compressed output → logs. Then demonstrate the same flow from the browser. The web API remains a classroom prototype until authentication and server-side upload constraints are implemented.


## Web application — architecture

![Serverless web architecture](docs/architecture.svg)

The optional web application uses **5 AWS services**: S3, Lambda (two functions), IAM, CloudWatch and API Gateway. GitHub Pages is external static hosting, not an AWS service.

```mermaid
sequenceDiagram
 participant B as Browser / GitHub Pages
 participant A as API Gateway
 participant P as API Lambda
 participant I as S3 Input
 participant L as Compression Lambda
 participant O as S3 Output
 B->>A: POST upload
 A->>P: Invoke
 P-->>B: Presigned PUT URL and key (via API)
 B->>I: PUT JPEG
 I->>L: ObjectCreated
 L->>I: GetObject
 L->>O: PutObject
 loop Poll until ready
 B->>A: POST status
 A->>P: Invoke
 P->>O: HeadObject
 P-->>B: Status / presigned GET URL (via API)
 end
 B->>O: GET compressed JPEG
```

[Web application setup and deployment](web/README.md)

## Architecture — 4 AWS services (basic lab)

| Service | Purpose |
|---|---|
| Amazon S3 | Two buckets: original and compressed photos |
| AWS Lambda | Runs Python compression code on upload |
| AWS IAM | Execution role and scoped permissions |
| Amazon CloudWatch | Logs and monitoring |

Pillow is a Python library, not an AWS service. Lambda Layers and S3 event notifications are features, not separate services.

```mermaid
flowchart LR
 U[User] -->|Upload JPEG| I[S3 input bucket]
 I -->|ObjectCreated event| L[AWS Lambda]
 L -->|GetObject| I
 L -->|Compress with Pillow and PutObject| O[S3 output bucket]
 R[IAM execution role] -.-> L
 L --> C[CloudWatch Logs]
```

## Prerequisites
AWS account with permission to create these resources; Python 3, pip and zip on your Mac. Choose one AWS Region throughout.

## Step 1 — Create S3 buckets
S3 > Create bucket. Create two globally unique buckets, e.g. image-input-YOUR-SUFFIX and image-output-YOUR-SUFFIX. Keep Block Public Access enabled and default encryption. Use separate buckets to avoid recursive invocation.

## Step 2 — Create Lambda
Lambda > Create function > Author from scratch.
| Setting | Value |
|---|---|
| Name | image-compressor |
| Runtime | Python 3.12 |
| Architecture | x86_64 |
| Execution role | Create a new role with basic Lambda permissions |
| Memory | 512 MB |
| Timeout | 30 seconds |
| Handler | lambda_function.lambda_handler |

Configuration > General configuration > Edit memory and timeout. Configuration > Environment variables > Edit > add OUTPUT_BUCKET with actual output bucket name.

## Step 3 — IAM permissions
Configuration > Permissions > click execution role. Keep AWSLambdaBasicExecutionRole for logs. IAM > Add permissions > Create inline policy > JSON. Replace INPUT_BUCKET and OUTPUT_BUCKET with actual bucket names.

```json
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"s3:GetObject","Resource":"arn:aws:s3:::INPUT_BUCKET/*"},{"Effect":"Allow","Action":"s3:PutObject","Resource":"arn:aws:s3:::OUTPUT_BUCKET/*"}]}
```

## Step 4 — Build Pillow layer
Clone the repo and run these commands in its directory. The Linux wheel is required even when building on macOS.

```bash
git clone https://github.com/atulkamble/lambda-image-compressor.git
cd lambda-image-compressor
mkdir -p python
python3 -m pip install -r requirements.txt --platform manylinux2014_x86_64 --implementation cp --python-version 3.12 --only-binary=:all: --target python
zip -r pillow-layer.zip python
```

Lambda > Layers > Create layer > name pillow-layer > upload ZIP > select Python 3.12 and x86_64 > Create. Open function > Layers > Add a layer > Custom layers > select layer and version > Add.

## Step 5 — Deploy code
Open [lambda_function.py](lambda_function.py), copy into Lambda Code editor and click Deploy. The handler reads each S3 event record, downloads JPEG bytes, corrects EXIF orientation, compresses to JPEG quality 50, retains the original if compression is not smaller, and writes the result to OUTPUT_BUCKET. Non-JPEG filenames are skipped.

## Step 6 — Add trigger
Lambda > Add trigger > S3 > select input bucket > All object create events > acknowledge recursive invocation warning > Add. Lambda console configures permission for S3 to invoke the function. Do not configure the output bucket as a trigger.

## Step 7 — Test and verify
1. Upload a valid JPG/JPEG photo to input bucket.
2. Wait for asynchronous processing and refresh output bucket.
3. Confirm same filename exists in output bucket.
4. Compare original and output sizes in S3; download and open the result.
5. Lambda > Monitor > View CloudWatch logs > latest log stream. Check original and output byte counts.
6. Upload a PNG to verify unsupported formats are skipped.

Example: 2 MB input may become 500 KB (illustrative, not guaranteed). The function never intentionally writes a larger JPEG than the original.

## Troubleshooting
| Error | Check |
|---|---|
| No module named PIL | Layer ZIP contains python/ at root; runtime and architecture match |
| AccessDenied | Execution role and bucket ARNs |
| No invocation | S3 notification, same Region, Lambda resource policy |
| KeyError OUTPUT_BUCKET | Environment variable |
| Timeout or memory error | Try a smaller photo or increase resources |

## Cleanup
Remove trigger, delete function, empty and delete both lab buckets, delete custom layer version, CloudWatch log group and dedicated IAM role if unused.

## Scope
Beginner JPEG-only lab; not production hardened. Large or malformed files may fail. S3 can deliver duplicate events; this example overwrites the same output key. AWS charges may apply. Live AWS deployment is required to verify end-to-end behavior.
