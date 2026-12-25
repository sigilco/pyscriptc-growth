# ncbi-genome-download (kblin/ncbi-genome-download)

**verdict: behavioral pass** (byte-identical network downloads, write path)

## surface
batch genome assembly downloads from NCBI refseq/genbank. pure closure: requests+urllib3+tqdm+certifi+appdirs.

## validation
- --help correct except the known argv[0] artifact (#2512); --version exact (0.3.3)
- argparse error paths **byte-exact** after the argv[0] normalization
- **core job**: real download of GCF_000005825.2 fasta - the binary and oracle produce **byte-identical gzip files** (md5 290d1ad7..., 1.26MB) and byte-identical decompressed content. HTTPS + NCBI summary-json parsing + gzip streaming all correct in the island lane.

## numbers
- 3.6MB binary vs 18MB venv
- compile ~4min, single refusal-free run after the #2509 route-around

## fences hit
- #2509 package-__main__ entry shape: console script is ncbi_genome_download.__main__ - routed around with the _main_impl.py copy (standard playbook move)
- tqdm in the closure did not hang: the progress-bar paths here use the single-process tqdm, the multiprocessing fence (#2515) is not on the download path

## roi
cold: bin vs pip measured below.
bin ms: 130
pip ms: 155
