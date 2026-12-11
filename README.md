# simple-web

**See which backend answered your request.** Refresh the page to watch a load
balancer send traffic to different servers. Each backend shows its own IP,
the IP it sees for the client and a request count for that pair.

[**4M+ pulls on Docker Hub**](https://hub.docker.com/r/yeasy/simple-web) ·
[Try three backends with HAProxy](https://github.com/yeasy/docker-compose-files/tree/master/haproxy_web) ·
[Download a release](https://github.com/yeasy/simple-web/releases)

## Try it locally

```sh
docker run --rm -p 127.0.0.1:8080:80 yeasy/simple-web:v1.1.0
```

Open [localhost:8080](http://127.0.0.1:8080/) and refresh twice. You should
see the count go from 1 to 3. To see the server address change as well, run
the [HAProxy demo](https://github.com/yeasy/docker-compose-files/tree/master/haproxy_web)
instead. Behind a proxy, the client address is normally the proxy's address.

The Linux image supports AMD64 and ARM64, including Apple silicon. Pin a
version for repeatable demos. The `latest` tag follows stable releases.
The [`legacy` tag](https://hub.docker.com/r/yeasy/simple-web/tags?name=legacy)
preserves the 2018 AMD64 image for historical examples.

## Check a backend without counting a visit

```sh
curl -fsS http://127.0.0.1:8080/healthz
```

This returns `ok`. Only `GET /` and `GET /index.html` count visits.
A `HEAD` request leaves the count unchanged.

## Visit history

Use this demo on a trusted network. Visitors can see previous clients' IP
addresses. Each container keeps the 1,000 most recently used client/server
pairs in `/code/visits.json`. Restarting the container preserves the counters.
Removing it discards them unless you mount storage at `/code`.

The server runs as UID and GID 10001. If you mount an existing directory,
make sure that user can write there. On the first visit, if there is no
JSON history, the server imports a trusted `pickle_data.txt` from the same
directory and leaves the original file untouched.

## Run offline

Download the matching Linux archive and `SHA256SUMS` from the
[release page](https://github.com/yeasy/simple-web/releases). For example,
on Apple silicon, verify and load the ARM64 archive before running the
command above. On Intel or AMD hosts, replace `arm64` with `amd64`.

```sh
grep 'simple-web-linux-arm64.tar.gz$' SHA256SUMS | shasum -a 256 -c -
docker load -i simple-web-linux-arm64.tar.gz
```

## Build from source

```sh
docker build -t simple-web-local .
docker run --rm -p 127.0.0.1:8080:80 simple-web-local
```

Or run the tests and server with Python 3.12 directly from the checkout.

```sh
python3 -m unittest -v
python3 index.py 127.0.0.1 8080
```

The optional arguments are the bind address and port. They default to
`0.0.0.0` and `80`.
