# Oracle AI services from your node — speech, vision and video

**Week 11+ · PSAM 5600 B, Fall 2026**

<!--
STATUS: DRAFT. Prices are from Oracle's published list as of 2026-09; numbers marked
MEASURE[...] need verification on the demo node or in the console before this becomes
a student-facing guide. See the companion plans:
  dossiers/self-hosted-ai-kit.md          (Plan A — the free node)
  docs/self-hosted-ai-kit-plan-b.md   (Plan B — the $300 credit on a bigger bench)

This guide works with ANY of those setups. The AI services run on Oracle's
infrastructure, not yours — your node just calls the API. A free 2/12 node can use
them the same way a 16/96 node can. The $300 trial credit (or your own budget) pays
for the API calls.
-->

Your node runs a language model that can read and write. Oracle's cloud runs services
that can **hear** and **see**. This guide connects the two: you send audio or images to
Oracle's managed services, get structured data back, and hand it to your local model for
the thinking.

```
microphone  ──→  Speech (Oracle)  ──→  transcript  ──→  Ollama (your node)  ──→  response
photograph  ──→  Vision (Oracle)  ──→  JSON labels  ──→  Ollama (your node)  ──→  critique
video file  ──→  Media Flow (Oracle) ──→  captions + scene index  ──→  Ollama  ──→  essay
```

The cloud does the perceiving. Your machine does the reasoning. You pay Oracle for the
ears and eyes; the brain is yours and free.

---

## The whole guide on one screen

