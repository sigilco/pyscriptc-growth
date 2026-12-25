# s4cmd — cli-surface pass

**Verdict**: cli-surface pass — `--help` byte-identical to oracle except the usage-line prog name
(`vtree` vs `s4cmd`), which is the known #2512 argv[0] artifact. Core S3 operations need AWS
credentials — network+secret-gated beyond spike timebox. Closure is boto3/botocore (the awscli-proven
shape) plus dateutil/jmespath/pytz/s3transfer — all pure, compiles clean.
