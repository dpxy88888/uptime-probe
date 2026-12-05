# uptime-probe

A tiny, zero-dependency Python CLI that checks a list of URLs for
reachability, HTTP status, redirect target and latency — and prints a
clean report. Built for quick "is it down, or is it just me?" checks
without installing anything.

## Features

- **Zero dependencies** — Python 3 standard library only
- Reads URLs from a file or stdin, one per line (`#` comments allowed)
- Reports status code, latency in ms, and the final URL after redirects
- `--json` output for scripting, `--timeout` for slow targets
- Exit code 0 only when every URL is reachable — drops neatly into cron/CI

## Usage

```bash
cp urls.example.txt urls.txt
python3 uptime_probe.py urls.txt
```

```
[OK  ] 200    182 ms  https://example.com
[OK  ] 204     96 ms  https://www.google.com/generate_204
[OK  ] 200    240 ms  https://github.com

3/3 reachable
```

JSON output and a custom timeout:

```bash
python3 uptime_probe.py --timeout 5 --json urls.txt
```

Pipe from anywhere:

```bash
grep https bookmarks.txt | python3 uptime_probe.py -
```

## Requirements

Python 3.8+

## License

MIT

## Roadmap

- Concurrent checks with a worker pool
- Optional per-URL expected status codes
- Color output when attached to a terminal