- [ ] **OCI CLI installed on the node.** Your node can talk to Oracle's API.
  *Done when* `oci --version` prints a version number.
  → [Chapter 0](#chapter-0--setup)
- [ ] **Authentication working.** The node can prove to Oracle who it is, with no
  password file on disk.
  *Done when* `oci os ns get` prints your tenancy's namespace.
  → [Chapter 0](#chapter-0--setup)
- [ ] **Speech: transcribe an audio file.** Upload a clip, get text back with
  timestamps.
  *Done when* you can read the transcript JSON.
  → [Chapter 1](#chapter-1--speech)
- [ ] **Speech: live transcription.** Talk into the node, see text appear in
  real time.
  *Done when* words appear on screen as you speak.
  → [Chapter 1](#chapter-1--speech)
- [ ] **Vision: analyse an image.** Send a photo, get back what Oracle sees in it.
  *Done when* you can read the labels and bounding boxes in the response.
  → [Chapter 2](#chapter-2--vision)
- [ ] **Pipe it to the model.** Take the structured output from Speech or Vision and
  hand it to your local model as context.
  *Done when* the model writes something informed by what the service perceived.
  → [Chapter 3](#chapter-3--the-pipeline)
- [ ] **Media Flow: process a video.** Submit a video, get back captions, thumbnails
  and a scene index in one job.
  *Done when* the output bucket has the deliverables.
  → [Chapter 4](#chapter-4--media-flow)
- [ ] **Know what it cost.** Read the bill.
  *Done when* you can find the Speech / Vision line in Cost Analysis.
  → [Chapter 5](#chapter-5--what-it-cost)

---

<a id="chapter-0--setup"></a>
## Chapter 0 — Setup

You need two things on the node: the OCI command-line tool, and a way for it to
authenticate.

### 0.1 — Install the OCI CLI

The CLI is a Python package. On your node:

```bash
pip3 install oci-cli
```

If `pip3` is not available, install it first:

```bash
sudo apt update && sudo apt install -y python3-pip
```

MEASURE[oci-cli-arm64]: confirm this installs cleanly on arm64 Ubuntu 24.04 without
build dependencies. The Arm install guide (`learn.arm.com/install-guides/oci-cli/`)
documents the path; verify it matches.

**You know this worked when…** `oci --version` prints a version number.

### 0.2 — Authenticate: Instance Principal (the clean way)

Your node *is* an Oracle Cloud instance. It can prove that to Oracle's API without any
key file on disk — Oracle calls this **Instance Principal** authentication. It means no
credentials to manage, no secrets to leak.

Three steps, all in the Oracle Console (not on the node):

**Step A — Create a Dynamic Group.** This is a label that says "any instance that
matches this rule."

Console → **Identity & Security → Dynamic Groups → Create Dynamic Group**

- Name: `ai-service-nodes` (or whatever you like)
- Rule: `instance.compartment.id = '<your-compartment-OCID>'`

That rule matches every instance in your compartment. If you want it tighter, use
`instance.id = '<your-instance-OCID>'` to match only this node.

**Step B — Write an IAM Policy.** This tells Oracle what the dynamic group is allowed
to do.

Console → **Identity & Security → Policies → Create Policy**

- Name: `ai-services-access`
- Compartment: your root compartment
- Statements (one per line):

```
Allow dynamic-group ai-service-nodes to use ai-service-speech-family in tenancy
Allow dynamic-group ai-service-nodes to use ai-service-vision-family in tenancy
Allow dynamic-group ai-service-nodes to manage object-family in tenancy
```

MEASURE[policy-verbs]: confirm the exact service family names. The `object-family`
permission is for Object Storage, which Speech and Media Flow need for input/output
files.

**Step C — Test it from the node.**

```bash
oci os ns get --auth instance_principal
```

**You know this worked when…** it prints your tenancy's Object Storage namespace (a
short string like `axbcd1234efgh`). If it prints an authorization error, the policy
has not propagated yet — wait five minutes and try again. If it prints a metadata
service error, the instance principal endpoint is not reachable (this should not
happen on a standard OCI instance, but check that the node's VNIC is in the tenancy's
VCN).

> **The other way: API key.** If Instance Principal does not work for your setup, run
> `oci setup config` and follow the prompts. It generates a key pair and a config file
> at `~/.oci/config`. You upload the public key in Console → **Profile → API Keys**.
> This works from anywhere, including machines that are not OCI instances — but now you
> have a private key on disk, so treat it like an SSH key.

### 0.3 — Create a bucket for audio and video files

Speech (batch mode) and Media Flow read from and write to Object Storage. Create a
bucket now so it is ready:

```bash
oci os bucket create \
  --compartment-id <your-compartment-OCID> \
  --name ai-workspace \
  --auth instance_principal
```

**You know this worked when…** `oci os bucket get --bucket-name ai-workspace
--auth instance_principal` prints the bucket's details.

---

<a id="chapter-1--speech"></a>
## Chapter 1 — Speech

Oracle's Speech service transcribes audio to text. Two modes: **batch** (upload a
file, get results later) and **real-time** (stream audio, get words as you speak).
The service hosts Oracle's own ASR model and also **OpenAI's Whisper** — you choose
per job.

**Cost:** $0.50 per hour of audio transcribed. First 5 hours per month per tenancy
are free — enough for a lot of experimenting. MEASURE[speech-free-tier]: verify the
5-hour free allowance persists after the trial ends.

### 1.1 — Batch: transcribe an audio file

Record or find a short audio clip (WAV, MP3, FLAC, OGG, M4A — most formats work; 2 GB
/ 4 hours maximum per file).

Upload it to your bucket:

```bash
oci os object put \
  --bucket-name ai-workspace \
  --file my-clip.wav \
  --auth instance_principal
```

Create a transcription job:

```bash
oci speech transcription-job create \
  --compartment-id <your-compartment-OCID> \
  --input-location '{
    "objectStorageFileInputLocation": {
      "locationType": "OBJECT_LIST_INLINE_INPUT_LOCATION",
      "objectLocations": [{
        "bucketName": "ai-workspace",
        "namespaceName": "<your-namespace>",
        "objectNames": ["my-clip.wav"]
      }]
    }
  }' \
  --output-location '{
    "bucketName": "ai-workspace",
    "namespaceName": "<your-namespace>",
    "prefix": "transcripts/"
  }' \
  --auth instance_principal
```

MEASURE[speech-job-create]: verify the exact JSON shape — the `--generate-param-json-input`
flag on the CLI will scaffold it for you: `oci speech transcription-job create
--generate-param-json-input input-location`.

The job runs asynchronously. Check its status:

```bash
oci speech transcription-job get \
  --transcription-job-id <job-OCID> \
  --auth instance_principal
```

When the status reads `SUCCEEDED`, download the result:

```bash
oci os object get \
  --bucket-name ai-workspace \
  --name transcripts/<output-filename>.json \
  --file transcript.json \
  --auth instance_principal
```

The JSON contains the full text plus **word-level timestamps and confidence scores**.
Open it and look — this is what structured AI output looks like before a human or
another model interprets it.

**You know this worked when…** `transcript.json` contains the words you spoke, with
timestamps.

### 1.2 — Real-time: live transcription

This uses a WebSocket connection — audio streams in, text streams back. You need
Oracle's real-time Speech SDK:

```bash
pip3 install oci-ai-speech-realtime
```

MEASURE[realtime-sdk-arm64]: confirm this installs on arm64. The SDK is at
`github.com/oracle/oci-ai-speech-realtime-python-sdk`.

A minimal script that transcribes from a microphone (or an audio pipe):

```python
#!/usr/bin/env python3
"""Live transcription from the node's audio input."""

# MEASURE[realtime-script]: this is a sketch — test and correct against the
# SDK's actual API before publishing.

import oci
from oci.ai_speech_realtime import (
    RealtimeClient,
    RealtimeClientListener,
    RealtimeParameters,
)

# Instance Principal auth — no config file needed
signer = oci.auth.signers.InstancePrincipalsSecurityTokenSigner()

class Listener(RealtimeClientListener):
    def on_result(self, result):
        for token in result.transcriptions:
            if token.is_final:
                print(token.text)

    def on_error(self, error):
        print(f"Error: {error}")

params = RealtimeParameters()
params.language_code = "en-US"
params.is_punctuation_enabled = True

client = RealtimeClient(
    config={},
    realtime_speech_parameters=params,
    listener=Listener(),
    signer=signer,
    compartment_id="<your-compartment-OCID>",
)

# The client reads from the default audio input.
# On a headless server, pipe audio in: arecord -f S16_LE -r 16000 | python3 this.py
client.connect()
```

On a server with no microphone, you can pipe audio from another source — a file played
in real time, or audio forwarded over SSH from your laptop.

**You know this worked when…** words appear on your terminal as you speak (or as the
audio plays).

---

<a id="chapter-2--vision"></a>
## Chapter 2 — Vision

Oracle's Vision service looks at images and tells you what it sees: objects, labels,
text (OCR), and faces (landmarks only — it detects faces but does not identify people).

**Cost:** MEASURE[vision-price]: approximately $0.25 per 1,000 images for analysis.
Custom model training approximately $1.50 per hour. Verify against the console's
price list.

### 2.1 — Analyse an image from the command line

Vision can accept an image **inline as base64** — no bucket upload needed for a quick
test. This makes it easy to experiment from the terminal.

Prepare the request. Pick any JPEG or PNG on your node (or `scp` one from your laptop):

```bash
# Encode the image
BASE64=$(base64 -w 0 my-photo.jpg)

# Write the request body
cat > /tmp/vision-request.json << EOF
{
  "features": [
    {"featureType": "OBJECT_DETECTION", "maxResults": 10},
    {"featureType": "IMAGE_CLASSIFICATION", "maxResults": 5},
    {"featureType": "TEXT_DETECTION"}
  ],
  "image": {
    "source": "INLINE",
    "data": "$BASE64"
  },
  "compartmentId": "<your-compartment-OCID>"
}
EOF
```

Call the API:

```bash
oci ai-vision analyze-image \
  --from-json file:///tmp/vision-request.json \
  --auth instance_principal
```

MEASURE[vision-cli-shape]: verify the exact CLI invocation and JSON structure. Use
`oci ai-vision analyze-image --generate-param-json-input` to scaffold it.

The response is JSON with:
- **Labels** — what the image is of ("outdoor", "building", "person"), with confidence
  scores
- **Objects** — where specific things are, as bounding-box coordinates plus labels
- **Text** — any words the service can read (OCR), with bounding polygons

**You know this worked when…** the response JSON contains labels that describe your
image.

### 2.2 — Try it with your own work

This is the interesting part. Take a photo of something you made — a drawing, a
sculpture, a screen, a room. Send it through Vision and read what Oracle's model
sees. Then (Chapter 3) hand that to your local model and ask *it* what it thinks.

Some ideas:
- **Photograph your sketchbook** — does OCR read your handwriting?
  MEASURE[vision-handwriting]: test whether `TEXT_DETECTION` handles handwriting or
  only print.
- **Document a physical piece** — what objects does it detect? What does it miss?
- **Feed it your p5.js output** — screenshot a sketch, send it through Vision, see
  what labels it assigns to generative art.

### 2.3 — Custom models (if you want to go further)

You can train Vision to recognise categories you define — your own labels, your own
training images. MEASURE[vision-custom-min-images]: the minimum is reportedly about
10 images per label; verify.

This is a $1.50-per-hour spend (training time), so plan the training set before
starting the meter. A model trained on your own visual vocabulary — your typography,
your color palette, your materials — is a genuinely personal tool that no subscription
gives you.

Console → **Analytics & AI → Vision → Custom models**, or via the CLI/SDK.

---

<a id="chapter-3--the-pipeline"></a>
## Chapter 3 — The pipeline: cloud perception → local reasoning

This is the architecture. Oracle's services produce structured data — a transcript, a
list of objects, a set of labels. Your local model consumes that data as context and
does something with it.

### 3.1 — Speech → Ollama

Take a transcript from Chapter 1 and ask your model about it:

```bash
# Extract just the text from the transcript JSON
TEXT=$(python3 -c "
import json
with open('transcript.json') as f:
    data = json.load(f)
# MEASURE[transcript-json-path]: verify the actual JSON path to the text
print(data['transcriptions'][0]['transcription'])
")

# Ask the local model
echo "$TEXT" | ollama run qwen3:4b \
  "Here is a transcript of someone speaking. Summarize the main points:"
```

### 3.2 — Vision → Ollama

Take the Vision response and ask the model to write about it:

```bash
# Save the Vision response to a file (from Chapter 2)
# Then ask the model to interpret it

LABELS=$(python3 -c "
import json, sys
with open('vision-response.json') as f:
    data = json.load(f)
# MEASURE[vision-json-path]: verify the actual response structure
labels = [l['name'] for l in data.get('labels', [])]
objects = [o['name'] for o in data.get('imageObjects', [])]
print('Labels:', ', '.join(labels))
print('Objects:', ', '.join(objects))
")

echo "$LABELS" | ollama run qwen3:4b \
  "A computer vision system analysed a photo of my artwork and found these labels
  and objects. What does this tell you about the piece? What might the system be
  missing that a human would see?"
```

That last question — *what is the machine missing?* — is the one worth asking in
an art school.

### 3.3 — A two-step creative tool

Combine them into a script: photograph → Vision → labels → local model → written
response. The cloud sees; your model thinks; you read.

```python
#!/usr/bin/env python3
"""Photograph something, get a written response from your local model."""

# MEASURE[pipeline-script]: this is a sketch to be tested and corrected.

import subprocess, json, base64, sys

IMAGE_PATH = sys.argv[1] if len(sys.argv) > 1 else "photo.jpg"

# Step 1: send to Vision (inline)
with open(IMAGE_PATH, "rb") as f:
    b64 = base64.b64encode(f.read()).decode()

# Call Vision via CLI (or use the Python SDK for cleaner code)
result = subprocess.run([
    "oci", "ai-vision", "analyze-image",
    "--features", '[{"featureType":"IMAGE_CLASSIFICATION","maxResults":10}]',
    "--image", json.dumps({"source": "INLINE", "data": b64}),
    "--compartment-id", "<your-compartment-OCID>",
    "--auth", "instance_principal",
], capture_output=True, text=True)

vision = json.loads(result.stdout)
labels = [l["name"] for l in vision.get("labels", [])]

# Step 2: ask the local model
prompt = (
    f"A computer saw this image and labelled it: {', '.join(labels)}.\n"
    "Write a one-paragraph description of what this might be, "
    "and one question the labels don't answer."
)
subprocess.run(["ollama", "run", "qwen3:4b", prompt])
```

**You know this worked when…** you point it at a photo and your model says something
about it — informed by what Oracle saw, interpreted by the model you own.

---

<a id="chapter-4--media-flow"></a>
## Chapter 4 — Media Flow: process a video

Media Flow is a workflow engine for video. You define a pipeline of tasks — transcode,
thumbnails, transcription, object detection — and run it against a video file in Object
Storage. The AI tasks (Speech, Vision, Language) are built in: no glue code, no
separate API calls.

**Cost:** MEASURE[media-flow-price]: approximately $0.003 per minute of output for
standard H.264 — verify against the console. The AI enrichment tasks bill through
their own services (Speech per hour, Vision per image/frame).

### 4.1 — Upload a video

```bash
oci os object put \
  --bucket-name ai-workspace \
  --file my-video.mp4 \
  --auth instance_principal
```

### 4.2 — Create a workflow

A Media Workflow is a template — define it once, run it against many files. The
simplest useful one: transcode to web-ready H.264 + generate thumbnails + transcribe
the audio.

MEASURE[media-workflow-json]: the workflow definition is a JSON document. The exact
schema needs to be built from the docs and tested. Below is the intended shape, not
a verified example:

```bash
oci media-services media-workflow create \
  --compartment-id <your-compartment-OCID> \
  --display-name "studio-pipeline" \
  --from-json file://workflow.json \
  --auth instance_principal
```

Where `workflow.json` defines tasks for:
1. **Transcode** — H.264, web-ready MP4
2. **Thumbnails** — frames at regular intervals
3. **Speech transcription** — audio track → SRT captions
4. **Vision** — object detection on sampled frames → JSON scene index

### 4.3 — Run a job

```bash
oci media-services media-workflow-job create \
  --compartment-id <your-compartment-OCID> \
  --media-workflow-id <workflow-OCID> \
  --input-location '{...}' \
  --auth instance_principal
```

MEASURE[media-job-create]: verify the exact input format and monitor the job status
with `media-workflow-job get`.

### 4.4 — Use the output

When the job finishes, your output bucket contains:
- A web-ready video file
- Thumbnail images at regular intervals
- An SRT caption file (from Speech)
- A JSON file with timestamped object/label detections (from Vision)

Download any of these and hand them to your local model:

```bash
# Get the captions
oci os object get --bucket-name ai-workspace \
  --name output/captions.srt --file captions.srt \
  --auth instance_principal

# Ask the model to write about the video
cat captions.srt | ollama run qwen3:4b \
  "These are the auto-generated captions from a video I made.
  Write a one-paragraph artist statement based on what was said."
```

For design students: this is how you auto-caption a video installation for
accessibility, build a searchable index of your studio footage, or generate
portfolio thumbnails from a semester of recordings — in one job, not by hand.

**You know this worked when…** the output bucket contains the transcoded video,
thumbnails, and caption file.

---

<a id="chapter-5--what-it-cost"></a>
## Chapter 5 — What it cost

After running experiments, check the bill:

Console → **Billing & Cost Management → Cost Analysis**

Filter by **Service** to see the Speech, Vision and Media Services lines separately.
The trial credit covers all of this — but the numbers are real, and reading them is
the habit.

| Service | Unit | Price | Free allowance |
|---|---|---|---|
| Speech | per hour of audio | $0.50 | 5 hours/month MEASURE[speech-free-post-trial] |
| Vision — analysis | per 1,000 images | ~$0.25 | MEASURE[vision-free] |
| Vision — custom training | per hour | ~$1.50 | none |
| Media Flow | per minute of output | ~$0.003 | MEASURE[media-free] |

At these rates, $300 of trial credit buys roughly:
- **600 hours** of speech transcription, or
- **1.2 million** image analyses, or
- **100,000 minutes** of video processing

You will not run out. The constraint is time (30 days), not money.

---

## What to remember

The cloud services perceive — they turn sound into text and images into labels. Your
model reasons — it turns that structured data into writing, questions, and ideas. The
services are rented; the model is yours. When the credit runs out, the ears and eyes
go away, but the brain on your shelf stays, and everything it wrote stays with it.

The interesting question is not "which is faster" — of course the cloud is faster. The
interesting question is: **what did the machine see that you didn't, and what did you
see that the machine didn't?**
